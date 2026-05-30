from fastapi import FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.generation.llm_service import generate_answer
from app.ingestion.ingest_service import ingest_local_pdfs
from app.retrieval.bm25 import bm25_search
from app.schemas import AskRequest, AskResponse, IngestResponse
from app.security.rate_limiter import check_rate_limit


app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.get_allowed_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check():
    """Return a simple health check response for the API."""
    return {
        "status": "ok",
        "app_name": settings.app_name,
        "environment": settings.environment
    }


@app.post("/ingest/local", response_model=IngestResponse)
def ingest_local_documents():
    """Load local PDFs, chunk them, and save chunks for retrieval."""
    if not settings.enable_local_ingest:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Local PDF ingestion is disabled in this environment.",
        )

    result = ingest_local_pdfs()

    return {
        "message": "PDFs loaded and chunked successfully.",
        "documents_processed": result["documents_processed"],
        "chunks_created": result["chunks_created"],
    }


@app.post("/ask", response_model=AskResponse)
def ask_question(request: AskRequest, http_request: Request):
    """Retrieve relevant chunks with BM25 and generate an answer."""
    check_rate_limit(http_request)

    results = bm25_search(request.question, request.top_k)
    answer = generate_answer(request.question, results)

    citations = [
        {
            "document": result["document"],
            "chunk_id": result["chunk_id"],
            "text": result["text"],
            "page": result["page"]
        }
        for result in results
    ]

    return {
        "answer": answer,
        "citations": citations,
        "confidence_score": results[0]["score"] if results else 0.0
    }
