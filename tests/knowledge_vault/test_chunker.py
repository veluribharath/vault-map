from mcp.knowledge_vault.chunker import chunk_text


def test_chunking_overlap():
    text = " ".join(["token"] * 200)
    chunks = chunk_text(text, max_tokens=50, overlap=10)
    assert chunks
    assert len(chunks) > 1

