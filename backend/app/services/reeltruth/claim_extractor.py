"""
Claim Extractor — Identify factual claims, entities, and main topics
from video transcript and OCR text using Gemini AI.
"""

import os
import json
import re
from typing import Dict, Any, List, Optional


class ClaimExtractor:
    """Uses Gemini to extract structured claims and entities from video content."""

    def __init__(self, api_key: Optional[str] = None, model_name: str = "gemini-3.5-flash-lite"):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY", "").strip()
        self.model_name = model_name

    def extract(
        self,
        transcript: str,
        ocr_text: str = "",
        platform: str = "",
        url: str = "",
        caption: str = "",
    ) -> Dict[str, Any]:
        """
        Extracts main claims, entities, and topic from combined video content.
        Returns {primary_claim, claims, entities, main_topic, extraction_method}.
        """
        combined_text = self._build_combined_text(transcript, ocr_text, caption)

        if not combined_text.strip() or len(combined_text.strip()) < 10:
            return self._empty_result("Insufficient text content to extract claims.")

        # Try Gemini extraction
        if self.api_key:
            result = self._extract_with_gemini(combined_text, platform, url)
            if result and result.get("primary_claim"):
                return result

        # Fallback: heuristic extraction
        return self._heuristic_extract(combined_text, caption)

    def _build_combined_text(self, transcript: str, ocr_text: str, caption: str) -> str:
        parts = []
        if caption and len(caption) > 5:
            parts.append(f"Caption: {caption}")
        if transcript and len(transcript) > 5:
            parts.append(f"Spoken words: {transcript}")
        if ocr_text and len(ocr_text) > 5:
            parts.append(f"On-screen text: {ocr_text}")
        return "\n".join(parts)

    def _extract_with_gemini(self, text: str, platform: str, url: str) -> Optional[Dict]:
        try:
            from google import genai
            client = genai.Client(api_key=self.api_key)

            prompt = f"""You are a media fact-checking analyst. Analyze this content from a {platform or 'social media'} video and extract structured information.

CONTENT:
{text[:2000]}

Respond ONLY with valid JSON in this exact structure:
{{
  "primary_claim": "The single most important factual claim being made (1-2 sentences)",
  "main_topic": "Brief topic label (3-7 words)",
  "claims": ["claim 1", "claim 2"],
  "entities": {{
    "people": ["name1"],
    "organizations": ["org1"],
    "locations": ["place1"],
    "dates": ["date1"],
    "events": ["event1"]
  }},
  "is_news_claim": true
}}

Rules:
- If the content makes no factual claim (e.g., entertainment/dance), set primary_claim to "No specific factual claim identified."
- Do not invent claims not present in the content.
- Keep primary_claim under 150 characters."""

            response = client.models.generate_content(
                model=self.model_name,
                contents=prompt
            )
            raw = response.text.strip()

            # Parse JSON from response
            json_match = re.search(r'\{[\s\S]*\}', raw)
            if json_match:
                data = json.loads(json_match.group(0))
                data["extraction_method"] = "Gemini AI"
                return data
        except Exception as e:
            print(f"[ClaimExtractor] Gemini error: {e}")
        return None

    def _heuristic_extract(self, text: str, caption: str) -> Dict:
        """Simple heuristic fallback."""
        # Use caption as primary claim if it's informative
        primary_claim = ""
        if caption and not any(skip in caption.lower() for skip in [
            "instagram reel", "reel by @", "shared a video", "added a video"
        ]):
            primary_claim = caption[:200]

        if not primary_claim:
            # Take first meaningful sentence from text
            for line in text.split("\n"):
                line = line.strip()
                if len(line) > 20 and not line.startswith("Caption:") and not line.startswith("On-screen"):
                    primary_claim = line[:200]
                    break

        if not primary_claim:
            primary_claim = text[:150].strip() or "No specific factual claim identified."

        return {
            "primary_claim": primary_claim,
            "main_topic": self._guess_topic(text),
            "claims": [primary_claim] if primary_claim != "No specific factual claim identified." else [],
            "entities": {"people": [], "organizations": [], "locations": [], "dates": [], "events": []},
            "is_news_claim": any(kw in text.lower() for kw in [
                "government", "police", "president", "minister", "election",
                "attack", "flood", "fire", "killed", "arrested", "announced"
            ]),
            "extraction_method": "Heuristic",
        }

    def _empty_result(self, reason: str) -> Dict:
        return {
            "primary_claim": "No specific factual claim identified.",
            "main_topic": "Unknown",
            "claims": [],
            "entities": {"people": [], "organizations": [], "locations": [], "dates": [], "events": []},
            "is_news_claim": False,
            "extraction_method": "none",
            "note": reason,
        }

    def _guess_topic(self, text: str) -> str:
        text_lower = text.lower()
        if any(w in text_lower for w in ["election", "vote", "poll", "ballot"]):
            return "Elections / Politics"
        if any(w in text_lower for w in ["flood", "earthquake", "fire", "storm", "disaster"]):
            return "Natural Disaster / Emergency"
        if any(w in text_lower for w in ["police", "arrest", "crime", "attack", "terror"]):
            return "Law & Order / Security"
        if any(w in text_lower for w in ["health", "vaccine", "disease", "virus", "covid"]):
            return "Health / Medicine"
        if any(w in text_lower for w in ["government", "minister", "president", "parliament"]):
            return "Politics / Government"
        if any(w in text_lower for w in ["economy", "price", "inflation", "market", "rupee"]):
            return "Economy / Finance"
        return "General Social Media Content"
