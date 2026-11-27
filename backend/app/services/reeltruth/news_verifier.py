"""
News Verifier — Evidence-based fact checking using real web search.
Never invents verdicts, source links, or publication dates.
Only reports what real web search results actually contain.
"""

import os
import re
from typing import Dict, Any, List, Optional


VERDICT_SUPPORTED = "Supported"
VERDICT_CONTRADICTED = "Contradicted"
VERDICT_UNVERIFIED = "Unverified"
VERDICT_NO_CLAIM = "Not Applicable"


class NewsVerifier:
    """
    Fact-checks claims by searching the web and analyzing results with Gemini.
    Uses the existing web_search module.
    """

    def __init__(self, api_key: Optional[str] = None, model_name: str = "gemini-3.5-flash-lite"):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY", "").strip()
        self.model_name = model_name

    def verify(
        self,
        primary_claim: str,
        entities: Dict[str, List[str]],
        claims_list: List[str],
        is_news_claim: bool = True,
    ) -> Dict[str, Any]:
        """
        Verifies the primary claim against web search results.
        Returns {verdict, verdict_badge, explanation, supporting_evidence,
                 contradicting_evidence, source_links, search_queries_used}.
        """
        if not primary_claim or primary_claim == "No specific factual claim identified.":
            return {
                "verdict": VERDICT_NO_CLAIM,
                "verdict_badge": "slate",
                "explanation": "No specific factual claim was identified in this video content. The video may be entertainment, commentary, or personal content without verifiable news claims.",
                "supporting_evidence": [],
                "contradicting_evidence": [],
                "source_links": [],
                "search_queries_used": [],
            }

        if not is_news_claim:
            return {
                "verdict": VERDICT_NO_CLAIM,
                "verdict_badge": "slate",
                "explanation": "This content does not appear to contain a verifiable factual news claim.",
                "supporting_evidence": [],
                "contradicting_evidence": [],
                "source_links": [],
                "search_queries_used": [],
            }

        # Build search queries
        queries = self._build_queries(primary_claim, entities)

        # Execute web searches in parallel for speed
        all_results = []
        from concurrent.futures import ThreadPoolExecutor
        from ...services.web_search import search_web

        def _run_query(q):
            try:
                res = search_web(q, max_results=4)
                for r in res:
                    r["query_used"] = q
                return res
            except Exception as e:
                print(f"[NewsVerifier] Search error for '{q}': {e}")
                return []

        with ThreadPoolExecutor(max_workers=3) as pool:
            for batch in pool.map(_run_query, queries[:3]):
                all_results.extend(batch)

        # Deduplicate by URL
        seen_urls = set()
        unique_results = []
        for r in all_results:
            url = r.get("url", "")
            if url and url not in seen_urls:
                seen_urls.add(url)
                unique_results.append(r)

        if not unique_results:
            return {
                "verdict": VERDICT_UNVERIFIED,
                "verdict_badge": "slate",
                "explanation": (
                    "Web search returned no results for this claim. "
                    "This may be due to network limitations, a very recent event, or a very obscure claim. "
                    "Always verify via official government portals or reputable news organizations."
                ),
                "supporting_evidence": [],
                "contradicting_evidence": [],
                "source_links": [],
                "search_queries_used": queries,
            }

        # Analyze with Gemini
        if self.api_key:
            analysis = self._analyze_with_gemini(primary_claim, unique_results)
            analysis["search_queries_used"] = queries
            return analysis

        # Fallback: keyword-based analysis
        return self._heuristic_analysis(primary_claim, unique_results, queries)

    def _build_queries(self, claim: str, entities: Dict) -> List[str]:
        """Build targeted search queries from claim and entities."""
        queries = []

        # Main claim query (first 100 chars)
        queries.append(claim[:100])

        # Entity-enriched queries
        people = entities.get("people", [])
        orgs = entities.get("organizations", [])
        events = entities.get("events", [])
        dates = entities.get("dates", [])

        if people and events:
            queries.append(f"{people[0]} {events[0]}")
        elif people and orgs:
            queries.append(f"{people[0]} {orgs[0]}")
        elif events:
            queries.append(events[0])
        elif orgs:
            queries.append(f"{orgs[0]} news")

        # Fact-check specific query
        queries.append(f"fact check {claim[:60]}")

        return [q for q in queries if q.strip()][:4]

    def _analyze_with_gemini(self, claim: str, search_results: List[Dict]) -> Dict:
        """Uses Gemini to analyze search results against the claim."""
        try:
            from google import genai
            import json

            client = genai.Client(api_key=self.api_key)

            search_context = "\n".join([
                f"[{i+1}] Title: {r.get('title','')}\n    Snippet: {r.get('snippet','')}\n    URL: {r.get('url','')}"
                for i, r in enumerate(search_results[:8])
            ])

            prompt = f"""You are a professional fact-checker. Analyze whether the following CLAIM is supported, contradicted, or unverified based ONLY on the provided web search results.

CLAIM TO VERIFY:
"{claim}"

WEB SEARCH RESULTS:
{search_context}

Respond ONLY with valid JSON:
{{
  "verdict": "Supported|Contradicted|Unverified",
  "explanation": "2-3 sentence factual explanation based on the search results",
  "supporting_evidence": ["evidence point 1", "evidence point 2"],
  "contradicting_evidence": ["contradicting point 1"],
  "reliable_source_indices": [1, 3]
}}

Rules:
- verdict MUST be "Supported", "Contradicted", or "Unverified"
- Use ONLY information from the search results — do not add external knowledge
- If results are ambiguous or insufficient, use "Unverified"
- Do NOT invent source URLs or publication dates
- Keep explanation under 300 characters"""

            response = client.models.generate_content(
                model=self.model_name,
                contents=prompt
            )
            raw = response.text.strip()

            json_match = re.search(r'\{[\s\S]*\}', raw)
            if json_match:
                data = json.loads(json_match.group(0))
                verdict = data.get("verdict", VERDICT_UNVERIFIED)
                if verdict not in [VERDICT_SUPPORTED, VERDICT_CONTRADICTED, VERDICT_UNVERIFIED]:
                    verdict = VERDICT_UNVERIFIED

                badge_map = {
                    VERDICT_SUPPORTED: "green",
                    VERDICT_CONTRADICTED: "red",
                    VERDICT_UNVERIFIED: "slate",
                }

                # Build real source links from reliable indices
                reliable_indices = data.get("reliable_source_indices", [])
                source_links = []
                for idx in reliable_indices:
                    if 1 <= idx <= len(search_results):
                        r = search_results[idx - 1]
                        if r.get("url") and r.get("url").startswith("http"):
                            source_links.append({
                                "title": r.get("title", "Source"),
                                "url": r.get("url"),
                                "snippet": r.get("snippet", "")[:200],
                            })

                # Fallback: use first 2 results as sources
                if not source_links and search_results:
                    for r in search_results[:2]:
                        if r.get("url", "").startswith("http"):
                            source_links.append({
                                "title": r.get("title", "Source"),
                                "url": r.get("url"),
                                "snippet": r.get("snippet", "")[:200],
                            })

                return {
                    "verdict": verdict,
                    "verdict_badge": badge_map[verdict],
                    "explanation": data.get("explanation", "")[:500],
                    "supporting_evidence": data.get("supporting_evidence", [])[:4],
                    "contradicting_evidence": data.get("contradicting_evidence", [])[:4],
                    "source_links": source_links[:5],
                    "analysis_method": "Gemini AI + Live Web Search",
                }
        except Exception as e:
            print(f"[NewsVerifier] Gemini analysis error: {e}")

        return self._heuristic_analysis(claim, search_results, [])

    def _heuristic_analysis(
        self, claim: str, results: List[Dict], queries: List[str]
    ) -> Dict:
        """Keyword heuristic fallback."""
        claim_lower = claim.lower()

        # Check for fact-check indicators
        for r in results:
            combined = (r.get("title", "") + " " + r.get("snippet", "")).lower()
            if "false" in combined and ("fact" in combined or "mislead" in combined):
                return {
                    "verdict": VERDICT_CONTRADICTED,
                    "verdict_badge": "red",
                    "explanation": "Web search found potential fact-check results indicating the claim may be false or misleading. Review the sources directly for full context.",
                    "supporting_evidence": [],
                    "contradicting_evidence": [r.get("snippet", "")[:200] for r in results[:2]],
                    "source_links": [{"title": r.get("title"), "url": r.get("url"), "snippet": r.get("snippet", "")[:150]} for r in results[:2] if r.get("url", "").startswith("http")],
                    "analysis_method": "Heuristic keyword analysis",
                }

        source_links = [
            {"title": r.get("title"), "url": r.get("url"), "snippet": r.get("snippet", "")[:150]}
            for r in results[:3]
            if r.get("url", "").startswith("http")
        ]

        return {
            "verdict": VERDICT_UNVERIFIED,
            "verdict_badge": "slate",
            "explanation": f"Found {len(results)} web results for this claim but could not conclusively verify or contradict it. Review the linked sources directly.",
            "supporting_evidence": [r.get("snippet", "")[:150] for r in results[:2] if r.get("snippet")],
            "contradicting_evidence": [],
            "source_links": source_links,
            "analysis_method": "Heuristic keyword analysis",
        }
