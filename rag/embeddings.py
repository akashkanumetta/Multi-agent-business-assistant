"""
ProposalFlow AI — Embeddings Module

Provides a cached singleton accessor for the Google Generative AI embedding
model used across the RAG pipeline.

Usage::

    from rag.embeddings import get_embeddings
    embedding_model = get_embeddings()
"""

from __future__ import annotations

import logging
from functools import lru_cache

from langchain_google_genai import GoogleGenerativeAIEmbeddings

from app.config import settings

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Model configuration
# ---------------------------------------------------------------------------
_EMBEDDING_MODEL: str = "models/embedding-001"


@lru_cache(maxsize=1)
def get_embeddings() -> GoogleGenerativeAIEmbeddings:
    """Return a cached ``GoogleGenerativeAIEmbeddings`` instance.

    The instance is created once and reused for the lifetime of the process,
    avoiding redundant initialisation overhead and ensuring consistent
    behaviour across the application.

    Returns:
        A configured ``GoogleGenerativeAIEmbeddings`` object.

    Raises:
        ValueError: If ``GOOGLE_API_KEY`` is not set in the application
            settings.
    """
    api_key = settings.GOOGLE_API_KEY
    if not api_key:
        raise ValueError(
            "GOOGLE_API_KEY is not configured. "
            "Set it in your .env file or environment variables."
        )

    logger.info("Initialising Google embedding model: %s", _EMBEDDING_MODEL)
    return GoogleGenerativeAIEmbeddings(
        model=_EMBEDDING_MODEL,
        google_api_key=api_key,
    )
