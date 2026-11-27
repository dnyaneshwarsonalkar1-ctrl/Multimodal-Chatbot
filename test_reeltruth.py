"""
Automated test suite for NOVA AI 3.0 — ReelTruth Intelligence Engine.
Tests platform detection, job manager, video forensics pipeline,
claim extraction, report generation (JSON/Markdown/PDF), and API endpoints.
"""

import os
import sys
import tempfile
import unittest

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "backend"))

from app.services.reeltruth.platform_handler import PlatformHandler
from app.services.reeltruth.job_manager import JobManager, JobStatus
from app.services.reeltruth.video_processor import VideoProcessor
from app.services.reeltruth.frame_extractor import FrameExtractor
from app.services.reeltruth.visual_forensics import VisualForensics
from app.services.reeltruth.temporal_analyzer import TemporalAnalyzer
from app.services.reeltruth.deepfake_detector import DeepfakeDetector
from app.services.reeltruth.claim_extractor import ClaimExtractor
from app.services.reeltruth.news_verifier import NewsVerifier
from app.services.reeltruth.report_generator import ReportGenerator


def create_tiny_test_video(path: str):
    """Creates a tiny 160x120 15-frame MP4 video for testing."""
    import cv2
    import numpy as np

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(path, fourcc, 5.0, (160, 120))
    for i in range(15):
        frame = np.zeros((120, 160, 3), dtype=np.uint8)
        # Draw shifting rectangle to trigger scene/motion change
        x = (i * 10) % 100
        color = (0, 255, 0) if i < 8 else (0, 0, 255)
        cv2.rectangle(frame, (x, 20), (x + 40, 80), color, -1)
        out.write(frame)
    out.release()


class TestReelTruth(unittest.TestCase):

    def test_1_platform_detection(self):
        ph = PlatformHandler()
        self.assertEqual(ph.detect_platform("https://www.instagram.com/reel/DgKSFywo4Ki/"), ("instagram", "DgKSFywo4Ki"))
        self.assertEqual(ph.detect_platform("https://www.youtube.com/shorts/abc123XYZ_-"), ("youtube", "abc123XYZ_-"))
        self.assertEqual(ph.detect_platform("https://youtu.be/dQw4w9WgXcQ"), ("youtube", "dQw4w9WgXcQ"))
        self.assertEqual(ph.detect_platform("https://fb.watch/xyz123/"), ("facebook", "xyz123"))
        self.assertEqual(ph.detect_platform("https://x.com/user/status/1234567890"), ("twitter", "1234567890"))
        self.assertEqual(ph.detect_platform("https://example.com/random"), ("unknown", ""))
        print("[PASS] Test 1: Platform detection")

    def test_2_job_manager(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test_jobs.db")
            jm = JobManager(db_path=db_path)
            job_id = jm.create_job(platform="instagram", input_url="https://instagram.com/reel/abc/")
            self.assertTrue(len(job_id) > 10)

            jm.update_status(job_id, JobStatus.PROCESSING, "Extracting frames", 40)
            job = jm.get_job(job_id)
            self.assertEqual(job["status"], JobStatus.PROCESSING)
            self.assertEqual(job["progress"], 40)

            jm.update_status(job_id, JobStatus.COMPLETE, "Done", 100, result={"ok": True})
            job = jm.get_job(job_id)
            self.assertEqual(job["status"], JobStatus.COMPLETE)
            self.assertEqual(job["result"], {"ok": True})

            jobs = jm.list_jobs()
            self.assertEqual(len(jobs), 1)
        print("[PASS] Test 2: JobManager SQLite lifecycle")

    def test_3_video_forensics_pipeline(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            vid_path = os.path.join(tmpdir, "test.mp4")
            create_tiny_test_video(vid_path)
            self.assertTrue(os.path.exists(vid_path))

            vp = VideoProcessor()
            meta = vp.get_metadata(vid_path)
            self.assertEqual(meta["width"], 160)
            self.assertEqual(meta["height"], 120)
            self.assertGreater(meta["frame_count"], 0)

            fe = FrameExtractor(max_frames=8)
            kfs = fe.extract_keyframes(vid_path)
            self.assertGreater(len(kfs), 0)

            vf = VisualForensics()
            forensics = vf.analyze_frames(kfs)
            self.assertGreater(forensics["frames_analyzed"], 0)
            self.assertIn("disclaimer", forensics)

            ta = TemporalAnalyzer()
            temporal = ta.analyze(kfs, forensics["per_frame"])
            self.assertEqual(len(temporal["timeline"]), len(kfs))

            dd = DeepfakeDetector()
            assessment = dd.assess(forensics, temporal, audio_result=None, keyframe_count=len(kfs))
            self.assertIn("result", assessment)
            self.assertGreater(len(assessment["limitations"]), 0)
        print("[PASS] Test 3: Video Forensics Pipeline (Processor, Frames, Visual, Temporal, Deepfake)")

    def test_4_claims_and_report_generation(self):
        ce = ClaimExtractor(api_key="")  # Test deterministic fallback
        claims = ce.extract(
            transcript="The government announced a new solar subsidy today.",
            caption="New solar subsidy 2026"
        )
        self.assertIn("primary_claim", claims)
        self.assertTrue(claims["is_news_claim"])

        nv = NewsVerifier(api_key="")
        no_claim_res = nv.verify("No specific factual claim identified.", {}, [], is_news_claim=False)
        self.assertEqual(no_claim_res["verdict"], "Not Applicable")

        investigation = {
            "platform": "instagram",
            "original_url": "https://www.instagram.com/reel/test/",
            "author": "@tester",
            "title": "Test Reel",
            "description": "Test description",
            "requires_upload": True,
            "download_status": "failed",
            "download_note": "Test note",
            "claims_data": claims,
            "verification": no_claim_res,
            "deepfake_assessment": {"result": "Inconclusive", "result_badge": "slate", "summary": "No frames", "frames_analyzed": 0, "limitations": ["Test limit"]},
            "visual_forensics": {"suspicion_points": 0, "signals": [], "disclaimer": "Heuristic"},
            "temporal_analysis": {"timeline": []},
            "keyframes": [],
            "keyframes_count": 0,
            "analysis_duration_seconds": 0.5,
        }
        report = ReportGenerator.build_report(investigation)
        self.assertEqual(report["version"], "3.0")
        md = ReportGenerator.to_markdown(report)
        self.assertIn("ReelTruth Investigation Report", md)

        with tempfile.TemporaryDirectory() as tmpdir:
            pdf_path = os.path.join(tmpdir, "report.pdf")
            out = ReportGenerator.generate_pdf(report, pdf_path)
            self.assertIsNotNone(out)
            self.assertTrue(os.path.exists(pdf_path))
        print("[PASS] Test 4: Claims, ReportGenerator (JSON, Markdown, PDF)")

    def test_5_api_router_endpoints(self):
        from fastapi import FastAPI
        from fastapi.testclient import TestClient
        from app.api.reeltruth import router as reeltruth_router

        app = FastAPI()
        app.include_router(reeltruth_router)
        client = TestClient(app)

        res = client.get("/api/reeltruth/status")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["version"], "3.0")

        bad = client.post("/api/reeltruth/analyze-url", json={"url": "not-a-url"})
        self.assertEqual(bad.status_code, 400)

        hist = client.get("/api/reeltruth/history")
        self.assertEqual(hist.status_code, 200)
        self.assertIn("jobs", hist.json())
        print("[PASS] Test 5: FastAPI /api/reeltruth/* endpoints")


if __name__ == "__main__":
    unittest.main(verbosity=1)
