"""
ProposalFlow AI — FAISS Vector Store Manager

Thread-safe singleton that manages the lifecycle of a FAISS vector index:
creating, persisting, loading, querying, and deleting the index.

Usage::

    from rag.vector_store import FAISSManager

    manager = FAISSManager()
    manager.create_from_documents(chunks)
    results = manager.search("budget constraints", k=3)
"""

from __future__ import annotations

import logging
import os
import shutil
import threading
from pathlib import Path
from typing import Optional

from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_core.vectorstores import VectorStoreRetriever

from app.config import settings
from rag.embeddings import get_embeddings

logger = logging.getLogger(__name__)


class FAISSManager:
    """Thread-safe singleton manager for a FAISS vector store.

    Only one ``FAISSManager`` instance exists per process. All public methods
    are protected by a reentrant lock so the class is safe to use from
    concurrent threads (e.g. FastAPI workers).
    """

    _instance: Optional["FAISSManager"] = None
    _init_lock: threading.Lock = threading.Lock()

    # ------------------------------------------------------------------
    # Singleton
    # ------------------------------------------------------------------
    def __new__(cls) -> "FAISSManager":
        if cls._instance is None:
            with cls._init_lock:
                # Double-checked locking
                if cls._instance is None:
                    instance = super().__new__(cls)
                    instance._store: Optional[FAISS] = None
                    instance._lock = threading.RLock()
                    cls._instance = instance
        return cls._instance

    # ------------------------------------------------------------------
    # Index creation
    # ------------------------------------------------------------------
    def create_from_documents(self, documents: list[Document]) -> None:
        """Build a brand-new FAISS index from *documents*.

        Any previously loaded index is replaced.

        Args:
            documents: Chunked documents to embed and index.

        Raises:
            ValueError: If *documents* is empty.
        """
        if not documents:
            raise ValueError("Cannot create FAISS index from an empty document list.")

        with self._lock:
            logger.info(
                "Creating FAISS index from %d document(s)…", len(documents)
            )
            self._store = FAISS.from_documents(
                documents=documents,
                embedding=get_embeddings(),
            )
            logger.info("FAISS index created successfully.")

    # ------------------------------------------------------------------
    # Add documents to existing index
    # ------------------------------------------------------------------
    def add_documents(self, documents: list[Document]) -> None:
        """Add *documents* to the existing index.

        If no index is loaded yet, a new one is created instead.

        Args:
            documents: Additional documents to embed and index.

        Raises:
            ValueError: If *documents* is empty.
        """
        if not documents:
            raise ValueError("Cannot add an empty document list to the index.")

        with self._lock:
            if self._store is None:
                logger.info(
                    "No existing index; creating a new one with %d document(s).",
                    len(documents),
                )
                self.create_from_documents(documents)
                return

            logger.info("Adding %d document(s) to existing index.", len(documents))
            self._store.add_documents(documents)
            logger.info("Documents added successfully.")

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------
    def save(self, path: str | None = None) -> None:
        """Persist the current index to disk.

        Args:
            path: Directory to save the index in.  Defaults to
                ``settings.FAISS_INDEX_PATH``.

        Raises:
            RuntimeError: If no index is loaded.
        """
        with self._lock:
            if self._store is None:
                raise RuntimeError(
                    "No FAISS index in memory. Create or load one first."
                )

            save_dir = path or settings.FAISS_INDEX_PATH
            os.makedirs(save_dir, exist_ok=True)

            logger.info("Saving FAISS index to '%s'…", save_dir)
            self._store.save_local(save_dir)
            logger.info("FAISS index saved.")

    def load(self, path: str | None = None) -> None:
        """Load an index from disk into memory.

        Args:
            path: Directory containing the saved index.  Defaults to
                ``settings.FAISS_INDEX_PATH``.

        Raises:
            FileNotFoundError: If the index directory does not exist.
        """
        with self._lock:
            load_dir = path or settings.FAISS_INDEX_PATH

            if not Path(load_dir).is_dir():
                raise FileNotFoundError(
                    f"FAISS index directory not found: {load_dir}"
                )

            logger.info("Loading FAISS index from '%s'…", load_dir)
            self._store = FAISS.load_local(
                load_dir,
                embeddings=get_embeddings(),
                allow_dangerous_deserialization=True,
            )
            logger.info("FAISS index loaded successfully.")

    def delete(self, path: str | None = None) -> None:
        """Delete the persisted index from disk and clear the in-memory store.

        Args:
            path: Directory to delete.  Defaults to
                ``settings.FAISS_INDEX_PATH``.
        """
        with self._lock:
            delete_dir = path or settings.FAISS_INDEX_PATH

            if Path(delete_dir).is_dir():
                shutil.rmtree(delete_dir)
                logger.info("Deleted FAISS index directory: %s", delete_dir)
            else:
                logger.warning(
                    "FAISS index directory '%s' does not exist; nothing to delete.",
                    delete_dir,
                )

            self._store = None

    # ------------------------------------------------------------------
    # Querying
    # ------------------------------------------------------------------
    def search(self, query: str, k: int = 5) -> list[Document]:
        """Run a similarity search against the loaded index.

        Args:
            query: Natural-language search string.
            k: Number of nearest-neighbour results to return.

        Returns:
            List of matching ``Document`` objects, ordered by relevance.

        Raises:
            RuntimeError: If no index is currently loaded.
        """
        with self._lock:
            self._ensure_store()
            assert self._store is not None  # for type-checker
            logger.debug("FAISS similarity search: query=%r, k=%d", query, k)
            return self._store.similarity_search(query, k=k)

    def get_retriever(self, k: int = 5) -> VectorStoreRetriever:
        """Return a LangChain-compatible retriever backed by this index.

        Args:
            k: Number of documents the retriever should return per query.

        Returns:
            A ``VectorStoreRetriever`` instance.

        Raises:
            RuntimeError: If no index is currently loaded.
        """
        with self._lock:
            self._ensure_store()
            assert self._store is not None
            return self._store.as_retriever(
                search_type="similarity",
                search_kwargs={"k": k},
            )

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    @property
    def is_loaded(self) -> bool:
        """Return ``True`` if an index is currently held in memory."""
        return self._store is not None

    def _ensure_store(self) -> None:
        """Raise ``RuntimeError`` if no index is loaded.

        As a convenience, if an index directory exists on disk, attempt to
        load it automatically.
        """
        if self._store is not None:
            return

        # Auto-load from default path if available
        default_path = settings.FAISS_INDEX_PATH
        if Path(default_path).is_dir():
            logger.info(
                "Auto-loading FAISS index from default path: %s", default_path
            )
            self.load(default_path)
            return

        raise RuntimeError(
            "No FAISS index is loaded. Create one with "
            "create_from_documents() or load one with load()."
        )
