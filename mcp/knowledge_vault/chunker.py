"""
Simple text chunking utilities with token-aware splitting.
"""
from __future__ import annotations

from typing import List

try:
    import tiktoken
except ImportError:  # pragma: no cover - handled in tests via fallback
    tiktoken = None


def _encode(text: str) -> List[int]:
    if tiktoken is None:
        # Naive byte-based tokenization fallback for offline mode
        return list(text.encode("utf-8"))
    encoding = tiktoken.get_encoding("cl100k_base")
    return encoding.encode(text)


def chunk_text(text: str, max_tokens: int = 400, overlap: int = 40) -> List[str]:
    """
    Splits text into overlapping chunks based on approximate token counts.
    """
    tokens = _encode(text)
    if not tokens:
        return []

    chunks = []
    start = 0
    while start < len(tokens):
        end = min(start + max_tokens, len(tokens))
        token_slice = tokens[start:end]
        if tiktoken:
            encoding = tiktoken.get_encoding("cl100k_base")
            chunk_text = encoding.decode(token_slice)
        else:
            chunk_text = bytes(token_slice).decode("utf-8", errors="ignore")
        chunks.append(chunk_text)
        if end == len(tokens):
            break
        start = end - overlap
    return chunks

