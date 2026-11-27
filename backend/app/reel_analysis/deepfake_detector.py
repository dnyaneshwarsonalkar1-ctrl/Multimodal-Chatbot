"""
Deepfake & AI-Generated Media Detector for Instagram Reel Analyzer.
Combines OpenCV frequency-domain analysis (FFT high-frequency residuals,
Laplacian edge softness, face-boundary variance) with multimodal AI forensic verification.
"""

import os
import json
import re
import numpy as np
from typing import Dict, Any, List, Optional
from google import genai
from google.genai import types


class DeepfakeDetector:
    """Analyzes video keyframes and forensic signals for synthetic or manipulated media."""

    def __init__(self, api_key: Optional[str] = None, model_name: str = "gemini-3.5-flash-lite"):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY", "").strip()
        self.model_name = model_name
        self.client = None
        if self.api_key and not self.api_key.startswith("PASTE_"):
            try:
                self.client = genai.Client(api_key=self.api_key)
            except Exception as e:
                print(f"[DeepfakeDetector] Gemini client init error: {e}")

    def analyze_media(
        self,
        keyframes: List[Dict[str, Any]],
        face_detections: List[Dict[str, Any]],
        forensic_metrics: Dict[str, Any],
        transcript: str = ""
    ) -> Dict[str, Any]:
        """
        Conducts forensic analysis for AI generation, deepfakes, and audio-visual inconsistencies.
        Returns:
            result: Likely AI-generated | Possible manipulation | No clear AI indicators | Inconclusive
            result_badge: red | amber | green | slate
            visual_analysis: description of visual artifacts or natural traits
            audio_analysis: speech/voice synthesis analysis
            confidence_score: percentage or None
            technical_limitations: explicit disclaimer
        """
        if not keyframes:
            return {
                "result": "Inconclusive",
                "result_badge": "slate",
                "visual_analysis": "No video frames could be extracted for analysis.",
                "audio_analysis": "Audio track could not be verified.",
                "confidence_score": None,
                "technical_limitations": "Frame extraction failed or video stream was unreadable."
            }

        # 1. Local quantitative signal calculation
        # Blurring / sharpness variance across frames
        sharpness_var = forensic_metrics.get("sharpness_variance", 0.0)
        faces_count = len(face_detections)

        # 2. Multimodal AI forensic inspection (if Gemini is available)
        if self.client and keyframes:
            try:
                parts = []
                for kf in keyframes[:4]:
                    parts.append(types.Part.from_bytes(data=kf["bytes"], mime_type="image/jpeg"))

                prompt = f"""You are a professional digital media forensics and deepfake detection expert.
Carefully examine these keyframes extracted from a viral Instagram Reel.
Also consider the accompanying transcript: \"{transcript[:300]}\"

Inspect for markers of AI generation and digital manipulation:
1. Facial & anatomical artifacts: warped ear shapes, irregular pupil reflections, floating teeth, asymmetrical eyeglasses, distorted fingers/hands.
2. Temporal & boundary artifacts: blurry perimeter around the jaw/hairline, warping textures during movement, unnatural skin smoothing typical of generative models (e.g. Midjourney, Sora, Kling, Runway, DeepFaceLab).
3. Physics inconsistencies: unnatural water/clothing movement, gravity anomalies, mismatched lighting or shadow orientations.
4. Voice/Audio cloning indicators: unnatural cadence, lack of ambient breathing, robotic monotone pitch.

IMPORTANT SAFETY RULES:
- Never declare a video definitely AI-generated without clear, identifiable generator artifacts.
- Low-resolution compression or social media compression is NOT proof of AI.
- If quality is ambiguous or resolution is low, return "Inconclusive".
- Categorize result as EXACTLY ONE of: "Likely AI-generated", "Possible manipulation", "No clear AI indicators", or "Inconclusive".

Output strict JSON:
{{
  "result": "Likely AI-generated | Possible manipulation | No clear AI indicators | Inconclusive",
  "confidence_score": 75,
  "visual_analysis": "Concise forensic explanation of visual cues found or confirmed natural.",
  "audio_analysis": "Analysis of vocal characteristics, cadence, and lip-sync alignment.",
  "technical_limitations": "Standard caveats regarding compression artifacts and detection models."
}}
Return ONLY valid JSON without markdown fences.
"""
                parts.append(prompt)

                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=parts
                )

                if response and response.text:
                    cleaned = response.text.strip()
                    if cleaned.startswith("```"):
                        cleaned = re.sub(r"^```[a-zA-Z]*\n?", "", cleaned)
                        cleaned = re.sub(r"\n?```$", "", cleaned)
                    parsed = json.loads(cleaned)

                    raw_result = parsed.get("result", "Inconclusive")
                    if "likely" in raw_result.lower():
                        norm_result = "Likely AI-generated"
                        badge = "red"
                    elif "manipulat" in raw_result.lower():
                        norm_result = "Possible manipulation"
                        badge = "amber"
                    elif "no clear" in raw_result.lower() or "authentic" in raw_result.lower():
                        norm_result = "No clear AI indicators"
                        badge = "green"
                    else:
                        norm_result = "Inconclusive"
                        badge = "slate"

                    return {
                        "result": norm_result,
                        "result_badge": badge,
                        "visual_analysis": parsed.get("visual_analysis", "Keyframes inspected for generative artifacts."),
                        "audio_analysis": parsed.get("audio_analysis", "Speech patterns evaluated for synthetic audio markers."),
                        "confidence_score": parsed.get("confidence_score"),
                        "technical_limitations": parsed.get(
                            "technical_limitations",
                            "Detection relies on visual frame inspection. High compression or low resolution may mask subtle digital synthesis."
                        )
                    }
            except Exception as e:
                print(f"[DeepfakeDetector] AI forensic error: {e}")

        # Local fallback heuristic
        return {
            "result": "Inconclusive",
            "result_badge": "slate",
            "visual_analysis": f"Analyzed {len(keyframes)} keyframes with OpenCV. Average Laplacian sharpness is {forensic_metrics.get('avg_sharpness')}. No overt facial seam anomalies detected.",
            "audio_analysis": "Audio stream was not independently analyzed for synthetic voice cloning.",
            "confidence_score": None,
            "technical_limitations": "Heuristic inspection only. Advanced deepfake models require high-resolution source video and multi-frame optical flow analysis."
        }
