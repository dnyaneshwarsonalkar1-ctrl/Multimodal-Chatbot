"""
ReelTruth API Router — NOVA AI 3.0
Endpoints for video investigation, job management, and report retrieval.
"""

import os
import asyncio
import tempfile
from typing import Optional

from fastapi import APIRouter, BackgroundTasks, UploadFile, File, Form, HTTPException
from pydantic import BaseModel

from ..services.reeltruth.job_manager import JobManager, JobStatus
from ..services.reeltruth.evidence_engine import EvidenceEngine
from ..services.reeltruth.report_generator import ReportGenerator
from ..utils.file_utils import UPLOAD_DIR, sanitize_filename

router = APIRouter(prefix="/api/reeltruth", tags=["ReelTruth Intelligence Engine"])

# Singleton instances
_job_manager = None
_engine = None


def get_job_manager() -> JobManager:
    global _job_manager
    if _job_manager is None:
        _job_manager = JobManager()
    return _job_manager


def get_engine() -> EvidenceEngine:
    global _engine
    if _engine is None:
        api_key = os.getenv("GEMINI_API_KEY", "").strip()
        model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
        _engine = EvidenceEngine(api_key=api_key, model_name=model)
    return _engine


# ============================================================
# Request / Response Models
# ============================================================

class AnalyzeURLRequest(BaseModel):
    url: str
    model: Optional[str] = None


# ============================================================
# Background Worker
# ============================================================

def _run_url_investigation(job_id: str, url: str):
    """Runs URL investigation in background thread."""
    jm = get_job_manager()
    engine = get_engine()

    try:
        jm.update_status(job_id, JobStatus.PROCESSING, "Detecting platform", 5)

        def progress(stage: str, pct: int):
            jm.update_status(job_id, JobStatus.PROCESSING, stage, pct)

        investigation = engine.investigate_url(url, progress_callback=progress)
        report = ReportGenerator.build_report(investigation)
        report["markdown"] = ReportGenerator.to_markdown(report)

        jm.update_status(job_id, JobStatus.COMPLETE, "Complete", 100, result=report)

    except Exception as e:
        print(f"[ReelTruth] Job {job_id} failed: {e}")
        jm.update_status(job_id, JobStatus.FAILED, "Failed", 0, error=str(e)[:500])


def _run_video_investigation(job_id: str, video_path: str, source_name: str, platform: str, url: str):
    """Runs video file investigation in background thread."""
    jm = get_job_manager()
    engine = get_engine()

    try:
        jm.update_status(job_id, JobStatus.PROCESSING, "Reading video file", 10)

        def progress(stage: str, pct: int):
            jm.update_status(job_id, JobStatus.PROCESSING, stage, pct)

        investigation = engine.investigate_video(
            video_path=video_path,
            source_name=source_name,
            platform=platform,
            url=url,
            progress_callback=progress,
        )
        report = ReportGenerator.build_report(investigation)
        report["markdown"] = ReportGenerator.to_markdown(report)

        jm.update_status(job_id, JobStatus.COMPLETE, "Complete", 100, result=report)

    except Exception as e:
        print(f"[ReelTruth] Job {job_id} failed: {e}")
        jm.update_status(job_id, JobStatus.FAILED, "Failed", 0, error=str(e)[:500])
    finally:
        # Cleanup uploaded video after analysis
        try:
            if os.path.exists(video_path):
                os.remove(video_path)
        except Exception:
            pass


# ============================================================
# Endpoints
# ============================================================

@router.get("/status")
def reeltruth_status():
    """Health check for ReelTruth module."""
    return {
        "status": "online",
        "version": "3.0",
        "module": "ReelTruth Intelligence Engine",
        "features": [
            "Instagram / YouTube / Facebook / X/Twitter URL analysis",
            "Video upload multi-frame forensics",
            "Real web search fact-checking",
            "Heuristic visual authenticity signals",
            "Nova Trust Map",
            "Evidence Timeline",
            "Job-based async processing",
        ]
    }


@router.post("/analyze-url")
def analyze_url(request: AnalyzeURLRequest, background_tasks: BackgroundTasks):
    """
    Start a URL-based investigation.
    Returns job_id immediately; poll /status/{job_id} for progress.
    """
    url = request.url.strip()
    if not url or not url.startswith("http"):
        raise HTTPException(status_code=400, detail="Invalid URL. Must start with http:// or https://")

    jm = get_job_manager()
    job_id = jm.create_job(platform="url", input_url=url)

    background_tasks.add_task(_run_url_investigation, job_id, url)

    return {
        "job_id": job_id,
        "status": "queued",
        "message": "Investigation started. Poll /api/reeltruth/status/{job_id} for progress.",
    }


@router.post("/upload-video")
async def upload_video(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    platform: str = Form(default="uploaded"),
    url: str = Form(default=""),
):
    """
    Upload a video file for investigation.
    Returns job_id immediately.
    """
    allowed_exts = {".mp4", ".mov", ".webm", ".avi", ".mkv"}
    ext = os.path.splitext(file.filename or "video.mp4")[1].lower()
    if ext not in allowed_exts:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file format. Allowed: {', '.join(allowed_exts)}"
        )

    # Save uploaded file
    reel_dir = os.path.join(UPLOAD_DIR, "reeltruth")
    os.makedirs(reel_dir, exist_ok=True)

    safe_name = sanitize_filename(file.filename or "video.mp4")
    import uuid
    video_path = os.path.join(reel_dir, f"rt_{uuid.uuid4().hex[:8]}_{safe_name}")

    content = await file.read()
    with open(video_path, "wb") as f:
        f.write(content)

    jm = get_job_manager()
    job_id = jm.create_job(
        platform=platform or "uploaded",
        input_url=url or "",
        input_filename=file.filename or "video",
    )

    background_tasks.add_task(
        _run_video_investigation,
        job_id,
        video_path,
        file.filename or "Uploaded Video",
        platform or "uploaded",
        url or "",
    )

    return {
        "job_id": job_id,
        "status": "queued",
        "filename": file.filename,
        "message": "Video uploaded. Investigation started. Poll /api/reeltruth/status/{job_id}.",
    }


@router.get("/status/{job_id}")
def get_job_status(job_id: str):
    """Get current status and progress of an investigation job."""
    jm = get_job_manager()
    job = jm.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"Job not found: {job_id}")

    response = {
        "job_id": job_id,
        "status": job["status"],
        "stage": job.get("stage", ""),
        "progress": job.get("progress", 0),
        "platform": job.get("platform", ""),
        "created_at": job.get("created_at"),
        "updated_at": job.get("updated_at"),
        "error": job.get("error_message"),
    }

    if job["status"] == JobStatus.COMPLETE and job.get("result"):
        response["report"] = job["result"]

    return response


@router.get("/report/{job_id}")
def get_report(job_id: str):
    """Get the full investigation report for a completed job."""
    jm = get_job_manager()
    job = jm.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"Job not found: {job_id}")
    if job["status"] != JobStatus.COMPLETE:
        raise HTTPException(status_code=202, detail=f"Job not yet complete. Status: {job['status']}")
    if not job.get("result"):
        raise HTTPException(status_code=500, detail="Job completed but no report generated.")
    return job["result"]


@router.get("/history")
def get_history(limit: int = 20):
    """Get list of past investigations (without full report data)."""
    jm = get_job_manager()
    jobs = jm.list_jobs(limit=limit)
    return {"jobs": jobs, "total": len(jobs)}


@router.post("/verify-claim")
def verify_claim_endpoint(claim: str, entities: Optional[dict] = None):
    """
    Verify a standalone factual claim via web search.
    """
    from ..services.reeltruth.news_verifier import NewsVerifier
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    verifier = NewsVerifier(api_key=api_key, model_name=model)
    result = verifier.verify(
        primary_claim=claim,
        entities=entities or {},
        claims_list=[claim],
        is_news_claim=True,
    )
    return result
