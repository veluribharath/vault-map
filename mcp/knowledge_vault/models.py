from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class DocumentMetadata(BaseModel):
    source: str = Field(..., description="Origin descriptor e.g. pdf|markdown|web|youtube|text")
    uri: Optional[str] = Field(default=None, description="Source URI or path")
    title: Optional[str] = None
    tags: Optional[List[str]] = None
    extra: Optional[Dict[str, Any]] = None


class Chunk(BaseModel):
    id: str
    text: str
    metadata: DocumentMetadata
    chunk_index: int


class AddDocumentRequest(BaseModel):
    type: str = Field(..., description="One of text|markdown|pdf|web|youtube")
    content: Optional[str] = None
    path: Optional[str] = None
    uri: Optional[str] = None
    metadata: DocumentMetadata


class AddDocumentResponse(BaseModel):
    chunks_indexed: int
    document_uri: Optional[str] = None
    type: str


class SearchRequest(BaseModel):
    query: str
    top_k: int = 5
    filter: Optional[Dict[str, Any]] = None


class SearchHit(BaseModel):
    id: str
    text: str
    score: float
    metadata: DocumentMetadata


class SearchResponse(BaseModel):
    hits: List[SearchHit]
    topics: Optional[List[str]] = None


class SummaryRequest(BaseModel):
    query: str
    top_k: int = 5
    max_tokens: int = 256


class SummaryResponse(BaseModel):
    summary: str
    sources: List[SearchHit]
    topics: Optional[List[str]] = None

