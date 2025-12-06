# Knowledge Vault MCP

Python-based MCP server that indexes PDFs, Markdown, visited web pages, and YouTube transcripts into a local Chroma vector database. Includes a browser extension MVP to auto-index visited pages.

## Setup
1. Create venv and install deps:
   ```bash
   cd /Users/bharathveluri/Documents/Tony/projects/vault-mcp
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. Env vars:
   - `OPENAI_API_KEY` (optional; enables high-quality embeddings/summaries)
   - `CHROMA_PATH` (default `./data/chroma`)
   - `EMBEDDING_MODEL` (default `text-embedding-3-small`)
   - `COMPLETION_MODEL` (default `gpt-4o-mini`)

## Run server
```bash
uvicorn mcp.knowledge_vault.server:app --host 0.0.0.0 --port 8000
```

## HTTP API
- `POST /add_document`: `{type: text|markdown|pdf|web|youtube, content|path|uri, metadata}` ingests and indexes.
- `POST /search`: `{query, top_k?, filter?}` returns semantically similar chunks.
- `POST /summaries`: `{query, top_k?, max_tokens?}` returns short summary of top hits.
- `GET /health`: liveness.

Without `OPENAI_API_KEY`, deterministic lightweight embeddings/summaries are used for testing.

## Browser extension (manifest v3)
Located in `extensions/knowledge-vault/`.
1. Open Chrome/Edge: `chrome://extensions` > Enable Developer Mode.
2. Load unpacked: select `extensions/knowledge-vault`.
3. Set MCP server URL in extension options (defaults to `http://localhost:8000`).
4. Visit a page; the extension captures cleaned text + URL and posts to `/add_document` with `type=web`.

## Tests
```bash
pytest
```

## Notes
- Web ingest uses `httpx + BeautifulSoup` to strip boilerplate.
- YouTube ingest uses `youtube-transcript-api`; only works when transcripts are available.
- PDF ingest uses `pdfplumber`; ensure file paths are readable by the server.

