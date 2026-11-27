"""
ReelTruth Intelligence Engine — NOVA AI 3.0
Multi-platform video authenticity, deepfake detection, and news verification.
"""

from .platform_handler import PlatformHandler, PlatformMedia
from .job_manager import JobManager, JobStatus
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
from .evidence_engine import EvidenceEngine
from .report_generator import ReportGenerator

__all__ = [
    "PlatformHandler", "PlatformMedia",
    "JobManager", "JobStatus",
    "VideoProcessor", "FrameExtractor", "AudioExtractor",
    "SpeechTranscriber", "OCREngine", "VisualForensics",
    "TemporalAnalyzer", "DeepfakeDetector",
    "ClaimExtractor", "NewsVerifier",
    "EvidenceEngine", "ReportGenerator",
]
