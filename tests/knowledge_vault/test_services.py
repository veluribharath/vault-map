import pytest

from mcp.knowledge_vault.config import Settings
from mcp.knowledge_vault.models import (
    AddDocumentRequest,
    DocumentMetadata,
    SearchRequest,
    SummaryRequest,
)
from mcp.knowledge_vault.services import KnowledgeVaultService


@pytest.mark.asyncio
async def test_add_search_summary(tmp_path):
    settings = Settings(chroma_path=str(tmp_path / "chroma"), openai_api_key=None)
    service = KnowledgeVaultService(settings)

    add_req = AddDocumentRequest(
        type="text",
        content="Knowledge graphs connect entities with relationships.",
        metadata=DocumentMetadata(source="text", uri=None, title="Test Doc"),
    )
    add_resp = await service.add_document(add_req)
    assert add_resp.chunks_indexed >= 1

    search_resp = await service.search(SearchRequest(query="relationships", top_k=3))
    assert search_resp.hits
    assert search_resp.topics is not None

    summary_resp = await service.summarize(SummaryRequest(query="relationships", top_k=3, max_tokens=64))
    assert summary_resp.summary
    assert summary_resp.sources
    assert summary_resp.topics is not None

