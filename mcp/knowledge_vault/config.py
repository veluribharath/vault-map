"""
Configuration helpers for the Knowledge Vault MCP server.
"""
from __future__ import annotations

import os
from pydantic import BaseModel, Field


class Settings(BaseModel):
    chroma_path: str = Field(default="./data/chroma", description="Local path for Chroma persistence")
    embedding_model: str = Field(default="text-embedding-3-small")
    completion_model: str = Field(default="gpt-4o-mini")
    openai_api_key: str | None = Field(default=None)
    host: str = Field(default="0.0.0.0")
    port: int = Field(default=8000)

    @classmethod
    def load(cls) -> "Settings":
        return cls(
            chroma_path=os.getenv("CHROMA_PATH", "./data/chroma"),
            embedding_model=os.getenv("EMBEDDING_MODEL", "text-embedding-3-small"),
            completion_model=os.getenv("COMPLETION_MODEL", "gpt-4o-mini"),
            openai_api_key=os.getenv("OPENAI_API_KEY"),
            host=os.getenv("HOST", "0.0.0.0"),
            port=int(os.getenv("PORT", "8000")),
        )

