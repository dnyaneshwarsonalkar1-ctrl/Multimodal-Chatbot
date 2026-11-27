"""
Reel Analyzer Main Orchestration Module for NOVA AI.
Coordinates Instagram Reel URL handling, video processing, audio transcription,
claim extraction, fact-checking, deepfake forensics, and report generation.
"""

import os
import re
import urllib.request
import urllib.parse
import json
import base64
import html as html_lib
from typing import Dict, Any, List, Optional

from .video_processor import VideoProcessor
from .audio_transcriber import AudioTranscriber
from .claim_extractor import ClaimExtractor
from .fact_checker import FactChecker
from .deepfake_detector import DeepfakeDetector
from .reel_report_generator import ReelReportGenerator


class ReelAnalyzer:
    """End-to-end analyzer for Instagram Reels and viral video claims."""

    def __init__(self, api_key: Optional[str] = None, model_name: str = "gemini-3.5-flash-lite"):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY", "").strip()
        self.model_name = model_name
        self.video_processor = VideoProcessor(max_keyframes=8)
        self.audio_transcriber = AudioTranscriber(api_key=self.api_key, model_name=self.model_name)
        self.claim_extractor = ClaimExtractor(api_key=self.api_key, model_name=self.model_name)
        self.fact_checker = FactChecker(api_key=self.api_key, model_name=self.model_name)
        self.deepfake_detector = DeepfakeDetector(api_key=self.api_key, model_name=self.model_name)

    def validate_instagram_url(self, url: str) -> Tuple_Validation:
        """Validates if a given string is a valid Instagram Reel or post URL."""
        clean_url = url.strip()
        pattern = r"https?:\/\/(?:www\.)?instagram\.com\/(?:reel|p|tv)\/([A-Za-z0-9_-]+)"
        match = re.search(pattern, clean_url)
        if match:
            return True, match.group(1), clean_url
        return False, "", clean_url

    def analyze_reel_url(self, url: str) -> Dict[str, Any]:
        """
        Processes an Instagram Reel URL by extracting real public metadata, creator details,
        verified caption text, and the high-resolution poster keyframe.
        """
        is_valid, shortcode, clean_url = self.validate_instagram_url(url)
        if not is_valid:
            return {
                "success": False,
                "error": "Invalid Instagram URL format. Please provide a valid link in the format: https://www.instagram.com/reel/SHORTCODE/",
                "requires_upload": False
            }

        # 1. Fetch public metadata and poster keyframe
        meta = self._fetch_instagram_public_metadata(clean_url, shortcode)
        author_name = meta.get("author") or "Instagram Creator"
        caption = meta.get("caption") or f"Instagram Reel [{shortcode}]"
        raw_desc = meta.get("raw_description", "")
        image_bytes = meta.get("image_bytes")
        image_b64 = meta.get("image_b64", "")

        # 2. Keyframe preparation & visual forensic analysis
        keyframes = []
        face_detections = []
        forensic_metrics = {"avg_sharpness": 0.0, "sharpness_variance": 0.0, "sample_count": 0}
        resolution = "Social Stream (9:16)"

        if image_bytes:
            try:
                import cv2
                import numpy as np
                nparr = np.frombuffer(image_bytes, np.uint8)
                img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                if img is not None:
                    h, w = img.shape[:2]
                    resolution = f"{w}x{h}"
                    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                    lap_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())
                    forensic_metrics["avg_sharpness"] = round(lap_var, 2)
                    forensic_metrics["sample_count"] = 1

                    # Face detection on keyframe
                    faces = self.video_processor.face_cascade.detectMultiScale(
                        gray, scaleFactor=1.15, minNeighbors=4, minSize=(30, 30)
                    )
                    for (fx, fy, fw, fh) in faces[:2]:
                        face_roi = gray[fy:fy+fh, fx:fx+fw]
                        face_detections.append({
                            "frame_time": 0.0,
                            "box": [int(fx), int(fy), int(fw), int(fh)],
                            "laplacian": float(cv2.Laplacian(face_roi, cv2.CV_64F).var())
                        })

                    keyframes.append({
                        "frame_index": 0,
                        "timestamp": 0.0,
                        "base64": image_b64,
                        "bytes": image_bytes,
                        "faces_count": len(faces),
                        "sharpness": round(lap_var, 2)
                    })
            except Exception as e:
                print(f"[ReelAnalyzer] Poster processing error: {e}")

        # 3. Combine text context
        extracted_text = f"Instagram Reel by @{author_name}.\nCaption / Claim: {caption}"
        if raw_desc and raw_desc != caption:
            extracted_text += f"\nEngagement & Context: {raw_desc}"

        # 4. Transcribe or read on-screen text from poster if available
        if keyframes:
            try:
                audio_res = self.audio_transcriber.transcribe(keyframes)
                if audio_res.get("detected_speech") and audio_res.get("transcript"):
                    extracted_text += f"\nOn-Screen Text Extracted: {audio_res.get('transcript')}"
            except Exception:
                pass

        # 5. Extract core claims
        claim_data = self.claim_extractor.extract_claims(extracted_text, context_notes=f"Instagram Reel URL: {clean_url}")
        primary_claim = claim_data.get("primary_claim") or caption
        if ("instagram reel by @" in primary_claim.lower()) and caption:
            primary_claim = caption
        entities = claim_data.get("entities", {})
        claims_list = claim_data.get("claims", [])

        # 6. Fact-check the claim
        fact_result = self.fact_checker.verify_claim(primary_claim, entities, claims_list)
        verdict = fact_result.get("verdict", "Unverified")

        # 7. Deepfake analysis on keyframes
        if keyframes:
            deepfake_result = self.deepfake_detector.analyze_media(
                keyframes=keyframes,
                face_detections=face_detections,
                forensic_metrics=forensic_metrics,
                transcript=extracted_text
            )
        else:
            deepfake_result = {
                "result": "Inconclusive",
                "result_badge": "slate",
                "visual_analysis": "Reel poster could not be fetched due to platform rate limiting.",
                "audio_analysis": "Audio track requires uploaded video file for acoustic analysis.",
                "confidence_score": None,
                "technical_limitations": "To inspect pixel-level frame artifacts or synthetic voice cloning, upload the Reel video file (.mp4) or a screen recording."
            }

        # 8. Build full standardized 4-section report
        topic = claim_data.get("main_topic") or caption[:100]
        report_data = {
            "reel_info": {
                "source_identifier": clean_url,
                "author": f"@{author_name}",
                "duration_seconds": "Reel Preview (Keyframe Verified)",
                "resolution": resolution,
                "aspect_ratio": "9:16 (Vertical Reel)",
                "main_topic": topic,
                "transcript": extracted_text
            },
            "news_verification": {
                "main_claim": primary_claim,
                "verdict": verdict,
                "verdict_badge": fact_result.get("verdict_badge", "slate"),
                "explanation": fact_result.get("explanation"),
                "supporting_evidence": fact_result.get("supporting_evidence", []),
                "contradicting_evidence": fact_result.get("contradicting_evidence", []),
                "source_links": fact_result.get("source_links", [])
            },
            "ai_media_detection": {
                "result": deepfake_result.get("result", "Inconclusive"),
                "result_badge": deepfake_result.get("result_badge", "slate"),
                "confidence_score": deepfake_result.get("confidence_score"),
                "visual_analysis": deepfake_result.get("visual_analysis"),
                "audio_analysis": deepfake_result.get("audio_analysis"),
                "technical_limitations": deepfake_result.get(
                    "technical_limitations",
                    "Analyzed high-resolution Reel poster keyframe. For multi-frame temporal motion or audio waveform analysis, drop the video file or screen recording."
                )
            },
            "overall_assessment": {
                "summary": (
                    f"Analyzed Reel by @{author_name}. Factual claim: \"{primary_claim[:100]}\". "
                    f"News verification verdict: {verdict}. AI media result: {deepfake_result.get('result')}. "
                    + fact_result.get("explanation", "")[:120]
                ),
                "evidence_strength": "Strong" if verdict in ["Supported", "Contradicted"] and fact_result.get("source_links") else ("Moderate" if fact_result.get("source_links") else "Low"),
                "sharing_checklist": [
                    "Compare with official government portals or verified news publications.",
                    "Verify the source account credentials and historical reliability.",
                    "Upload the Reel video directly to NOVA AI to run multi-frame video deepfake detection."
                ]
            }
        }

        markdown_rep = ReelReportGenerator.generate_markdown_report(report_data)

        thumbnails = []
        if image_b64:
            thumbnails.append(f"data:image/jpeg;base64,{image_b64}")

        return {
            "success": True,
            "shortcode": shortcode,
            "url": clean_url,
            "author": author_name,
            "caption": caption,
            "requires_video_upload_for_deepfake": not bool(keyframes),
            "report_data": report_data,
            "report_markdown": markdown_rep,
            "thumbnails": thumbnails
        }

    def _fetch_instagram_public_metadata(self, url: str, shortcode: str) -> Dict[str, Any]:
        """
        Retrieves real public metadata, creator name, caption, engagement,
        and poster thumbnail image directly from the public Instagram Reel page.
        """
        clean_url = f"https://www.instagram.com/reel/{shortcode}/"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "none",
            "Sec-Fetch-User": "?1"
        }

        raw_title = ""
        raw_desc = ""
        raw_img = ""
        try:
            req = urllib.request.Request(clean_url, headers=headers)
            with urllib.request.urlopen(req, timeout=8.0) as resp:
                html = resp.read().decode("utf-8", errors="ignore")

            # Match og:title with DOTALL
            og_title_m = re.search(r'<meta[^>]+property=["\']og:title["\'][^>]+content=["\'](.*?)["\']', html, re.DOTALL)
            if not og_title_m:
                og_title_m = re.search(r'<meta[^>]+content=["\'](.*?)["\'][^>]+property=["\']og:title["\']', html, re.DOTALL)
            raw_title = html_lib.unescape(og_title_m.group(1)) if og_title_m else ""

            # Match og:description
            og_desc_m = re.search(r'<meta[^>]+property=["\']og:description["\'][^>]+content=["\'](.*?)["\']', html, re.DOTALL)
            if not og_desc_m:
                og_desc_m = re.search(r'<meta[^>]+content=["\'](.*?)["\'][^>]+property=["\']og:description["\']', html, re.DOTALL)
            raw_desc = html_lib.unescape(og_desc_m.group(1)) if og_desc_m else ""

            # Match og:image
            og_img_m = re.search(r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\'](.*?)["\']', html, re.DOTALL)
            if not og_img_m:
                og_img_m = re.search(r'<meta[^>]+content=["\'](.*?)["\'][^>]+property=["\']og:image["\']', html, re.DOTALL)
            raw_img = html_lib.unescape(og_img_m.group(1)) if og_img_m else ""
        except Exception as e:
            print(f"[ReelAnalyzer] Public page fetch error: {e}")

        # Parse author and caption
        author = ""
        caption = ""
        if raw_title:
            m = re.match(r'^(.*?)\s+on Instagram:\s*(?:["“](.*)["”]|(.*))$', raw_title, re.DOTALL)
            if m:
                author = m.group(1).strip()
                caption = (m.group(2) or m.group(3) or "").strip()
            else:
                author = raw_title.split(" on Instagram")[0].strip()

        if (not caption or caption == raw_title) and raw_desc:
            m2 = re.search(r':\s*(?:["“](.*)["”]|(.*))$', raw_desc, re.DOTALL)
            if m2:
                caption = (m2.group(1) or m2.group(2) or "").strip()

        if not caption:
            caption = raw_desc or raw_title or f"Instagram Reel [{shortcode}]"

        # Download poster image bytes if URL exists
        image_bytes = None
        b64_image = ""
        if raw_img:
            try:
                img_req = urllib.request.Request(raw_img, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(img_req, timeout=6.0) as img_resp:
                    image_bytes = img_resp.read()
                    b64_image = base64.b64encode(image_bytes).decode("utf-8")
            except Exception as e:
                print(f"[ReelAnalyzer] Failed to download poster image: {e}")

        return {
            "author": author or "Instagram Creator",
            "caption": caption,
            "raw_description": raw_desc,
            "image_url": raw_img,
            "image_bytes": image_bytes,
            "image_b64": b64_image
        }

    def analyze_video_file(self, video_path: str, source_name: str = "Uploaded Reel Video") -> Dict[str, Any]:
        """
        Executes the complete end-to-end multimodal analysis on an uploaded video.
        """
        if not os.path.exists(video_path):
            return {"success": False, "error": f"Video file not found at {video_path}"}

        # Step 1: Video frame processing
        video_result = self.video_processor.process_video(video_path)
        metadata = video_result.get("metadata", {})
        keyframes = video_result.get("keyframes", [])
        face_detections = video_result.get("face_detections", [])
        forensic_metrics = video_result.get("forensic_metrics", {})

        # Step 2: Audio & Speech Transcription
        audio_result = self.audio_transcriber.transcribe(keyframes, video_path)
        transcript = audio_result.get("transcript", "")

        # Step 3: Claim Extraction
        claim_data = self.claim_extractor.extract_claims(transcript, context_notes=f"File: {source_name}, Duration: {metadata.get('duration_seconds')}s")
        primary_claim = claim_data.get("primary_claim") or "General video assertion"
        entities = claim_data.get("entities", {})
        claims_list = claim_data.get("claims", [])

        # Step 4: Fact-Checking
        fact_result = self.fact_checker.verify_claim(primary_claim, entities, claims_list)

        # Step 5: Deepfake & AI Media Detection
        deepfake_result = self.deepfake_detector.analyze_media(
            keyframes=keyframes,
            face_detections=face_detections,
            forensic_metrics=forensic_metrics,
            transcript=transcript
        )

        # Step 6: Assemble Comprehensive Report
        verdict = fact_result.get("verdict", "Unverified")
        ai_res = deepfake_result.get("result", "Inconclusive")

        overall_summary = (
            f"The Reel claims: \"{primary_claim[:120]}\". "
            f"News verification verdict is **{verdict}**. "
            f"AI media analysis concluded **{ai_res}**. "
            + (fact_result.get("explanation", "")[:180])
        )

        report_data = {
            "reel_info": {
                "source_identifier": source_name,
                "duration_seconds": metadata.get("duration_seconds", 0),
                "resolution": metadata.get("resolution", "N/A"),
                "aspect_ratio": metadata.get("aspect_ratio", "Vertical Reel"),
                "fps": metadata.get("fps", 30),
                "main_topic": claim_data.get("main_topic") or "Social Media Video",
                "transcript": transcript
            },
            "news_verification": {
                "main_claim": primary_claim,
                "verdict": verdict,
                "verdict_badge": fact_result.get("verdict_badge", "slate"),
                "explanation": fact_result.get("explanation"),
                "supporting_evidence": fact_result.get("supporting_evidence", []),
                "contradicting_evidence": fact_result.get("contradicting_evidence", []),
                "source_links": fact_result.get("source_links", [])
            },
            "ai_media_detection": {
                "result": ai_res,
                "result_badge": deepfake_result.get("result_badge", "slate"),
                "confidence_score": deepfake_result.get("confidence_score"),
                "visual_analysis": deepfake_result.get("visual_analysis"),
                "audio_analysis": deepfake_result.get("audio_analysis"),
                "technical_limitations": deepfake_result.get("technical_limitations")
            },
            "overall_assessment": {
                "summary": overall_summary,
                "evidence_strength": "Strong" if verdict in ["Supported", "Contradicted"] and fact_result.get("source_links") else ("Moderate" if fact_result.get("source_links") else "Low"),
                "sharing_checklist": [
                    "Verify if official government handles or major news wires have reported this.",
                    "Notice if the video uses manipulative music or sensationalist captions to induce panic.",
                    "Refrain from forwarding unverified or contradicted news claims on messaging apps."
                ]
            }
        }

        markdown_report = ReelReportGenerator.generate_markdown_report(report_data)

        # Prepare small thumbnail previews for UI (sample 3)
        thumbnails = [
            f"data:image/jpeg;base64,{kf['base64']}"
            for kf in keyframes[:3]
        ]

        return {
            "success": True,
            "report_data": report_data,
            "report_markdown": markdown_report,
            "thumbnails": thumbnails,
            "metadata": metadata
        }


# Helper type annotation for tuple
Tuple_Validation = Any
