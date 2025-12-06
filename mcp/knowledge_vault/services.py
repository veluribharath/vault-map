from __future__ import annotations

import asyncio
import re
import uuid
from collections import Counter
from typing import List, Optional

from openai import OpenAI

from .chunker import chunk_text
from .config import Settings
from .embeddings import EmbeddingProvider
from .ingest import (
    load_markdown_text,
    load_pdf_text,
    load_web_page,
    load_youtube_transcript,
)
from .models import (
    AddDocumentRequest,
    AddDocumentResponse,
    Chunk,
    DocumentMetadata,
    SearchRequest,
    SearchResponse,
    SummaryRequest,
    SummaryResponse,
)
from .vector_store import VectorStore


class Summarizer:
    """
    Uses OpenAI for summaries when available; otherwise falls back to a simple extractive heuristic.
    """

    def __init__(self, settings: Settings):
        self.settings = settings
        self._client = OpenAI(api_key=settings.openai_api_key) if settings.openai_api_key else None

    def summarize(self, query: str, texts: List[str], max_tokens: int = 256) -> str:
        if not texts:
            return ""
        combined = "\n\n".join(texts)
        if self._client:
            resp = self._client.chat.completions.create(
                model=self.settings.completion_model,
                messages=[
                    {"role": "system", "content": "You are a concise summarizer. Answer briefly."},
                    {"role": "user", "content": f"Query: {query}\n\nContext:\n{combined}"},
                ],
                max_tokens=max_tokens,
            )
            return resp.choices[0].message.content.strip()

        # Offline fallback: return the first few sentences
        sentences = re.split(r"(?<=[.!?]) +", combined)
        return " ".join(sentences[:3])[: max_tokens * 4]


def derive_topics(texts: List[str], limit: int = 5) -> List[str]:
    tokens = []
    for text in texts:
        tokens.extend(re.findall(r"[A-Za-z]{4,}", text.lower()))
    counts = Counter(tokens)
    return [word for word, _ in counts.most_common(limit)]


class KnowledgeVaultService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.embedder = EmbeddingProvider(settings)
        self.vector_store = VectorStore(settings, self.embedder)
        self.summarizer = Summarizer(settings)

    async def add_document(self, req: AddDocumentRequest) -> AddDocumentResponse:
        text, updated_meta = await self._ingest(req)
        chunks = []
        for idx, chunk_text_value in enumerate(chunk_text(text)):
            chunk_meta = updated_meta.copy()
            extra = chunk_meta.extra or {}
            extra.update({"chunk_index": idx})
            chunk_meta.extra = extra
            chunks.append(
                Chunk(
                    id=str(uuid.uuid4()),
                    text=chunk_text_value,
                    metadata=chunk_meta,
                    chunk_index=idx,
                )
            )
        count = self.vector_store.upsert(chunks)
        return AddDocumentResponse(chunks_indexed=count, document_uri=updated_meta.uri, type=req.type)

    async def _ingest(self, req: AddDocumentRequest) -> tuple[str, DocumentMetadata]:
        base_meta = req.metadata.model_dump(exclude_none=True)
        extra = base_meta.pop("extra", {}) or {}
        base_meta["extra"] = extra

        if req.type == "pdf":
            if not req.path:
                raise ValueError("path required for pdf ingestion")
            text = load_pdf_text(req.path)
            base_meta["uri"] = req.path
        elif req.type == "markdown":
            if not req.path:
                raise ValueError("path required for markdown ingestion")
            text, fm = load_markdown_text(req.path)
            base_meta["uri"] = req.path
            base_meta["extra"].update({"frontmatter": fm})
        elif req.type == "web":
            if not req.uri:
                raise ValueError("uri required for web ingestion")
            text, title = await load_web_page(req.uri)
            base_meta["uri"] = req.uri
            if title:
                base_meta["title"] = title
        elif req.type == "youtube":
            if not req.uri:
                raise ValueError("uri required for youtube ingestion")
            text, canonical = load_youtube_transcript(req.uri)
            base_meta["uri"] = canonical
        elif req.type == "text":
            if not req.content:
                raise ValueError("content required for text ingestion")
            text = req.content
        else:
            raise ValueError(f"unsupported type: {req.type}")

        metadata = DocumentMetadata(**base_meta)
        return text, metadata

    async def search(self, req: SearchRequest) -> SearchResponse:
        hits = self.vector_store.search(req.query, top_k=req.top_k, where=req.filter)
        topics = derive_topics([hit.text for hit in hits]) if hits else []
        return SearchResponse(hits=hits, topics=topics)

    async def summarize(self, req: SummaryRequest) -> SummaryResponse:
        hits = self.vector_store.search(req.query, top_k=req.top_k)
        summary = self.summarizer.summarize(req.query, [hit.text for hit in hits], max_tokens=req.max_tokens)
        topics = derive_topics([hit.text for hit in hits]) if hits else []
        return SummaryResponse(summary=summary, sources=hits, topics=topics)

