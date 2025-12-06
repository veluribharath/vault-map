from __future__ import annotations

from typing import List, Optional

import chromadb
from chromadb.api.models.Collection import Collection
from chromadb.config import Settings as ChromaSettings

from .config import Settings
from .embeddings import EmbeddingProvider
from .models import Chunk, DocumentMetadata, SearchHit


class VectorStore:
    def __init__(self, settings: Settings, embedder: EmbeddingProvider):
        self.settings = settings
        self.embedder = embedder
        self.client = chromadb.PersistentClient(
            path=settings.chroma_path,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        self.collection: Collection = self.client.get_or_create_collection(
            name="knowledge-vault",
            metadata={"hnsw:space": "cosine"},
        )

    def upsert(self, chunks: List[Chunk]) -> int:
        if not chunks:
            return 0
        documents = [chunk.text for chunk in chunks]
        metadatas = [
            {
                **chunk.metadata.model_dump(exclude_none=True),
                "chunk_index": chunk.chunk_index,
            }
            for chunk in chunks
        ]
        ids = [chunk.id for chunk in chunks]
        embeddings = self.embedder.embed(documents)
        self.collection.upsert(
            ids=ids,
            documents=documents,
            metadatas=metadatas,
            embeddings=embeddings,
        )
        return len(chunks)

    def search(self, query: str, top_k: int = 5, where: Optional[dict] = None) -> List[SearchHit]:
        if top_k <= 0:
            return []
        query_embedding = self.embedder.embed([query])
        if not query_embedding:
            return []
        results = self.collection.query(
            query_embeddings=query_embedding,
            n_results=top_k,
            where=where or {},
            include=["documents", "metadatas", "distances", "ids"],
        )
        hits: List[SearchHit] = []
        for idx, doc in enumerate(results.get("documents", [[]])[0]):
            metadata_raw = results["metadatas"][0][idx]
            metadata = DocumentMetadata(**{k: v for k, v in metadata_raw.items() if k != "chunk_index"})
            distance = results.get("distances", [[0.0]])[0][idx] or 0.0
            score = max(0.0, 1.0 - float(distance))
            hits.append(
                SearchHit(
                    id=results["ids"][0][idx],
                    text=doc,
                    score=score,
                    metadata=metadata,
                )
            )
        return hits

    def reset(self) -> None:
        self.client.delete_collection("knowledge-vault")
        self.collection = self.client.get_or_create_collection(
            name="knowledge-vault",
            metadata={"hnsw:space": "cosine"},
        )

