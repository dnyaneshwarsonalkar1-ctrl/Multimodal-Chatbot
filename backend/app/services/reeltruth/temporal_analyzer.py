"""
Temporal Analyzer — Frame-to-frame consistency, cut/edit detection,
and evidence timeline construction.
"""

from typing import List, Dict, Any


class TemporalAnalyzer:
    """Analyzes temporal consistency of extracted keyframes."""

    def analyze(self, keyframes: List[Dict], forensic_per_frame: List[Dict]) -> Dict[str, Any]:
        """
        Builds an evidence timeline and detects temporal inconsistencies.
        Returns {timeline, edits_detected, consistency_score, cuts}.
        """
        if not keyframes:
            return {"timeline": [], "edits_detected": 0, "consistency_score": None, "cuts": []}

        # Map forensic data by frame_index
        forensic_map = {f["frame_index"]: f for f in forensic_per_frame}

        timeline = []
        cuts = []
        sharpness_diffs = []

        prev_sharpness = None
        for kf in keyframes:
            fi = kf.get("frame_index", 0)
            ts = kf.get("timestamp", 0.0)
            sharpness = kf.get("sharpness", 0.0)
            is_scene_change = kf.get("is_scene_change", False)
            forensic = forensic_map.get(fi, {})

            event = {
                "frame_index": fi,
                "timestamp": ts,
                "timestamp_display": self._format_time(ts),
                "sharpness": sharpness,
                "faces": forensic.get("faces_detected", 0),
                "noise": forensic.get("noise_level", 0),
                "is_scene_change": is_scene_change,
                "ocr_text": kf.get("ocr_text", ""),
                "frame_b64": kf.get("base64", ""),
            }
            timeline.append(event)

            if prev_sharpness is not None:
                diff = abs(sharpness - prev_sharpness)
                sharpness_diffs.append(diff)
                if diff > 300 or is_scene_change:
                    cuts.append({
                        "at_timestamp": ts,
                        "at_display": self._format_time(ts),
                        "sharpness_jump": round(diff, 2),
                        "type": "scene_change" if is_scene_change else "sharpness_jump",
                    })
            prev_sharpness = sharpness

        # Consistency score (0-100, higher = more consistent)
        if sharpness_diffs:
            avg_diff = sum(sharpness_diffs) / len(sharpness_diffs)
            # Normalize: 0 diff → 100 score, 1000+ diff → 0 score
            consistency_score = max(0, min(100, int(100 - avg_diff / 10)))
        else:
            consistency_score = None

        return {
            "timeline": timeline,
            "edits_detected": len(cuts),
            "consistency_score": consistency_score,
            "cuts": cuts,
        }

    @staticmethod
    def _format_time(seconds: float) -> str:
        s = int(seconds)
        m, sec = divmod(s, 60)
        return f"{m:02d}:{sec:02d}"
