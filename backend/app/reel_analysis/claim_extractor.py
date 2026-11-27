"""
Claim Extractor Module for Instagram Reel Analyzer.
Parses transcripts and video text to extract core factual claims,
mentioned entities (people, places, dates, orgs), and clickbait indicators.
"""

import os
import json
import re
from typing import Dict, Any, List, Optional
from google import genai


class ClaimExtractor:
    """Extracts verifiable factual claims and named entities from Reel transcripts."""

    def __init__(self, api_key: Optional[str] = None, model_name: str = "gemini-3.5-flash-lite"):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY", "").strip()
        self.model_name = model_name
        self.client = None
        if self.api_key and not self.api_key.startswith("PASTE_"):
            try:
                self.client = genai.Client(api_key=self.api_key)
            except Exception as e:
                print(f"[ClaimExtractor] Gemini init error: {e}")

    def extract_claims(self, transcript: str, context_notes: str = "") -> Dict[str, Any]:
        """
        Extracts structured factual claims, key entities, and main topic.
        """
        if self.client and transcript and len(transcript.strip()) > 10:
            try:
                prompt = f"""You are a professional fact-checking analyst.
Analyze the following transcript and context extracted from an Instagram Reel:

Transcript:
\"\"\"{transcript}\"\"\"

Context/Metadata:
{context_notes}

Extract the following information in strict JSON format:
{{
  "main_topic": "Concise 1-sentence topic of the Reel",
  "primary_claim": "The single most critical factual assertion made in the video",
  "claims": [
    {{
      "claim_text": "Detailed statement of claim",
      "category": "government_policy | election | health | science | economy | crime | celebrity | other",
      "verifiable": true
    }}
  ],
  "entities": {{
    "people": ["Names of individuals mentioned"],
    "organizations": ["Government bodies, companies, institutions"],
    "locations": ["Cities, states, countries"],
    "dates_or_events": ["Dates, years, specific events"]
  }},
  "sensationalism_level": "Low | Moderate | High",
  "clickbait_phrases": ["Any sensationalist or urgent hooks used"]
}}

Return ONLY valid raw JSON without markdown code fences or backticks.
"""
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=prompt
                )

                if response and response.text:
                    cleaned = response.text.strip()
                    # Remove markdown backticks if returned
                    if cleaned.startswith("```"):
                        cleaned = re.sub(r"^```[a-zA-Z]*\n?", "", cleaned)
                        cleaned = re.sub(r"\n?```$", "", cleaned)
                    parsed = json.loads(cleaned)
                    return parsed
            except Exception as e:
                print(f"[ClaimExtractor] AI extraction error: {e}")

        # Rule-based fallback
        lines = [line.strip() for line in transcript.split("\n") if line.strip()]
        
        # Identify the actual content / caption line if prefixed with headers
        caption_line = ""
        for line in lines:
            if any(k in line.lower() for k in ["caption:", "claim:", "content:"]):
                parts = line.split(":", 1)
                if len(parts) > 1 and len(parts[1].strip()) > 2:
                    caption_line = parts[1].strip()
                    break

        core_claim = caption_line or (lines[1] if len(lines) > 1 and "reel by" in lines[0].lower() else (lines[0] if lines else "Social media video claim"))

        # Regex entity matching
        people_found = re.findall(r"\b[A-Z][a-z]+ [A-Z][a-z]+\b", transcript)
        dates_found = re.findall(r"\b(?:20\d{2}|today|yesterday|tomorrow|Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)\b", transcript, re.I)

        return {
            "main_topic": core_claim[:120],
            "primary_claim": core_claim[:200],
            "claims": [
                {
                    "claim_text": core_claim[:250],
                    "category": "general",
                    "verifiable": True
                }
            ],
            "entities": {
                "people": list(set(people_found))[:5],
                "organizations": [],
                "locations": [],
                "dates_or_events": list(set(dates_found))[:5]
            },
            "sensationalism_level": "Moderate",
            "clickbait_phrases": []
        }
