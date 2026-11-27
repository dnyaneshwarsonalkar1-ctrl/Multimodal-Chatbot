"""
Instagram Reel Analyzer API Router for NOVA AI.
Provides REST endpoints for Instagram Reel URL verification,
video upload analysis, and deepfake forensic reporting.
"""

import os
import shutil
from typing import Optional
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from pydantic import BaseModel

from ..reel_analysis.reel_analyzer import ReelAnalyzer
from ..utils.file_utils import UPLOAD_DIR, sanitize_filename

router = APIRouter(prefix="/api/reel", tags=["Instagram Reel Analyzer"])

REEL_UPLOAD_DIR = os.path.join(UPLOAD_DIR, "reels")
os.makedirs(REEL_UPLOAD_DIR, exist_ok=True)

# Allowed video extensions
ALLOWED_VIDEO_EXTS = {".mp4", ".mov", ".webm", ".avi", ".m4v"}
MAX_REEL_SIZE = 60 * 1024 * 1024  # 60MB


class ReelUrlRequest(BaseModel):
    url: str
    model: Optional[str] = "gemini-3.5-flash-lite"


@router.get("/status")
def get_reel_analyzer_status():
    """Returns the operational status of the Reel Analyzer engine."""
    try:
        import cv2
        cv_ver = cv2.__version__
        cv_avail = True
    except Exception:
        cv_ver = "unavailable"
        cv_avail = False

    analyzer = ReelAnalyzer()
    return {
        "status": "online",
        "engine": "NOVA AI Reel Analyzer & Deepfake Detector",
        "opencv_available": cv_avail,
        "opencv_version": cv_ver,
        "gemini_connected": bool(analyzer.api_key),
        "active_model": analyzer.model_name
    }


@router.post("/analyze-url")
def analyze_reel_url_endpoint(req: ReelUrlRequest):
    """
    Analyzes an Instagram Reel URL for fake news claims and verification evidence.
    """
    if not req.url or not req.url.strip():
        raise HTTPException(status_code=400, detail="Instagram Reel URL is required.")

    analyzer = ReelAnalyzer(model_name=req.model or "gemini-3.5-flash-lite")
    result = analyzer.analyze_reel_url(req.url.strip())
    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("error", "Failed to analyze URL."))
    return result


@router.post("/analyze-video")
async def analyze_reel_video_endpoint(
    file: UploadFile = File(...),
    model: Optional[str] = Form("gemini-3.5-flash-lite")
):
    """
    Uploads a Reel video or screen recording and performs complete multimodal
    forensic verification (keyframes, speech transcript, claim fact-check, deepfake detection).
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file uploaded.")

    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_VIDEO_EXTS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported video format '{ext}'. Supported formats: {', '.join(sorted(ALLOWED_VIDEO_EXTS))}"
        )

    safe_name = sanitize_filename(file.filename)
    dest_path = os.path.join(REEL_UPLOAD_DIR, safe_name)

    try:
        # Save uploaded file in chunks
        size = 0
        with open(dest_path, "wb") as buffer:
            while chunk := await file.read(1024 * 1024):
                size += len(chunk)
                if size > MAX_REEL_SIZE:
                    raise HTTPException(status_code=400, detail=f"File exceeds maximum Reel limit of {MAX_REEL_SIZE // (1024*1024)}MB.")
                buffer.write(chunk)

        analyzer = ReelAnalyzer(model_name=model or "gemini-3.5-flash-lite")
        result = analyzer.analyze_video_file(dest_path, source_name=file.filename)

        if not result.get("success"):
            raise HTTPException(status_code=500, detail=result.get("error", "Video processing failed."))

        return result

    finally:
        # Clean up temporary uploaded video if needed, or keep for review
        if os.path.exists(dest_path):
            try:
                os.remove(dest_path)
            except Exception:
                pass
