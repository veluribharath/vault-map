from __future__ import annotations

import asyncio
from fastapi import FastAPI, HTTPException

from .config import Settings
from .models import AddDocumentRequest, SearchRequest, SummaryRequest
from .services import KnowledgeVaultService


def create_app() -> FastAPI:
    settings = Settings.load()
    service = KnowledgeVaultService(settings)
    app = FastAPI(title="Knowledge Vault MCP", version="0.1.0")
    app.state.settings = settings
    app.state.service = service

    @app.get("/health")
    async def health():
        return {"status": "ok"}

    @app.post("/add_document")
    async def add_document(req: AddDocumentRequest):
        try:
            return await service.add_document(req)
        except Exception as exc:  # pragma: no cover - surfaced to client
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.post("/search")
    async def search(req: SearchRequest):
        return await service.search(req)

    @app.post("/summaries")
    async def summaries(req: SummaryRequest):
        return await service.summarize(req)

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=app.state.settings.host, port=app.state.settings.port)

