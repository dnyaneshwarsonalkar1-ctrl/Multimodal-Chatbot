"""
Smart conversation title generator from the first user message.
"""

import re


GENERIC_TITLES = {"new chat", "new conversation", "untitled", ""}


def is_generic_title(title: str) -> bool:
    return (title or "").strip().lower() in GENERIC_TITLES


def generate_smart_title(text: str, fallback: str = "New Conversation") -> str:
    """
    Produces a clean, meaningful conversation title from the user's first prompt.
    Example: 'Explain machine learning.' -> 'Machine Learning Explanation'
    """
    clean = re.sub(r"\s+", " ", (text or "").strip())
    if not clean:
        return fallback

    # Strip trailing punctuation
    clean_no_punct = clean.rstrip("?.!,:; ")

    # Check common question/command prefixes
    m_explain = re.match(r"^(?:please\s+)?explain\s+(?:about\s+|me\s+)?(.+)$", clean_no_punct, re.IGNORECASE)
    if m_explain:
        topic = m_explain.group(1).strip()
        if len(topic.split()) <= 5:
            titled = f"{topic.title()} Explanation"
            return titled[:50] + ("..." if len(titled) > 50 else "")

    m_what = re.match(r"^(?:what\s+is|what\s+are|who\s+is|tell\s+me\s+about|define)\s+(?:the\s+|a\s+|an\s+)?(.+)$", clean_no_punct, re.IGNORECASE)
    if m_what:
        topic = m_what.group(1).strip()
        if len(topic) >= 3:
            titled = topic[0].upper() + topic[1:]
            return titled[:50] + ("..." if len(titled) > 50 else "")

    # Otherwise capitalize first letter and trim cleanly at word boundary
    titled = clean_no_punct[0].upper() + clean_no_punct[1:]
    if len(titled) <= 50:
        return titled
    cut = titled[:47].rsplit(" ", 1)[0] or titled[:47]
    return cut + "..."
