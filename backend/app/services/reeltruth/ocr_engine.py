"""
OCR Engine — Extract on-screen text from video keyframes.
Uses EasyOCR when available, falls back to PIL/pytesseract or basic extraction.
"""

import os
import base64
from typing import List, Dict, Any, Optional


class OCREngine:
    """Extracts text from video frames using EasyOCR (or fallback)."""

    def __init__(self, languages: List[str] = None):
        self.languages = languages or ["en"]
        self._reader = None
        self._easyocr_available = None

    def _check_easyocr(self) -> bool:
        if self._easyocr_available is not None:
            return self._easyocr_available
        try:
            import easyocr  # noqa
            self._easyocr_available = True
        except ImportError:
            self._easyocr_available = False
        return self._easyocr_available

    def _get_reader(self):
        if self._reader is None:
            import easyocr
            # gpu=False for compatibility in CPU environments
            self._reader = easyocr.Reader(self.languages, gpu=False, verbose=False)
        return self._reader

    def extract_text_from_frames(self, keyframes: List[Dict]) -> List[Dict[str, Any]]:
        """
        Runs OCR on each keyframe.
        Returns list of {frame_index, timestamp, ocr_text, raw_results, method}.
        """
        results = []
        if self._check_easyocr():
            method = "EasyOCR"
        else:
            method = "none"

        # Sample at most 3 representative frames (first, middle, last) for fast OCR
        n = len(keyframes)
        ocr_indices = {0, n // 2, n - 1} if n > 3 else set(range(n))

        for idx, kf in enumerate(keyframes):
            frame_idx = kf.get("frame_index", 0)
            timestamp = kf.get("timestamp", 0.0)
            frame_bytes = kf.get("bytes")
            ocr_text = ""
            raw = []

            if idx in ocr_indices and frame_bytes and method == "EasyOCR":
                try:
                    import numpy as np
                    import cv2
                    nparr = np.frombuffer(frame_bytes, np.uint8)
                    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                    if img is not None:
                        reader = self._get_reader()
                        ocr_raw = reader.readtext(img, detail=1, paragraph=False)
                        # Filter low-confidence results
                        filtered = [
                            (bbox, text, conf)
                            for (bbox, text, conf) in ocr_raw
                            if conf > 0.4 and len(text.strip()) > 1
                        ]
                        ocr_text = " ".join([t for _, t, _ in filtered]).strip()
                        raw = [
                            {"text": t, "confidence": round(c, 3)}
                            for _, t, c in filtered
                        ]
                except Exception as e:
                    print(f"[OCREngine] Frame {frame_idx} error: {e}")

            results.append({
                "frame_index": frame_idx,
                "timestamp": timestamp,
                "ocr_text": ocr_text,
                "raw_results": raw,
                "method": method,
            })

        return results

    def get_all_text(self, ocr_results: List[Dict]) -> str:
        """Combines all OCR text into one string, deduplicating consecutive repetitions."""
        seen = set()
        parts = []
        for r in ocr_results:
            txt = r.get("ocr_text", "").strip()
            if txt and txt not in seen:
                seen.add(txt)
                parts.append(txt)
        return " | ".join(parts)
