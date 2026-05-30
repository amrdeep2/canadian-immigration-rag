import json
from pathlib import Path
from typing import Any

from rank_bm25 import BM25Okapi


CHUNKS_FILE = Path(__file__).resolve().parents[2] / "data" / "processed" / "chunks.json"


def simple_tokenize(text: str) -> list[str]:
    """Convert text into lowercase word tokens for BM25 keyword matching."""
    # Tokenization is needed because BM25 does not compare raw paragraphs directly.
    # It ranks documents by matching query terms against the terms in each chunk.
    # This simple tokenizer is intentionally beginner-friendly for now:
    # lowercase the text, then split on whitespace.
    return text.lower().split()


def load_chunks() -> list[dict[str, Any]]:
    """Load processed document chunks from data/processed/chunks.json."""
    # BM25 needs a searchable collection of text chunks. In this project, the
    # ingestion pipeline has already saved those chunks into chunks.json.
    if not CHUNKS_FILE.exists():
        return []

    with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def bm25_search(query: str, top_k: int = 5) -> list[dict[str, Any]]:
    """Search chunks with BM25 and return the highest scoring matches."""
    # BM25 is a classic keyword-based ranking algorithm.
    # It gives higher scores to chunks that contain important query words,
    # while also considering term frequency and chunk length.
    chunks = load_chunks()

    if not chunks or not query.strip() or top_k < 1:
        return []

    # Each chunk must be tokenized before BM25 can build its keyword index.
    # The corpus is a list of token lists, one token list per chunk.
    tokenized_chunks = [
        simple_tokenize(chunk.get("text", ""))
        for chunk in chunks
    ]

    # BM25Okapi builds the ranking model from the tokenized chunks.
    bm25 = BM25Okapi(tokenized_chunks)

    # The user query must be tokenized in the same way as the chunks so the
    # query terms can be compared against the chunk terms.
    tokenized_query = simple_tokenize(query)

    # get_scores returns one BM25 score for every chunk in the corpus.
    # Higher score means BM25 thinks the chunk is more relevant to the query.
    scores = bm25.get_scores(tokenized_query)

    # Pair each chunk with its score, then sort from highest score to lowest.
    ranked_results = sorted(
        zip(chunks, scores),
        key=lambda item: item[1],
        reverse=True,
    )

    top_results = []

    # Keep only the top_k results and return the metadata the API layer needs.
    for chunk, score in ranked_results[:top_k]:
        top_results.append(
            {
                "chunk_id": chunk.get("chunk_id"),
                "document": chunk.get("document"),
                "page": chunk.get("page"),
                "text": chunk.get("text", ""),
                "score": float(score),
            }
        )

    return top_results
