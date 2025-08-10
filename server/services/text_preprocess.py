# server/services/text_preprocess.py
from __future__ import annotations
import re
import unicodedata

def _normalize_unicode(text: str) -> str:
    return unicodedata.normalize("NFKC", text.replace("\x00", " "))

def _dehyphenate_linebreaks(text: str) -> str:
    # join hyphenated words split across line breaks: e.g., "real-\nworld" -> "realworld"
    return re.sub(r"(?<=\\w)-\\n(?=\\w)", "", text)

def _collapse_whitespace(text: str) -> str:
    # standardize newlines
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    # multiple spaces → single
    text = re.sub(r"[ \\t]+", " ", text)
    # 3+ newlines → 2
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()

def _unwrap_soft_breaks(text: str) -> str:
    """
    Heuristic: convert single newlines that look like line wraps into spaces,
    but keep paragraph breaks (double newlines).
    """
    # Protect double newlines
    placeholder = "\uFFFF"  # unlikely char
    text = text.replace("\n\n", placeholder)
    # Single newlines → spaces (avoid messing up bullets that start with "- " or "• ")
    text = re.sub(r"(?<!^)(?<!- )(?<!• )\n(?!\n)", " ", text)
    # Restore paragraph breaks
    return text.replace(placeholder, "\n\n")

def clean_text(text: str, unwrap_soft=True) -> str:
    if not text:
        return ""
    text = _normalize_unicode(text)
    text = _dehyphenate_linebreaks(text)
    text = _collapse_whitespace(text)
    if unwrap_soft:
        text = _unwrap_soft_breaks(text)
        text = _collapse_whitespace(text)
    return text

def preview(text: str, n: int = 500) -> str:
    if not text:
        return ""
    t = text.strip().replace("\n", " ")
    return (t[:n] + ("…" if len(t) > n else ""))
