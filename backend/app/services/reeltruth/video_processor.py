"""
Video Processor — Read uploaded video files using OpenCV.
Extracts metadata, duration, FPS, resolution.
"""

import os
from typing import Dict, Any, Optional


class VideoProcessor:
    """Reads video metadata using OpenCV."""

    def get_metadata(self, video_path: str) -> Dict[str, Any]:
        """Returns basic video metadata without loading frames."""
        if not os.path.exists(video_path):
            return {"error": f"File not found: {video_path}"}

        try:
            import cv2
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                return {"error": "Could not open video file. File may be corrupted or unsupported format."}

            fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
            duration = frame_count / fps if fps > 0 else 0

            cap.release()

            aspect = "16:9"
            if height > 0 and width > 0:
                ratio = width / height
                if ratio < 0.75:
                    aspect = "9:16 (Vertical/Reel)"
                elif ratio < 1.1:
                    aspect = "1:1 (Square)"
                else:
                    aspect = "16:9 (Landscape)"

            return {
                "fps": round(fps, 2),
                "frame_count": frame_count,
                "duration_seconds": round(duration, 2),
                "width": width,
                "height": height,
                "resolution": f"{width}x{height}",
                "aspect_ratio": aspect,
                "file_size_bytes": os.path.getsize(video_path),
            }
        except Exception as e:
            return {"error": f"Video metadata error: {str(e)}"}
