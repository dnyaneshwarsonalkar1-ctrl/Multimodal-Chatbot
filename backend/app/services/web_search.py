import urllib.request
import urllib.parse
import json
import re
from typing import List, Dict, Any, Optional

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

def search_web(query: str, max_results: int = 4) -> List[Dict[str, str]]:
    """
    Performs live web search for current information, breaking news, latest software, and facts.
    Returns structured results: [{"title": ..., "snippet": ..., "url": ...}]
    """
    clean_query = query.strip()
    if not clean_query:
        return []

    results = []

    # Method 1: DuckDuckGo Instant Answer / HTML Search
    try:
        encoded_query = urllib.parse.quote_plus(clean_query)
        # Query DuckDuckGo Lite / HTML endpoint
        url = f"https://html.duckduckgo.com/html/?q={encoded_query}"
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": USER_AGENT,
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.5"
            }
        )

        with urllib.request.urlopen(req, timeout=4.5) as response:
            html = response.read().decode("utf-8", errors="ignore")

            # Extract result blocks using robust regex
            # DuckDuckGo HTML format: <a class="result__url" href="..."> or <a class="result__snippet" ...>
            result_blocks = re.findall(r'<div class="result__body">([\s\S]*?)</div>\s*</div>', html)
            if not result_blocks:
                result_blocks = re.findall(r'<div[^>]*class="[^"]*result[^"]*"[^>]*>([\s\S]*?)</div>', html)

            for block in result_blocks[:max_results]:
                # Extract URL
                url_match = re.search(r'href="([^"]+)"', block)
                raw_url = url_match.group(1) if url_match else ""
                
                # Unwrap DuckDuckGo redirect if present: //duckduckgo.com/l/?uddg=...
                actual_url = raw_url
                if "uddg=" in raw_url:
                    parsed_uddg = re.search(r'uddg=([^&]+)', raw_url)
                    if parsed_uddg:
                        actual_url = urllib.parse.unquote(parsed_uddg.group(1))

                # Extract Title
                title_match = re.search(r'<a[^>]*class="[^"]*result__snippet[^"]*"[^>]*>([\s\S]*?)</a>', block)
                if not title_match:
                    title_match = re.search(r'<h2[^>]*>[\s\S]*?<a[^>]*>([\s\S]*?)</a>[\s\S]*?</h2>', block)
                title = re.sub(r'<[^>]+>', '', title_match.group(1)).strip() if title_match else "Web Result"

                # Extract Snippet
                snippet_match = re.search(r'<a[^>]*class="result__snippet"[^>]*>([\s\S]*?)</a>', block)
                if not snippet_match:
                    snippet_match = re.search(r'<div[^>]*class="[^"]*snippet[^"]*"[^>]*>([\s\S]*?)</div>', block)
                snippet = re.sub(r'<[^>]+>', '', snippet_match.group(1)).strip() if snippet_match else ""

                if actual_url.startswith("http") and (title or snippet):
                    results.append({
                        "title": title or "Source Information",
                        "snippet": snippet or "Relevant information extracted from web search.",
                        "url": actual_url
                    })

                if len(results) >= max_results:
                    break

    except Exception as e:
        # Fallback to general informational summary or query expansion
        pass

    # Method 2: If HTML parser found fewer than 2 results, try DuckDuckGo Instant Answer API
    if len(results) < 2:
        try:
            api_url = f"https://api.duckduckgo.com/?q={encoded_query}&format=json&no_html=1&skip_disambig=1"
            req = urllib.request.Request(api_url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=3.5) as response:
                data = json.loads(response.read().decode("utf-8"))
                
                # Check Abstract
                if data.get("AbstractText"):
                    results.insert(0, {
                        "title": data.get("Heading") or clean_query.title(),
                        "snippet": data.get("AbstractText"),
                        "url": data.get("AbstractURL") or "https://en.wikipedia.org"
                    })

                # Check RelatedTopics
                for topic in data.get("RelatedTopics", [])[:2]:
                    if isinstance(topic, dict) and topic.get("Text") and topic.get("FirstURL"):
                        results.append({
                            "title": topic.get("Text")[:60] + "...",
                            "snippet": topic.get("Text"),
                            "url": topic.get("FirstURL")
                        })
        except Exception:
            pass

    return results[:max_results]

def format_web_search_context(search_results: List[Dict[str, str]]) -> str:
    """Formats retrieved web results into a clean context section for the LLM."""
    if not search_results:
        return ""

    lines = ["--- REAL-TIME WEB SEARCH FINDINGS ---"]
    for idx, item in enumerate(search_results, 1):
        lines.append(f"[{idx}] {item['title']}")
        lines.append(f"    Snippet: {item['snippet']}")
        lines.append(f"    Source URL: {item['url']}")
    lines.append("--------------------------------------")
    lines.append("Directive: When using web search results, provide accurate factual information and cite sources where relevant [1], [2] with markdown links.")
    return "\n".join(lines)
