import json
from pathlib import Path

from app.ingestion.pdf_loader import load_pdfs_from_folder
from app.ingestion.chunker import chunk_documents


def ingest_local_pdfs(
    raw_folder: str = "data/raw_pdfs",
    output_file: str = "data/processed/chunks.json"
):
    documents = load_pdfs_from_folder(raw_folder)
    chunks = chunk_documents(documents)

    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(chunks, file, indent=2, ensure_ascii=False)

    return {
        "documents_processed": len(set(doc["document"] for doc in documents)),
        "chunks_created": len(chunks),
        "output_file": str(output_path)
    }