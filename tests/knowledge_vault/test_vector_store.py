from pathlib import Path

from mcp.knowledge_vault.config import Settings
from mcp.knowledge_vault.embeddings import EmbeddingProvider
from mcp.knowledge_vault.models import Chunk, DocumentMetadata
from mcp.knowledge_vault.vector_store import VectorStore


def test_upsert_and_search(tmp_path: Path):
    settings = Settings(chroma_path=str(tmp_path / "chroma"), openai_api_key=None)
    embedder = EmbeddingProvider(settings)
    store = VectorStore(settings, embedder)

    chunk = Chunk(id="1", text="hello world", metadata=DocumentMetadata(source="text", uri=""), chunk_index=0)
    stored = store.upsert([chunk])
    assert stored == 1

    hits = store.search("hello", top_k=1)
    assert hits
    assert hits[0].text == "hello world"

