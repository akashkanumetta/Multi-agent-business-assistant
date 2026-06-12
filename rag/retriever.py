"""
ProposalFlow AI — High-Level Retriever Module

Thin convenience layer over :class:`~rag.vector_store.FAISSManager` that
returns either raw ``Document`` objects or a pre-formatted context string
ready to inject into an LLM prompt.

Usage::

    from rag.retriever import retrieve_context, retrieve_documents

    context_str = retrieve_context("project budget constraints")
    raw_docs    = retrieve_documents("project timeline")
"""

from __future__ import annotations

import logging
from pathlib import Path

from langchain_core.documents import Document

from rag.vector_store import FAISSManager

logger = logging.getLogger(__name__)


def retrieve_documents(query: str, k: int = 5) -> list[Document]:
    """Retrieve the *k* most relevant documents for *query*.

    Args:
        query: Natural-language search query.
        k: Maximum number of documents to return.

    Returns:
        List of ``Document`` objects ordered by relevance.
        Returns an empty list if the index is unavailable or the
        query yields no results.
    """
    if not query or not query.strip():
        logger.warning("retrieve_documents called with an empty query.")
        return []

    try:
        manager = FAISSManager()
        results = manager.search(query=query.strip(), k=k)
        logger.info(
            "Retrieved %d document(s) for query: %r", len(results), query[:80]
        )
        return results
    except RuntimeError as exc:
        logger.error("Retrieval failed (index may not exist): %s", exc)
        return []
    except Exception as exc:
        logger.error("Unexpected error during retrieval: %s", exc, exc_info=True)
        return []


def retrieve_context(query: str, k: int = 5) -> str:
    """Retrieve and format relevant context for LLM consumption.

    The output is a numbered list where each entry contains the chunk text
    together with its source metadata, making it easy for a downstream LLM
    to cite sources.

    Args:
        query: Natural-language search query.
        k: Maximum number of context snippets to include.

    Returns:
        A formatted multi-line string.  Returns a descriptive fallback
        message when no relevant context is found.

    Example output::

        [1] (Source: rfp.pdf | Page: 2 | Chunk: 0)
        The project budget shall not exceed $500,000 …

        [2] (Source: notes.txt | Page: 1 | Chunk: 3)
        Timeline milestones include a Phase-1 delivery …
    """
    documents = retrieve_documents(query, k=k)

    if not documents:
        return "No relevant context found for the given query."

    formatted_parts: list[str] = []
    for idx, doc in enumerate(documents, start=1):
        meta = doc.metadata
        source = Path(meta.get("source", "unknown")).name
        page = meta.get("page_number", "N/A")
        chunk = meta.get("chunk_index", "N/A")

        header = f"[{idx}] (Source: {source} | Page: {page} | Chunk: {chunk})"
        formatted_parts.append(f"{header}\n{doc.page_content}")

    context = "\n\n".join(formatted_parts)
    logger.debug("Formatted context (%d chars) for query: %r", len(context), query[:80])
    return context
