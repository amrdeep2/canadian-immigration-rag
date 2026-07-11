## Disclaimer

This project is only for testing and educational purposes. It may produce incomplete or incorrect answers. Always verify immigration information with official sources such as Immigration, Refugees and Citizenship Canada (IRCC) or a qualified professional.

# Canadian Immigration RAG Assistant

A full-stack RAG demo that answers questions about Canadian immigration documents using local document retrieval and grounded citations.

This project is for testing, learning, and educational purposes only. It is not legal advice, immigration advice, or an official Government of Canada service.

## What it does

- Loads Canadian immigration PDF documents
- Splits the documents into searchable chunks
- Creates local embeddings with FastEmbed
- Stores vectors in a local Qdrant vector database
- Retrieves relevant document chunks for a user question
- Generates a grounded answer with citations using Ollama or OpenAI-compatible models
- Provides a React frontend and FastAPI backend

## Tech stack

- Frontend: React + Vite
- Backend: FastAPI
- Retrieval: FastEmbed embeddings + Qdrant vector DB
- Local LLM: Ollama
- Optional hosted LLM: OpenAI-compatible API
- PDF processing: pypdf
