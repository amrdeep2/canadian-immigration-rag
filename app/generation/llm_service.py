from typing import Any

from openai import OpenAI, OpenAIError

from app.config import settings


def build_context_text(chunks: list[dict[str, Any]]) -> str:
    """Format retrieved chunks into a readable context block for the LLM."""
    # The LLM should only answer from retrieved policy chunks, so we pass the
    # chunk text plus useful source metadata into the prompt.
    context_parts = []

    for index, chunk in enumerate(chunks, start=1):
        context_parts.append(
            "\n".join(
                [
                    f"Source {index}:",
                    f"Document: {chunk.get('document')}",
                    f"Page: {chunk.get('page')}",
                    f"Chunk ID: {chunk.get('chunk_id')}",
                    f"Text: {chunk.get('text', '')}",
                ]
            )
        )

    return "\n\n".join(context_parts)


def build_prompt(question: str, chunks: list[dict[str, Any]]) -> str:
    """Create the instruction prompt sent to OpenAI."""
    # This prompt keeps the generation step grounded. The model is instructed
    # to use only retrieved context instead of guessing from general knowledge.
    context_text = build_context_text(chunks)

    return f"""
You are an assistant for a Canadian immigration policy RAG system.

Answer the user's question using only the context below.
If the context does not contain enough information, say that the retrieved
documents do not provide enough information.

Context:
{context_text}

Question:
{question}
""".strip()


def generate_answer(question: str, chunks: list[dict[str, Any]]) -> str:
    """Generate a grounded answer from retrieved chunks using OpenAI."""
    # If there are no chunks, there is nothing useful to send to the LLM.
    if not chunks:
        return "I could not find relevant document chunks to answer this question."

    # You do not have an API key yet, so this guard lets the API keep working.
    # Later, add OPENAI_API_KEY to .env and this function will call OpenAI.
    if not settings.openai_api_key:
        return (
            "LLM generation is wired but not configured yet. "
            "Add OPENAI_API_KEY to your .env file to generate an answer. "
            "For now, review the returned citations from BM25 retrieval."
        )

    client = OpenAI(api_key=settings.openai_api_key)
    prompt = build_prompt(question, chunks)

    try:
        # The Responses API sends the grounded prompt to the selected OpenAI
        # model and returns generated text. output_text is the SDK helper for
        # plain text.
        response = client.responses.create(
            model=settings.openai_model,
            input=prompt,
        )
    except OpenAIError:
        # Do not return raw provider errors to the frontend. Error messages can
        # contain operational details that are useful for logs but not users.
        return (
            "The LLM service could not generate an answer right now. "
            "Please check the backend configuration and try again."
        )

    return response.output_text
