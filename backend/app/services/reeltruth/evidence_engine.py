"""
Evidence Engine — Orchestrates the full ReelTruth analysis pipeline.
Compiles frame events, OCR, transcript, claims, and verification into
a unified structured investigation result.
"""

import os
import time
from typing import Dict, Any, Optional, Callable

from .platform_handler import PlatformHandler, PlatformMedia
from .video_processor import VideoProcessor
from .frame_extractor import FrameExtractor
from .audio_extractor import AudioExtractor
from .speech_transcriber import SpeechTranscriber
from .ocr_engine import OCREngine
from .visual_forensics import VisualForensics
from .temporal_analyzer import TemporalAnalyzer
from .deepfake_detector import DeepfakeDetector
from .claim_extractor import ClaimExtractor
from .news_verifier import NewsVerifier


class EvidenceEngine:
    """
    Main orchestrator for the ReelTruth Intelligence Engine.
    Runs all analysis modules in sequence and compiles the final investigation report.
    """

    def __init__(self, api_key: Optional[str] = None, model_name: str = "gemini-3.5-flash-lite"):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY", "").strip()
        self.model_name = model_name
        self.platform_handler = PlatformHandler()
        self.video_processor = VideoProcessor()
        self.frame_extractor = FrameExtractor(max_frames=6)
        self.audio_extractor = AudioExtractor()
        self.speech_transcriber = SpeechTranscriber(api_key=self.api_key, model_name=self.model_name)
        self.ocr_engine = OCREngine()
        self.visual_forensics = VisualForensics()
        self.temporal_analyzer = TemporalAnalyzer()
        self.deepfake_detector = DeepfakeDetector()
        self.claim_extractor = ClaimExtractor(api_key=self.api_key, model_name=self.model_name)
        self.news_verifier = NewsVerifier(api_key=self.api_key, model_name=self.model_name)

    def investigate_url(
        self,
        url: str,
        progress_callback: Optional[Callable[[str, int], None]] = None,
    ) -> Dict[str, Any]:
        """
        Full investigation for a social media URL.
        Fetches public metadata, attempts download, runs analysis pipeline.
        """
        def progress(stage: str, pct: int):
            if progress_callback:
                progress_callback(stage, pct)
            print(f"[EvidenceEngine] {pct}% — {stage}")

        start_time = time.time()
        progress("Identifying platform and fetching public metadata", 5)

        # Step 1: Platform detection + metadata fetch + download attempt
        media = self.platform_handler.handle_url(url, progress_callback=progress)

        progress("Metadata retrieved", 15)

        result = {
            "input_type": "url",
            "original_url": url,
            "platform": media.platform,
            "media_id": media.media_id,
            "author": media.author,
            "title": media.title,
            "description": media.description,
            "thumbnail_b64": media.thumbnail_b64,
            "retrieved_at": media.retrieved_at,
            "requires_upload": media.requires_upload,
            "download_status": "failed" if media.requires_upload else "success",
            "download_note": media.download_error or "",
        }

        # Step 2: If we got a video, run full pipeline
        if media.video_path and not media.requires_upload:
            video_result = self._run_video_pipeline(media.video_path, media, progress)
            result.update(video_result)
        else:
            # URL-only mode: analyze thumbnail + metadata only
            progress("Running poster/thumbnail analysis", 40)
            thumbnail_keyframes = self._thumbnail_keyframes(media)
            result.update(
                self._run_thumbnail_pipeline(media, thumbnail_keyframes, progress)
            )

        result["analysis_duration_seconds"] = round(time.time() - start_time, 2)
        progress("Investigation complete", 100)
        return result

    def investigate_video(
        self,
        video_path: str,
        source_name: str = "Uploaded Video",
        platform: str = "uploaded",
        url: str = "",
        progress_callback: Optional[Callable[[str, int], None]] = None,
    ) -> Dict[str, Any]:
        """Full investigation for an uploaded video file."""
        def progress(stage: str, pct: int):
            if progress_callback:
                progress_callback(stage, pct)
            print(f"[EvidenceEngine] {pct}% — {stage}")

        start_time = time.time()

        result = {
            "input_type": "video_upload",
            "original_url": url,
            "platform": platform,
            "source_name": source_name,
            "requires_upload": False,
            "download_status": "uploaded",
        }

        video_result = self._run_video_pipeline(video_path, None, progress, source_name=source_name)
        result.update(video_result)
        result["analysis_duration_seconds"] = round(time.time() - start_time, 2)
        progress("Investigation complete", 100)
        return result

    def _run_video_pipeline(
        self,
        video_path: str,
        media: Optional[PlatformMedia],
        progress: Callable,
        source_name: str = "",
    ) -> Dict[str, Any]:
        """Runs complete video analysis pipeline."""

        # Video metadata
        progress("Extracting video metadata", 20)
        video_meta = self.video_processor.get_metadata(video_path)

        # Frame extraction
        progress("Extracting keyframes", 30)
        keyframes = self.frame_extractor.extract_keyframes(video_path)

        # Audio extraction
        progress("Extracting audio track", 40)
        import tempfile
        tmp_dir = tempfile.gettempdir()
        wav_path, audio_status = self.audio_extractor.extract_audio(video_path, tmp_dir)

        # Speech transcription
        progress("Transcribing speech", 50)
        transcript_result = {"transcript": "", "detected_speech": False, "error": audio_status}
        if wav_path:
            transcript_result = self.speech_transcriber.transcribe_wav(wav_path)
            # Cleanup temp wav
            try:
                os.remove(wav_path)
            except Exception:
                pass

        transcript = transcript_result.get("transcript", "")
        speech_segments = transcript_result.get("segments", [])

        # OCR on frames
        progress("Extracting on-screen text (OCR)", 60)
        ocr_results = self.ocr_engine.extract_text_from_frames(keyframes)
        combined_ocr = self.ocr_engine.get_all_text(ocr_results)

        # Enrich keyframes with OCR text
        for i, kf in enumerate(keyframes):
            if i < len(ocr_results):
                kf["ocr_text"] = ocr_results[i].get("ocr_text", "")

        # Visual forensics
        progress("Running visual forensics", 70)
        forensics = self.visual_forensics.analyze_frames(keyframes)

        # Temporal analysis
        progress("Analyzing temporal consistency", 75)
        temporal = self.temporal_analyzer.analyze(keyframes, forensics.get("per_frame", []))

        # Deepfake assessment
        progress("Computing media authenticity assessment", 80)
        deepfake = self.deepfake_detector.assess(
            visual_forensics=forensics,
            temporal_analysis=temporal,
            audio_result=transcript_result,
            keyframe_count=len(keyframes),
        )

        # Claim extraction
        progress("Extracting factual claims", 85)
        caption = (media.description or media.title) if media else ""
        claims_data = self.claim_extractor.extract(
            transcript=transcript,
            ocr_text=combined_ocr,
            platform=media.platform if media else "uploaded",
            url=media.original_url if media else "",
            caption=caption,
        )

        # News verification
        progress("Verifying claims against web sources", 92)
        verification = self.news_verifier.verify(
            primary_claim=claims_data.get("primary_claim", ""),
            entities=claims_data.get("entities", {}),
            claims_list=claims_data.get("claims", []),
            is_news_claim=claims_data.get("is_news_claim", True),
        )

        return {
            "video_metadata": video_meta,
            "keyframes_count": len(keyframes),
            "keyframes": keyframes,
            "audio_status": audio_status,
            "transcript": transcript,
            "speech_segments": speech_segments,
            "transcript_method": transcript_result.get("method", "none"),
            "ocr_results": ocr_results,
            "combined_ocr_text": combined_ocr,
            "visual_forensics": forensics,
            "temporal_analysis": temporal,
            "deepfake_assessment": deepfake,
            "claims_data": claims_data,
            "verification": verification,
        }

    def _thumbnail_keyframes(self, media: PlatformMedia):
        """Wraps thumbnail as a single keyframe for poster-only analysis."""
        if not media.thumbnail_bytes:
            return []
        return [{
            "frame_index": 0,
            "timestamp": 0.0,
            "base64": media.thumbnail_b64,
            "bytes": media.thumbnail_bytes,
            "width": 0,
            "height": 0,
            "sharpness": 0.0,
            "is_scene_change": False,
            "ocr_text": "",
        }]

    def _run_thumbnail_pipeline(
        self, media: PlatformMedia, thumbnail_keyframes: list, progress: Callable
    ) -> Dict[str, Any]:
        """Lightweight analysis for URL-only mode (no downloadable video)."""

        # Visual forensics on thumbnail
        progress("Analyzing thumbnail/poster frame", 50)
        forensics = self.visual_forensics.analyze_frames(thumbnail_keyframes)

        # OCR on thumbnail
        progress("Extracting text from poster", 60)
        ocr_results = self.ocr_engine.extract_text_from_frames(thumbnail_keyframes)
        combined_ocr = self.ocr_engine.get_all_text(ocr_results)

        # Temporal not applicable for single frame
        temporal = {"timeline": [], "edits_detected": 0, "consistency_score": None, "cuts": []}

        # Deepfake assessment — limited
        deepfake = self.deepfake_detector.assess(
            visual_forensics=forensics,
            temporal_analysis=temporal,
            audio_result=None,
            keyframe_count=len(thumbnail_keyframes),
        )

        # Claims from title + description
        progress("Extracting claims from metadata", 75)
        claims_data = self.claim_extractor.extract(
            transcript="",
            ocr_text=combined_ocr,
            platform=media.platform,
            url=media.original_url,
            caption=media.description or media.title,
        )

        # News verification
        progress("Verifying claims against web sources", 88)
        verification = self.news_verifier.verify(
            primary_claim=claims_data.get("primary_claim", ""),
            entities=claims_data.get("entities", {}),
            claims_list=claims_data.get("claims", []),
            is_news_claim=claims_data.get("is_news_claim", True),
        )

        return {
            "video_metadata": None,
            "keyframes_count": len(thumbnail_keyframes),
            "keyframes": thumbnail_keyframes,
            "audio_status": "No video downloaded — audio analysis requires video upload.",
            "transcript": "",
            "speech_segments": [],
            "transcript_method": "none",
            "ocr_results": ocr_results,
            "combined_ocr_text": combined_ocr,
            "visual_forensics": forensics,
            "temporal_analysis": temporal,
            "deepfake_assessment": deepfake,
            "claims_data": claims_data,
            "verification": verification,
        }
