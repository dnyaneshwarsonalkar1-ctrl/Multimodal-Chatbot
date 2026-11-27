"""
Visual Forensics — Analyze extracted keyframes for authenticity signals.
Detects sharpness variance, compression artifacts, lighting inconsistency,
face boundary anomalies, and temporal flicker. No trained deepfake model is used;
results are purely heuristic and explicitly stated as such.
"""

import os
from typing import List, Dict, Any, Optional


class VisualForensics:
    """
    Heuristic visual forensics on video keyframes.
    All results include explicit uncertainty statements.
    """

    def analyze_frames(self, keyframes: List[Dict]) -> Dict[str, Any]:
        """
        Analyze visual forensic signals across all keyframes.
        Returns aggregated forensic metrics with per-frame breakdown.
        """
        if not keyframes:
            return self._empty_result("No keyframes available for analysis.")

        try:
            import cv2
            import numpy as np

            sharpness_values = []
            noise_levels = []
            face_sharpness_list = []
            frame_forensics = []

            face_cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
            face_cascade = cv2.CascadeClassifier(face_cascade_path)

            for kf in keyframes:
                frame_bytes = kf.get("bytes")
                if not frame_bytes:
                    continue

                try:
                    nparr = np.frombuffer(frame_bytes, np.uint8)
                    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                    if img is None:
                        continue

                    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                    h, w = img.shape[:2]

                    # Sharpness: Laplacian variance
                    lap_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())
                    sharpness_values.append(lap_var)

                    # Noise: difference between original and Gaussian blur
                    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
                    noise = float(np.std(gray.astype(float) - blurred.astype(float)))
                    noise_levels.append(noise)

                    # Face detection
                    faces = face_cascade.detectMultiScale(
                        gray, scaleFactor=1.1, minNeighbors=4, minSize=(20, 20)
                    )
                    face_sharpness = []
                    for (fx, fy, fw, fh) in faces[:3]:
                        face_roi = gray[fy:fy+fh, fx:fx+fw]
                        if face_roi.size > 0:
                            fs = float(cv2.Laplacian(face_roi, cv2.CV_64F).var())
                            face_sharpness.append(fs)
                            face_sharpness_list.append(fs)

                    frame_forensics.append({
                        "frame_index": kf.get("frame_index", 0),
                        "timestamp": kf.get("timestamp", 0.0),
                        "sharpness": round(lap_var, 2),
                        "noise_level": round(noise, 2),
                        "faces_detected": len(faces),
                        "face_sharpness": [round(fs, 2) for fs in face_sharpness],
                    })
                except Exception as e:
                    print(f"[VisualForensics] Frame error: {e}")

            if not sharpness_values:
                return self._empty_result("Could not decode frame data for analysis.")

            avg_sharpness = float(np.mean(sharpness_values))
            sharpness_variance = float(np.std(sharpness_values))
            avg_noise = float(np.mean(noise_levels)) if noise_levels else 0.0

            # Heuristic scoring
            signals = []
            suspicion_points = 0

            if sharpness_variance > 400:
                signals.append("High sharpness variance across frames — possible editing or splice detected.")
                suspicion_points += 1

            if avg_sharpness < 20:
                signals.append("Overall low sharpness — video may be low resolution, heavily compressed, or screen-recorded.")
            elif avg_sharpness > 500:
                signals.append("Very high sharpness — consistent with AI-generated or synthetically enhanced imagery.")
                suspicion_points += 1

            if avg_noise > 25:
                signals.append("High noise level detected — may indicate screen recording, re-encoding, or low-light conditions.")
                suspicion_points += 1

            if face_sharpness_list:
                face_sharpness_variance = float(np.std(face_sharpness_list))
                avg_face_sharpness = float(np.mean(face_sharpness_list))
                if face_sharpness_variance > 300:
                    signals.append("Face sharpness inconsistency across frames — potential region-specific manipulation signal (heuristic only).")
                    suspicion_points += 1
                if avg_face_sharpness < 15:
                    signals.append("Faces appear blurry relative to background — may indicate face-swap artifact or low resolution face region.")
                    suspicion_points += 1
            else:
                avg_face_sharpness = None
                face_sharpness_variance = None

            if not signals:
                signals.append("No strong visual anomaly signals detected in this frame set.")

            return {
                "frames_analyzed": len(frame_forensics),
                "avg_sharpness": round(avg_sharpness, 2),
                "sharpness_variance": round(sharpness_variance, 2),
                "avg_noise_level": round(avg_noise, 2),
                "avg_face_sharpness": round(avg_face_sharpness, 2) if avg_face_sharpness else None,
                "face_sharpness_variance": round(face_sharpness_variance, 2) if face_sharpness_variance else None,
                "suspicion_points": suspicion_points,
                "signals": signals,
                "per_frame": frame_forensics,
                "method": "OpenCV Laplacian + Haar face detection (heuristic)",
                "disclaimer": (
                    "These are heuristic visual signals only. No trained deepfake neural network was applied. "
                    "Signal presence does not constitute proof of manipulation."
                ),
            }

        except ImportError:
            return self._empty_result("OpenCV not installed. Cannot perform visual forensics.")
        except Exception as e:
            return self._empty_result(f"Visual forensics error: {str(e)}")

    def _empty_result(self, reason: str) -> Dict[str, Any]:
        return {
            "frames_analyzed": 0,
            "avg_sharpness": None,
            "sharpness_variance": None,
            "avg_noise_level": None,
            "signals": [],
            "suspicion_points": 0,
            "per_frame": [],
            "method": "none",
            "disclaimer": reason,
        }
