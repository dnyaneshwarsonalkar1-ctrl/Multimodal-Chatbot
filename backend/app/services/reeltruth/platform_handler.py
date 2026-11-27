"""
Platform Handler — Detect social media platform, retrieve public metadata,
attempt yt-dlp download for publicly accessible content.
Never bypasses authentication or login walls.
"""

import os
import re
import json
import html as html_lib
import urllib.request
import urllib.parse
import subprocess
import tempfile
import time
from dataclasses import dataclass, field
from typing import Optional, Dict, Any, List


USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36"
)

PLATFORM_PATTERNS = {
    "instagram": [
        r"https?://(?:www\.)?instagram\.com/(?:reel|p|tv)/([A-Za-z0-9_-]+)",
    ],
    "youtube": [
        r"https?://(?:www\.)?youtube\.com/shorts/([A-Za-z0-9_-]+)",
        r"https?://youtu\.be/([A-Za-z0-9_-]+)",
        r"https?://(?:www\.)?youtube\.com/watch\?v=([A-Za-z0-9_-]+)",
    ],
    "facebook": [
        r"https?://(?:www\.)?facebook\.com/(?:watch|reel|video)(?:/\?v=|\?v=|s/)([0-9]+)",
        r"https?://(?:www\.)?fb\.watch/([A-Za-z0-9_-]+)",
    ],
    "twitter": [
        r"https?://(?:www\.)?(?:twitter|x)\.com/\w+/status/([0-9]+)",
    ],
}


@dataclass
class PlatformMedia:
    platform: str = "unknown"
    media_id: str = ""
    original_url: str = ""
    title: str = ""
    description: str = ""
    author: str = ""
    thumbnail_url: str = ""
    thumbnail_bytes: Optional[bytes] = None
    thumbnail_b64: str = ""
    video_path: Optional[str] = None
    requires_upload: bool = True
    download_attempted: bool = False
    download_error: str = ""
    retrieved_at: str = ""
    raw_metadata: Dict[str, Any] = field(default_factory=dict)


class PlatformHandler:
    """
    Identifies social media platforms, scrapes public og: metadata,
    and attempts yt-dlp download of publicly accessible video content.
    Does NOT bypass authentication, login, or access controls.
    """

    def __init__(self, download_dir: Optional[str] = None):
        self.download_dir = download_dir or os.path.join(
            os.path.dirname(__file__), "..", "..", "..", "..", "uploads", "reeltruth"
        )
        os.makedirs(self.download_dir, exist_ok=True)

    def detect_platform(self, url: str):
        """Returns (platform_name, media_id) or ('unknown', '')."""
        url = url.strip()
        for platform, patterns in PLATFORM_PATTERNS.items():
            for pattern in patterns:
                m = re.search(pattern, url)
                if m:
                    return platform, m.group(1)
        return "unknown", ""

    def handle_url(self, url: str, progress_callback=None) -> PlatformMedia:
        """
        Main entry point: detect platform, fetch public metadata,
        attempt download, return PlatformMedia result.
        """
        import base64

        def _prog(stage: str, pct: int):
            if progress_callback:
                progress_callback(stage, pct)

        url = url.strip()
        platform, media_id = self.detect_platform(url)
        retrieved_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

        result = PlatformMedia(
            platform=platform,
            media_id=media_id,
            original_url=url,
            retrieved_at=retrieved_at,
        )

        if platform == "unknown":
            result.download_error = "Unrecognized URL format. Supported: Instagram Reels, YouTube Shorts, Facebook videos, X/Twitter videos."
            result.requires_upload = True
            return result

        _prog(f"Platform detected: {platform.title()} — fetching metadata", 8)

        # 1. Scrape public og: metadata
        meta = self._fetch_og_metadata(url)
        result.title = meta.get("og_title", "")
        result.description = meta.get("og_description", "")
        result.author = meta.get("author", "")
        result.thumbnail_url = meta.get("og_image", "")
        result.raw_metadata = meta

        # 2. Download thumbnail if available
        if result.thumbnail_url:
            try:
                req = urllib.request.Request(
                    result.thumbnail_url, headers={"User-Agent": USER_AGENT}
                )
                with urllib.request.urlopen(req, timeout=3.0) as r:
                    result.thumbnail_bytes = r.read()
                    result.thumbnail_b64 = base64.b64encode(result.thumbnail_bytes).decode()
            except Exception as e:
                print(f"[PlatformHandler] Thumbnail download failed: {e}")

        _prog(f"Attempting public {platform.title()} video download", 12)

        # 3. Attempt yt-dlp download (public, no-login)
        result.download_attempted = True
        video_path, dl_error = self._attempt_ytdlp_download(url, platform)
        if video_path and os.path.exists(video_path) and os.path.getsize(video_path) > 10000:
            result.video_path = video_path
            result.requires_upload = False
            print(f"[PlatformHandler] Video downloaded: {video_path}")
        else:
            result.requires_upload = True
            result.download_error = dl_error or "Video download was blocked by the platform. Please upload the video file directly."
            print(f"[PlatformHandler] Download not available: {result.download_error}")

        return result

    def _fetch_og_metadata(self, url: str) -> Dict[str, Any]:
        """Scrapes open graph meta tags from the public page."""
        result = {
            "og_title": "", "og_description": "", "og_image": "",
            "og_type": "", "author": ""
        }
        try:
            req = urllib.request.Request(
                url,
                headers={
                    "User-Agent": USER_AGENT,
                    "Accept": "text/html,application/xhtml+xml",
                    "Accept-Language": "en-US,en;q=0.9",
                }
            )
            with urllib.request.urlopen(req, timeout=4.0) as resp:
                html = resp.read().decode("utf-8", errors="ignore")

            for prop in ["og:title", "og:description", "og:image", "og:type"]:
                key = prop.replace("og:", "og_")
                # Try property=... content=... order
                m = re.search(
                    rf'<meta[^>]+property=["\']' + re.escape(prop) + r'["\'][^>]+content=["\'](.*?)["\']',
                    html, re.DOTALL
                )
                if not m:
                    # Try content=... property=... order
                    m = re.search(
                        rf'<meta[^>]+content=["\'](.*?)["\'][^>]+property=["\']' + re.escape(prop) + r'["\']',
                        html, re.DOTALL
                    )
                if m:
                    result[key] = html_lib.unescape(m.group(1)).strip()

            # Try to extract author from title (Instagram pattern: "Name on Instagram: ...")
            title = result.get("og_title", "")
            if " on Instagram" in title:
                author = title.split(" on Instagram")[0].strip()
                result["author"] = author
            elif " on Twitter" in title or " on X" in title:
                author_m = re.search(r'"(.*?)" / X', title)
                result["author"] = author_m.group(1) if author_m else title.split(":")[0].strip()

        except Exception as e:
            print(f"[PlatformHandler] og: metadata fetch error: {e}")
        return result

    def _attempt_ytdlp_download(self, url: str, platform: str) -> tuple:
        """
        Attempts yt-dlp download with no login using an isolated subprocess
        with a strict 8-second wall-clock timeout so it never stalls the server.
        Returns (video_path, error_message).
        """
        try:
            import yt_dlp  # noqa: F401 — availability check
        except ImportError:
            return None, "yt-dlp not installed."

        ts = int(time.time())
        output_tmpl = os.path.join(self.download_dir, f"rt_{ts}.%(ext)s")

        cmd = [
            "python", "-m", "yt_dlp",
            "--no-playlist",
            "--format", "mp4/best[ext=mp4]/best",
            "--output", output_tmpl,
            "--no-check-certificates",
            "--socket-timeout", "4",
            "--retries", "0",
            "--quiet",
            "--no-warnings",
            url,
        ]

        try:
            proc = subprocess.run(
                cmd, capture_output=True, text=True, timeout=8
            )
            stderr = proc.stderr or ""

            for f in os.listdir(self.download_dir):
                full_path = os.path.join(self.download_dir, f)
                if f.startswith(f"rt_{ts}") and os.path.isfile(full_path):
                    if os.path.getsize(full_path) > 10000:
                        return full_path, None

            if "login" in stderr.lower() or "log in" in stderr.lower() or "authentication" in stderr.lower():
                return None, "Platform requires login to access this video. Please upload the video file directly."
            if "private" in stderr.lower():
                return None, "This content is private or restricted. Please upload the video file directly."
            return None, f"Download not available for this {platform} content. Please upload the video file directly."

        except subprocess.TimeoutExpired:
            return None, "Platform video download timed out (8s). Analyzed public metadata/poster instead; upload the video file for full forensics."
        except Exception:
            return None, f"Download not available for this {platform} content. Please upload the video file directly."
