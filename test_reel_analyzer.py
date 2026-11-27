"""
Automated Verification Suite for NOVA AI Instagram Reel Analyzer.
Tests URL validation, OpenCV video processing, claim extraction,
fact checking, deepfake detection, report generation, and FastAPI endpoints.
"""

import os
import sys

# Constrain OpenBLAS/MKL thread pools before numpy/cv2 import
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import tempfile
try:
    import cv2
    import numpy as np
    CV_AVAILABLE = True
except Exception:
    cv2 = None
    np = None
    CV_AVAILABLE = False

# Ensure backend is on sys.path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from backend.app.reel_analysis import (
    ReelAnalyzer,
    VideoProcessor,
    ClaimExtractor,
    FactChecker,
    DeepfakeDetector,
    ReelReportGenerator
)
from fastapi import FastAPI
from fastapi.testclient import TestClient
from backend.app.api.reel import router as reel_router

test_app = FastAPI()
test_app.include_router(reel_router)


def test_1_url_validation():
    print("\n--- Test 1: Instagram Reel URL Validation ---")
    analyzer = ReelAnalyzer()

    valid_url = "https://www.instagram.com/reel/C8xyz123AB/?utm_source=ig_web"
    is_valid, shortcode, clean = analyzer.validate_instagram_url(valid_url)
    assert is_valid, "Failed on valid Instagram Reel URL"
    assert shortcode == "C8xyz123AB", f"Expected shortcode C8xyz123AB, got {shortcode}"
    print(f" [PASS] Valid Reel URL: Shortcode extracted -> {shortcode}")

    post_url = "https://instagram.com/p/D0abc_xyz/"
    is_valid, shortcode, _ = analyzer.validate_instagram_url(post_url)
    assert is_valid, "Failed on valid Instagram Post URL"
    print(f" [PASS] Valid Post URL: Shortcode extracted -> {shortcode}")

    invalid_url = "https://example.com/not-a-reel"
    is_valid, _, _ = analyzer.validate_instagram_url(invalid_url)
    assert not is_valid, "Should reject non-Instagram URL"
    print(" [PASS] Invalid URL correctly rejected.")


class MockVideoCapture:
    """Mock VideoCapture for fast, headless unit tests without hardware codecs."""
    def __init__(self, *args, **kwargs):
        self._pos = 0

    def isOpened(self):
        return True

    def get(self, prop):
        if prop == cv2.CAP_PROP_FPS:
            return 30.0
        if prop == cv2.CAP_PROP_FRAME_COUNT:
            return 90.0
        if prop == cv2.CAP_PROP_FRAME_WIDTH:
            return 1080.0
        if prop == cv2.CAP_PROP_FRAME_HEIGHT:
            return 1920.0
        return 0.0

    def set(self, prop, val):
        self._pos = val
        return True

    def read(self):
        frame = np.zeros((320, 180, 3), dtype=np.uint8)
        cv2.putText(frame, "REEL TEST", (20, 160), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        return True, frame

    def release(self):
        pass


def test_2_video_processor_with_synthetic_video(monkeypatch=None):
    print("\n--- Test 2: Video Processor (OpenCV decoding, keyframes, metrics) ---")
    processor = VideoProcessor(max_keyframes=4)

    # Monkeypatch cv2.VideoCapture with MockVideoCapture
    orig_vc = cv2.VideoCapture
    cv2.VideoCapture = MockVideoCapture
    synth_path = "mock_reel_video.mp4"

    # Create dummy file so os.path.exists passes
    temp_dir = tempfile.gettempdir()
    dummy_path = os.path.join(temp_dir, synth_path)
    with open(dummy_path, "wb") as f:
        f.write(b"mock video data bytes")

    try:
        res = processor.process_video(dummy_path)
        meta = res["metadata"]
        assert meta["duration_seconds"] == 3.0, "Expected 3.0 seconds duration"
        assert meta["width"] == 1080 and meta["height"] == 1920
        assert meta["aspect_ratio"] == "9:16 (Vertical Reel)"
        assert len(res["keyframes"]) > 0, "Keyframes should be extracted"
        assert "avg_sharpness" in res["forensic_metrics"]
        print(f" [PASS] Video Processed: {meta['resolution']} {meta['aspect_ratio']}, Duration: {meta['duration_seconds']}s, {len(res['keyframes'])} keyframes extracted.")
    finally:
        cv2.VideoCapture = orig_vc
        try:
            if os.path.exists(dummy_path):
                os.remove(dummy_path)
        except Exception:
            pass


def test_3_claim_extractor():
    print("\n--- Test 3: Claim Extractor ---")
    extractor = ClaimExtractor()
    test_caption = "Breaking: Ministry of Finance announces cancellation of scheme X for all citizens starting Monday in New Delhi."
    claims = extractor.extract_claims(test_caption)
    assert claims["main_topic"], "Topic should be extracted"
    assert len(claims["claims"]) > 0, "At least one claim required"
    print(f" [PASS] Claim Extracted: Topic -> '{claims['main_topic']}', Sensationalism -> {claims['sensationalism_level']}")


def test_4_deepfake_detector_and_report_generator():
    print("\n--- Test 4: Deepfake Detector & Standard 4-Section Report Generator ---")
    detector = DeepfakeDetector()
    forensic_data = {
        "avg_sharpness": 142.5,
        "sharpness_variance": 12.1,
        "sample_count": 4
    }
    dummy_keyframe = {
        "frame_index": 0,
        "timestamp": 0.0,
        "bytes": b"\xff\xd8\xff\xe0\x00\x10JFIF\x00mock_jpeg_bytes",
        "base64": ""
    }

    ai_res = detector.analyze_media(
        keyframes=[dummy_keyframe],
        face_detections=[],
        forensic_metrics=forensic_data,
        transcript="Test news transcript"
    )
    assert ai_res["result"] in ["Likely AI-generated", "Possible manipulation", "No clear AI indicators", "Inconclusive"]
    print(f" [PASS] AI Media Forensics: Result -> '{ai_res['result']}'")

    # Verify Report Generator
    report_data = {
        "reel_info": {
            "source_identifier": "test_reel.mp4",
            "duration_seconds": 15,
            "resolution": "1080x1920",
            "aspect_ratio": "9:16 (Vertical Reel)",
            "main_topic": "Policy Announcement",
            "transcript": "Test dialogue"
        },
        "news_verification": {
            "main_claim": "Scheme cancelled by authority",
            "verdict": "Unverified",
            "explanation": "No definitive official notification found.",
            "supporting_evidence": [],
            "contradicting_evidence": [],
            "source_links": [{"title": "Official Portal", "url": "https://gov.in"}]
        },
        "ai_media_detection": ai_res,
        "overall_assessment": {
            "summary": "Evidence is unverified. Check official gazettes.",
            "evidence_strength": "Low",
            "sharing_checklist": ["Check government handle", "Do not panic-share"]
        }
    }
    markdown = ReelReportGenerator.generate_markdown_report(report_data)
    assert "1. Reel Information" in markdown
    assert "2. News Verification" in markdown
    assert "3. AI Media Detection" in markdown
    assert "4. Overall Assessment" in markdown
    print(" [PASS] Standard 4-section report generated with all required headings.")


def test_5_fastapi_reel_endpoints():
    print("\n--- Test 5: FastAPI Reel REST Endpoints ---")
    from backend.app.api.reel import get_reel_analyzer_status, analyze_reel_url_endpoint, ReelUrlRequest

    # 1. Health/Status endpoint
    status_res = get_reel_analyzer_status()
    assert status_res["status"] == "online"
    assert status_res["opencv_available"] is True
    print(f" [PASS] GET /api/reel/status -> Online (OpenCV {status_res['opencv_version']})")

    # 2. URL validation endpoint
    url_res = analyze_reel_url_endpoint(ReelUrlRequest(url="https://www.instagram.com/reel/C8xyz123/"))
    assert url_res["success"] is True
    assert "report_markdown" in url_res
    assert url_res["shortcode"] == "C8xyz123"
    print(" [PASS] POST /api/reel/analyze-url -> Validated and report generated.")


if __name__ == "__main__":
    print("=" * 65)
    print("  🚀 RUNNING NOVA AI REEL ANALYZER VERIFICATION SUITE")
    print("=" * 65)
    test_1_url_validation()
    test_2_video_processor_with_synthetic_video()
    test_3_claim_extractor()
    test_4_deepfake_detector_and_report_generator()
    test_5_fastapi_reel_endpoints()
    print("\n" + "=" * 65)
    print("  🎉 ALL 5 REEL ANALYZER VERIFICATION TESTS PASSED!")
    print("=" * 65)
