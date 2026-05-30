import uuid


def chunk_text(text: str, chunk_size: int = 900, overlap: int = 150):
    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


def chunk_documents(documents):
    all_chunks = []

    for doc in documents:
        text_chunks = chunk_text(doc["text"])

        for index, chunk in enumerate(text_chunks):
            all_chunks.append({
                "chunk_id": str(uuid.uuid4()),
                "document": doc["document"],
                "page": doc["page"],
                "chunk_index": index,
                "text": chunk
            })

    return all_chunks