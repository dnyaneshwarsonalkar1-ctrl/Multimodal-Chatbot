"""
Job Manager — SQLite-backed background job tracking for ReelTruth investigations.
"""

import os
import json
import sqlite3
import uuid
import time
from enum import Enum
from typing import Optional, Dict, Any, List


DB_PATH = os.path.join(
    os.path.dirname(__file__), "..", "..", "..", "..", "reeltruth_jobs.db"
)


class JobStatus(str, Enum):
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETE = "complete"
    FAILED = "failed"


class JobManager:
    """Thread-safe SQLite-backed job store for ReelTruth analysis jobs."""

    def __init__(self, db_path: Optional[str] = None):
        self.db_path = db_path or DB_PATH
        self._init_db()

    def _connect(self):
        conn = sqlite3.connect(self.db_path, check_same_thread=False, timeout=10)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS reeltruth_jobs (
                    id TEXT PRIMARY KEY,
                    status TEXT NOT NULL DEFAULT 'queued',
                    platform TEXT,
                    input_url TEXT,
                    input_filename TEXT,
                    created_at REAL,
                    updated_at REAL,
                    stage TEXT DEFAULT '',
                    progress INTEGER DEFAULT 0,
                    result_json TEXT,
                    error_message TEXT
                )
            """)
            conn.commit()

    def create_job(
        self,
        platform: str = "",
        input_url: str = "",
        input_filename: str = ""
    ) -> str:
        job_id = str(uuid.uuid4())
        now = time.time()
        with self._connect() as conn:
            conn.execute(
                """INSERT INTO reeltruth_jobs
                   (id, status, platform, input_url, input_filename, created_at, updated_at, stage, progress)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (job_id, JobStatus.QUEUED, platform, input_url, input_filename, now, now, "Queued", 0)
            )
            conn.commit()
        return job_id

    def update_status(
        self,
        job_id: str,
        status: JobStatus,
        stage: str = "",
        progress: int = 0,
        result: Optional[Dict] = None,
        error: Optional[str] = None
    ):
        now = time.time()
        result_json = json.dumps(result) if result else None
        with self._connect() as conn:
            conn.execute(
                """UPDATE reeltruth_jobs
                   SET status=?, stage=?, progress=?, result_json=?, error_message=?, updated_at=?
                   WHERE id=?""",
                (status, stage, progress, result_json, error, now, job_id)
            )
            conn.commit()

    def get_job(self, job_id: str) -> Optional[Dict[str, Any]]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM reeltruth_jobs WHERE id=?", (job_id,)
            ).fetchone()
        if not row:
            return None
        d = dict(row)
        if d.get("result_json"):
            try:
                d["result"] = json.loads(d["result_json"])
            except Exception:
                d["result"] = None
        else:
            d["result"] = None
        return d

    def list_jobs(self, limit: int = 20) -> List[Dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, status, platform, input_url, input_filename, created_at, updated_at, stage, progress, error_message "
                "FROM reeltruth_jobs ORDER BY created_at DESC LIMIT ?",
                (limit,)
            ).fetchall()
        return [dict(r) for r in rows]
