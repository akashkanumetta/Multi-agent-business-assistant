"""
ProposalFlow AI — Document Chunker Module

Splits a list of ``langchain_core.documents.Document`` objects into smaller,
overlapping chunks suitable for embedding and vector-store indexing.

Uses LangChain's ``RecursiveCharacterTextSplitter`` with sensible defaults
tuned for business-proposal content.

Usage::

    from rag.chunker import chunk_documents
    chunks = chunk_documents(documents)
"""

from __future__ import annotations

import logging
from typing import Final

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Splitter defaults
# ---------------------------------------------------------------------------
DEFAULT_CHUNK_SIZE: Final[int] = 800
DEFAULT_CHUNK_OVERLAP: Final[int] = 150
DEFAULT_SEPARATORS: Final[list[str]] = ["\n\n", "\n", ". ", " ", ""]


def _build_splitter(
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
    separators: list[str] | None = None,
) -> RecursiveCharacterTextSplitter:
    """Create a configured ``RecursiveCharacterTextSplitter``.

    Args:
        chunk_size: Maximum characters per chunk.
        chunk_overlap: Number of overlapping characters between consecutive chunks.
        separators: Ordered list of separators to try when splitting.

    Returns:
        A ready-to-use text splitter instance.
    """
    return RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=separators or DEFAULT_SEPARATORS,
        length_function=len,
        is_separator_regex=False,
    )


def chunk_documents(
    documents: list[Document],
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
    separators: list[str] | None = None,
) -> list[Document]:
    """Split documents into smaller chunks, preserving and enriching metadata.

    Each resulting chunk inherits the parent document's metadata and receives
    an additional ``chunk_index`` field indicating its ordinal position within
    the parent.

    Args:
        documents: Source documents to split.
        chunk_size: Maximum characters per chunk.
        chunk_overlap: Overlap between adjacent chunks.
        separators: Custom separator hierarchy (optional).

    Returns:
        A flat list of chunked ``Document`` objects with enhanced metadata.
        Returns an empty list if *documents* is empty.
    """
    if not documents:
        logger.warning("chunk_documents received an empty document list.")
        return []

    splitter = _build_splitter(chunk_size, chunk_overlap, separators)

    chunked_docs: list[Document] = []
    for doc in documents:
        if not doc.page_content.strip():
            logger.debug(
                "Skipping empty document (source=%s).",
                doc.metadata.get("source", "unknown"),
            )
            continue

        try:
            splits = splitter.split_documents([doc])
        except Exception as exc:
            logger.error(
                "Failed to chunk document (source=%s): %s",
                doc.metadata.get("source", "unknown"),
                exc,
            )
            continue

        for idx, chunk in enumerate(splits):
            # Enrich metadata with chunk ordering info
            chunk.metadata = {
                **doc.metadata,
                **chunk.metadata,
                "chunk_index": idx,
                "total_chunks": len(splits),
            }
            chunked_docs.append(chunk)

    logger.info(
        "Chunked %d document(s) into %d chunk(s) (size=%d, overlap=%d).",
        len(documents),
        len(chunked_docs),
        chunk_size,
        chunk_overlap,
    )
    return chunked_docs
