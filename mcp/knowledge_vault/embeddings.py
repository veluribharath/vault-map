from __future__ import annotations

import hashlib
from typing import List

from openai import OpenAI

from .config import Settings


class EmbeddingProvider:
    """
    Wrapper that uses OpenAI embeddings when available and a deterministic hash
    fallback when no API key is set (useful for tests/offline use).
    """

    def __init__(self, settings: Settings):
        self.settings = settings
        self._client = OpenAI(api_key=settings.openai_api_key) if settings.openai_api_key else None

    def embed(self, texts: List[str]) -> List[List[float]]:
        if not texts:
            return []

        if self._client:
            resp = self._client.embeddings.create(model=self.settings.embedding_model, input=texts)
            return [item.embedding for item in resp.data]

        return [self._hash_embed(text) for text in texts]

    @staticmethod
    def _hash_embed(text: str, dim: int = 256) -> List[float]:
        digest = hashlib.sha256(text.encode("utf-8")).digest()
        # Repeat digest to fill desired dim
        raw = (digest * ((dim // len(digest)) + 1))[:dim]
        return [b / 255.0 for b in raw]

