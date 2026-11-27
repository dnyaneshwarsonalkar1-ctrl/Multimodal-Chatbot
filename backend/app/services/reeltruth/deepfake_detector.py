"""
Deepfake Detector — Multi-signal heuristic combiner.
Explicitly documents that NO trained deepfake neural network is used.
Only heuristic visual and temporal signals are reported.
Never automatically labels content as fake.
"""

from typing import Dict, Any, List, Optional


# Thresholds for heuristic classification
# These are conservative thresholds to minimize false positives
SUSPICION_HIGH_THRESHOLD = 4   # 4+ suspicion points → "Suspicious Signals"
SUSPICION_MED_THRESHOLD = 2    # 2-3 → "Some Anomalies"


class DeepfakeDetector:
    """
    Multi-signal heuristic deepfake assessment.
    Combines visual forensics + temporal consistency + audio signals.
    Explicitly reports all limitations; never fabricates confidence percentages.
    """

    def assess(
        self,
        visual_forensics: Dict[str, Any],
        temporal_analysis: Dict[str, Any],
        audio_result: Optional[Dict[str, Any]] = None,
        keyframe_count: int = 0,
    ) -> Dict[str, Any]:
        """
        Combines all signals into a final media authenticity assessment.
        Returns {result, result_badge, signals, limitations, evidence_summary}.
        """
        suspicion_points = visual_forensics.get("suspicion_points", 0)
        visual_signals = visual_forensics.get("signals", [])
        cuts = temporal_analysis.get("cuts", [])
        consistency_score = temporal_analysis.get("consistency_score")
        edits_detected = temporal_analysis.get("edits_detected", 0)

        all_signals = list(visual_signals)
        limitations = []

        # Temporal signals
        if edits_detected > 2:
            all_signals.append(f"{edits_detected} potential edit points detected in temporal frame sequence.")
            suspicion_points += 1

        if consistency_score is not None and consistency_score < 40:
            all_signals.append(f"Low temporal consistency score ({consistency_score}/100) — large frame-to-frame variation.")
            suspicion_points += 1

        # Audio signals
        if audio_result:
            if audio_result.get("error"):
                limitations.append(f"Audio analysis: {audio_result['error']}")
            elif not audio_result.get("detected_speech"):
                all_signals.append("No speech detected in audio track (or audio absent).")
        else:
            limitations.append("Audio track not available for analysis (upload video for audio forensics).")

        # Always add model limitations
        limitations.append(
            "No trained deep learning deepfake detection model was applied. "
            "These are heuristic signals from frame sharpness, noise, face detection, and temporal consistency."
        )
        limitations.append(
            "Heuristic signals indicate areas for further investigation, not definitive proof of manipulation."
        )
        limitations.append(visual_forensics.get("disclaimer", ""))

        if keyframe_count < 3:
            limitations.append(
                f"Only {keyframe_count} keyframe(s) were available. "
                "More frames would improve analysis reliability."
            )

        # Determine result
        if keyframe_count == 0:
            result = "Inconclusive"
            result_badge = "slate"
            summary = "No video frames were available for visual analysis. Upload the video file for multi-frame forensics."
        elif suspicion_points >= SUSPICION_HIGH_THRESHOLD:
            result = "Suspicious Signals Detected"
            result_badge = "yellow"
            summary = (
                f"{suspicion_points} heuristic anomaly signals detected across {keyframe_count} frames. "
                "This warrants further investigation but does NOT confirm manipulation."
            )
        elif suspicion_points >= SUSPICION_MED_THRESHOLD:
            result = "Some Anomalies Present"
            result_badge = "orange"
            summary = (
                f"{suspicion_points} minor heuristic signals noted. "
                "Could reflect compression, screen-recording, or re-encoding — not necessarily manipulation."
            )
        elif suspicion_points == 1:
            result = "Minor Signal (Likely Benign)"
            result_badge = "blue"
            summary = (
                "One minor heuristic anomaly noted. "
                "Likely explained by video compression or recording conditions."
            )
        else:
            result = "No Anomalies Detected"
            result_badge = "green"
            summary = (
                f"No significant heuristic anomaly signals detected across {keyframe_count} analyzed frames."
            )

        return {
            "result": result,
            "result_badge": result_badge,
            "summary": summary,
            "suspicion_points": suspicion_points,
            "signals_detected": all_signals,
            "limitations": limitations,
            "frames_analyzed": keyframe_count,
            "consistency_score": consistency_score,
            "edits_detected": edits_detected,
            "method": "Heuristic multi-signal analysis (OpenCV Laplacian, face detection, temporal consistency)",
        }
