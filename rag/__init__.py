"""
ProposalFlow AI — RAG (Retrieval-Augmented Generation) Pipeline

This package provides a complete RAG pipeline for ingesting documents,
chunking text, generating embeddings, storing/retrieving vectors via
FAISS, and returning contextualised results.

Modules:
    loader      — Document loaders for PDF, DOCX, and TXT files.
    chunker     — Text splitting with metadata preservation.
    embeddings  — Google Generative AI embedding model access.
    vector_store — FAISS index management (create, save, load, search).
    retriever   — High-level retrieval interface for downstream agents.
"""

from rag.loader import DocumentLoaderFactory
from rag.chunker import chunk_documents
from rag.embeddings import get_embeddings
from rag.vector_store import FAISSManager
from rag.retriever import retrieve_context, retrieve_documents

__all__ = [
    "DocumentLoaderFactory",
    "chunk_documents",
    "get_embeddings",
    "FAISSManager",
    "retrieve_context",
    "retrieve_documents",
]
