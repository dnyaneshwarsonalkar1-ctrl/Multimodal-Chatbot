"""
Audio Extractor — Extract audio track from video using ffmpeg subprocess.
Falls back gracefully if ffmpeg is not on PATH.
"""

import os
import subprocess
import tempfile
import shutil
from typing import Optional, Tuple


def find_ffmpeg() -> Optional[str]:
    """Find ffmpeg binary on PATH or common locations."""
    # Check PATH
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg:
        return ffmpeg
    # Common Windows locations
    common = [
        r"C:\ffmpeg\bin\ffmpeg.exe",
        r"C:\Program Files\ffmpeg\bin\ffmpeg.exe",
        r"C:\tools\ffmpeg\bin\ffmpeg.exe",
    ]
    for path in common:
        if os.path.exists(path):
            return path
    return None


class AudioExtractor:
    """Extracts audio from video file using ffmpeg."""

    def __init__(self):
        self.ffmpeg_path = find_ffmpeg()
        self.available = self.ffmpeg_path is not None

    def extract_audio(self, video_path: str, output_dir: Optional[str] = None) -> Tuple[Optional[str], str]:
        """
        Extracts WAV audio from the video.
        Returns (wav_path, status_message).
        wav_path is None if extraction failed.
        """
        if not os.path.exists(video_path):
            return None, f"Video file not found: {video_path}"

        if not self.available:
            return None, (
                "ffmpeg is not installed or not on PATH. "
                "Audio transcription requires ffmpeg. "
                "Install from https://ffmpeg.org/download.html and add to PATH."
            )

        out_dir = output_dir or tempfile.gettempdir()
        base = os.path.splitext(os.path.basename(video_path))[0]
        wav_path = os.path.join(out_dir, f"{base}_audio.wav")

        try:
            cmd = [
                self.ffmpeg_path,
                "-y",
                "-i", video_path,
                "-vn",
                "-acodec", "pcm_s16le",
                "-ar", "16000",
                "-ac", "1",
                wav_path
            ]
            result = subprocess.run(
                cmd, capture_output=True, text=True, timeout=60
            )
            if os.path.exists(wav_path) and os.path.getsize(wav_path) > 100:
                return wav_path, "Audio extracted successfully."
            else:
                err = result.stderr[-300:] if result.stderr else "Unknown error"
                return None, f"ffmpeg extraction failed: {err}"
        except subprocess.TimeoutExpired:
            return None, "Audio extraction timed out (60s)."
        except Exception as e:
            return None, f"Audio extraction error: {str(e)}"
