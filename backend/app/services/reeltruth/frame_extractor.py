"""
Frame Extractor — Adaptive keyframe extraction using scene-change detection
(histogram difference) and uniform sampling.
"""

import os
import base64
from typing import List, Dict, Any, Optional


class FrameExtractor:
    """
    Extracts representative keyframes from a video file using OpenCV.
    Uses histogram difference to detect scene changes.
    """

    def __init__(self, max_frames: int = 12, scene_threshold: float = 0.35):
        self.max_frames = max_frames
        self.scene_threshold = scene_threshold

    def extract_keyframes(self, video_path: str) -> List[Dict[str, Any]]:
        """
        Returns a list of keyframe dicts:
        {frame_index, timestamp, base64, width, height, sharpness, is_scene_change}
        """
        if not os.path.exists(video_path):
            return []

        try:
            import cv2
            import numpy as np

            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                return []

            fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)

            keyframes = []
            prev_hist = None

            # Fast direct-seek sampling: sample up to max_frames evenly across the video
            if total_frames > 0:
                n_samples = min(self.max_frames, total_frames)
                sample_indices = sorted(set(int(i * (total_frames - 1) / max(1, n_samples - 1)) for i in range(n_samples)))
            else:
                sample_indices = list(range(0, self.max_frames * 30, 30))

            for frame_idx in sample_indices:
                if total_frames > 0:
                    cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
                ret, frame = cap.read()
                if not ret:
                    break

                timestamp = frame_idx / fps if fps > 0 else 0
                is_scene_change = False

                # Resize first for fast histogram + sharpness computation
                h, w = frame.shape[:2]
                max_w = 480
                if w > max_w:
                    scale = max_w / w
                    frame_small = cv2.resize(frame, (int(w * scale), int(h * scale)))
                else:
                    frame_small = frame

                gray_small = cv2.cvtColor(frame_small, cv2.COLOR_BGR2GRAY)
                hist = cv2.calcHist([gray_small], [0], None, [64], [0, 256])
                cv2.normalize(hist, hist)

                if prev_hist is not None:
                    diff = cv2.compareHist(prev_hist, hist, cv2.HISTCMP_BHATTACHARYYA)
                    if diff > self.scene_threshold:
                        is_scene_change = True

                sharpness = float(cv2.Laplacian(gray_small, cv2.CV_64F).var())
                _, buf = cv2.imencode(".jpg", frame_small, [cv2.IMWRITE_JPEG_QUALITY, 70])
                b64 = base64.b64encode(buf.tobytes()).decode("utf-8")

                keyframes.append({
                    "frame_index": frame_idx,
                    "timestamp": round(timestamp, 2),
                    "base64": b64,
                    "bytes": buf.tobytes(),
                    "width": frame_small.shape[1],
                    "height": frame_small.shape[0],
                    "sharpness": round(sharpness, 2),
                    "is_scene_change": is_scene_change,
                })

                prev_hist = hist

            cap.release()
            return keyframes[:self.max_frames]

        except Exception as e:
            print(f"[FrameExtractor] Error: {e}")
            return []
