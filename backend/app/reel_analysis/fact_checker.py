"""
Fact Checker Engine for Instagram Reel Analyzer.
Queries reliable web sources, news portals, and fact-checking bodies
to verify claims and assign honest, evidence-grounded verdicts.
"""

import os
import json
import re
from typing import Dict, Any, List, Optional
from google import genai
from ..services.web_search import search_web


class FactChecker:
    """Verifies factual claims against authoritative public sources."""

    def __init__(self, api_key: Optional[str] = None, model_name: str = "gemini-3.5-flash-lite"):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY", "").strip()
        self.model_name = model_name
        self.client = None
        if self.api_key and not self.api_key.startswith("PASTE_"):
            try:
                self.client = genai.Client(api_key=self.api_key)
            except Exception as e:
                print(f"[FactChecker] Gemini init error: {e}")

    def verify_claim(self, primary_claim: str, entities: Dict[str, Any], all_claims: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Cross-checks claims with live web searches and official fact-checking sources.
        Returns:
            verdict: Supported | Contradicted | Misleading | Unverified
            explanation: detailed reasoning
            supporting_evidence: list of confirmed evidence with sources
            contradicting_evidence: list of refuting evidence with sources
            source_links: list of clickable URLs
        """
        if not primary_claim or len(primary_claim.strip()) < 5:
            return {
                "verdict": "Unverified",
                "verdict_badge": "slate",
                "explanation": "No distinct or verifiable factual claim could be identified in the media.",
                "supporting_evidence": [],
                "contradicting_evidence": [],
                "source_links": [],
                "search_queries_used": []
            }

        # 1. Build targeted search queries
        search_queries = []
        clean_claim = re.sub(r'[^\w\s]', '', primary_claim)[:80].strip()
        search_queries.append(f"{clean_claim} fact check")

        # Entity-based queries
        people = entities.get("people", [])
        orgs = entities.get("organizations", [])
        if people or orgs:
            subj = (people[0] if people else "") + " " + (orgs[0] if orgs else "")
            search_queries.append(f"{subj} announcement news")

        # 2. Perform live web searches
        raw_web_results = []
        seen_urls = set()
        for q in search_queries[:2]:
            try:
                hits = search_web(q, max_results=3)
                for h in hits:
                    u = h.get("url", "")
                    if u and u not in seen_urls:
                        seen_urls.add(u)
                        raw_web_results.append(h)
            except Exception as e:
                print(f"[FactChecker] Search error for '{q}': {e}")

        # 3. Analyze evidence using Gemini (if available) or evidence heuristic
        if self.client and raw_web_results:
            try:
                evidence_text = "\n".join([
                    f"- Source [{r.get('title')}]: {r.get('snippet')} (URL: {r.get('url')})"
                    for r in raw_web_results[:6]
                ])

                prompt = f"""You are an expert impartial fact-checking organization (like PIB Fact Check, Snopes, Reuters Fact Check).
Evaluate this claim made in a viral Instagram Reel against the web search evidence below.

Claim:
\"{primary_claim}\"

Evidence gathered from reliable web sources:
{evidence_text}

Instructions:
1. Verdict must be EXACTLY ONE of: "Supported", "Contradicted", "Misleading", or "Unverified".
   - "Supported": Independent reliable sources or official announcements explicitly confirm the claim.
   - "Contradicted": Fact-checkers or primary records show the claim is false, debunked, or a hoax.
   - "Misleading": Real footage/event used with false context, exaggerated headline, or selective omission.
   - "Unverified": Available search evidence is inconclusive, contradictory, or no definitive report exists. NEVER classify a claim as fake merely because no matching result was found!
2. Provide a clear, objective explanation.
3. Separate supporting evidence vs contradicting evidence.
4. Include source links.

Output strict JSON:
{{
  "verdict": "Supported | Contradicted | Misleading | Unverified",
  "explanation": "2-3 sentences explaining the verdict objectively.",
  "supporting_evidence": ["Bullet point of confirming evidence with source reference"],
  "contradicting_evidence": ["Bullet point of refuting evidence with source reference"],
  "sources": [
    {{
      "title": "Source organization or headline",
      "url": "Full url"
    }}
  ]
}}
Return ONLY valid JSON without markdown fences.
"""
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=prompt
                )

                if response and response.text:
                    cleaned = response.text.strip()
                    if cleaned.startswith("```"):
                        cleaned = re.sub(r"^```[a-zA-Z]*\n?", "", cleaned)
                        cleaned = re.sub(r"\n?```$", "", cleaned)
                    parsed = json.loads(cleaned)

                    verdict = parsed.get("verdict", "Unverified")
                    # Normalize verdict
                    if "contradict" in verdict.lower() or "false" in verdict.lower():
                        norm_verdict = "Contradicted"
                        badge_color = "red"
                    elif "support" in verdict.lower() or "true" in verdict.lower():
                        norm_verdict = "Supported"
                        badge_color = "green"
                    elif "mislead" in verdict.lower():
                        norm_verdict = "Misleading"
                        badge_color = "amber"
                    else:
                        norm_verdict = "Unverified"
                        badge_color = "slate"

                    return {
                        "verdict": norm_verdict,
                        "verdict_badge": badge_color,
                        "explanation": parsed.get("explanation", "Evidence gathered from search queries."),
                        "supporting_evidence": parsed.get("supporting_evidence", []),
                        "contradicting_evidence": parsed.get("contradicting_evidence", []),
                        "source_links": parsed.get("sources", [
                            {"title": r.get("title"), "url": r.get("url")} for r in raw_web_results[:4]
                        ]),
                        "search_queries_used": search_queries
                    }
            except Exception as e:
                print(f"[FactChecker] AI fact analysis error: {e}")

        # Fallback when search has no hits or AI is unavailable
        if raw_web_results:
            return {
                "verdict": "Unverified",
                "verdict_badge": "slate",
                "explanation": "Search results were retrieved but did not contain a definitive confirmation or official rebuttal. Further verification is recommended.",
                "supporting_evidence": [],
                "contradicting_evidence": [],
                "source_links": [{"title": r.get("title"), "url": r.get("url")} for r in raw_web_results[:4]],
                "search_queries_used": search_queries
            }

        return {
            "verdict": "Unverified",
            "verdict_badge": "slate",
            "explanation": "The available public evidence is insufficient to verify or contradict the claim at this time. Always check official government notifications or reputable press bureaus before circulating.",
            "supporting_evidence": [],
            "contradicting_evidence": [],
            "source_links": [],
            "search_queries_used": search_queries
        }
