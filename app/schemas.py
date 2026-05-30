from pydantic import BaseModel, Field
from typing import List, Optional


class AskRequest(BaseModel):
    """Validate the user's question and retrieval settings."""

    question: str
    top_k: int = Field(default=5, ge=1, le=10)


class Citation(BaseModel):
    """Represent one source chunk returned by retrieval."""

    document: str
    chunk_id: str
    text: str
    page: Optional[int] = None


class AskResponse(BaseModel):
    """Represent the final answer plus its supporting citations."""

    answer: str
    citations: List[Citation]
    confidence_score: float


class IngestResponse(BaseModel):
    """Represent the result of ingesting local PDFs."""

    message: str
    documents_processed: int
    chunks_created: int
