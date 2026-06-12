"""
ProposalFlow AI — Document Loader Module

Provides file-type-aware document loading for PDF, DOCX, and TXT files.
Each loader returns a list of ``langchain_core.documents.Document`` objects
with rich metadata (source path, page number, file type).

Usage::

    docs = DocumentLoaderFactory.load("proposal.pdf")
"""

from __future__ import annotations

import logging
import os
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Final

from langchain_core.documents import Document

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Supported extensions
# ---------------------------------------------------------------------------
SUPPORTED_EXTENSIONS: Final[set[str]] = {".pdf", ".docx", ".txt"}


# ---------------------------------------------------------------------------
# Abstract base
# ---------------------------------------------------------------------------
class BaseDocumentLoader(ABC):
    """Interface every format-specific loader must implement."""

    @abstractmethod
    def load(self, file_path: str) -> list[Document]:
        """Load *file_path* and return a list of ``Document`` objects."""


# ---------------------------------------------------------------------------
# PDF Loader
# ---------------------------------------------------------------------------
class PDFLoader(BaseDocumentLoader):
    """Extract text from PDF files using ``pypdf``."""

    def load(self, file_path: str) -> list[Document]:
        """Load a PDF and return one ``Document`` per page.

        Args:
            file_path: Absolute or relative path to the PDF file.

        Returns:
            List of ``Document`` objects, one per page that contains text.

        Raises:
            FileNotFoundError: If *file_path* does not exist.
            ValueError: If the PDF contains no extractable text.
        """
        from pypdf import PdfReader

        path = Path(file_path)
        if not path.is_file():
            raise FileNotFoundError(f"PDF file not found: {file_path}")

        try:
            reader = PdfReader(str(path))
        except Exception as exc:
            logger.error("Failed to read PDF '%s': %s", file_path, exc)
            raise ValueError(f"Corrupted or unreadable PDF: {file_path}") from exc

        documents: list[Document] = []
        for page_num, page in enumerate(reader.pages, start=1):
            try:
                text = page.extract_text() or ""
            except Exception as exc:
                logger.warning(
                    "Could not extract text from page %d of '%s': %s",
                    page_num,
                    file_path,
                    exc,
                )
                continue

            text = text.strip()
            if not text:
                continue

            documents.append(
                Document(
                    page_content=text,
                    metadata={
                        "source": str(path.resolve()),
                        "page_number": page_num,
                        "file_type": "pdf",
                    },
                )
            )

        if not documents:
            logger.warning("PDF '%s' produced no extractable text.", file_path)

        return documents


# ---------------------------------------------------------------------------
# DOCX Loader
# ---------------------------------------------------------------------------
class DOCXLoader(BaseDocumentLoader):
    """Extract text from Microsoft Word *.docx* files using ``python-docx``."""

    def load(self, file_path: str) -> list[Document]:
        """Load a DOCX file and return a single ``Document``.

        Args:
            file_path: Path to the DOCX file.

        Returns:
            A list containing one ``Document`` (all paragraphs concatenated).

        Raises:
            FileNotFoundError: If *file_path* does not exist.
            ValueError: If the file is corrupted or contains no text.
        """
        from docx import Document as DocxDocument

        path = Path(file_path)
        if not path.is_file():
            raise FileNotFoundError(f"DOCX file not found: {file_path}")

        try:
            doc = DocxDocument(str(path))
        except Exception as exc:
            logger.error("Failed to read DOCX '%s': %s", file_path, exc)
            raise ValueError(f"Corrupted or unreadable DOCX: {file_path}") from exc

        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        text = "\n\n".join(paragraphs).strip()

        if not text:
            logger.warning("DOCX '%s' contains no text.", file_path)
            return []

        return [
            Document(
                page_content=text,
                metadata={
                    "source": str(path.resolve()),
                    "page_number": 1,
                    "file_type": "docx",
                },
            )
        ]


# ---------------------------------------------------------------------------
# TXT Loader
# ---------------------------------------------------------------------------
class TXTLoader(BaseDocumentLoader):
    """Load plain-text files."""

    def load(self, file_path: str) -> list[Document]:
        """Read a plain-text file and return a single ``Document``.

        Args:
            file_path: Path to the text file.

        Returns:
            A list with one ``Document`` (entire file content).

        Raises:
            FileNotFoundError: If *file_path* does not exist.
        """
        path = Path(file_path)
        if not path.is_file():
            raise FileNotFoundError(f"TXT file not found: {file_path}")

        try:
            text = path.read_text(encoding="utf-8").strip()
        except UnicodeDecodeError:
            logger.warning(
                "UTF-8 decoding failed for '%s', retrying with latin-1", file_path
            )
            text = path.read_text(encoding="latin-1").strip()
        except Exception as exc:
            logger.error("Failed to read TXT '%s': %s", file_path, exc)
            raise ValueError(f"Unreadable text file: {file_path}") from exc

        if not text:
            logger.warning("TXT file '%s' is empty.", file_path)
            return []

        return [
            Document(
                page_content=text,
                metadata={
                    "source": str(path.resolve()),
                    "page_number": 1,
                    "file_type": "txt",
                },
            )
        ]


# ---------------------------------------------------------------------------
# Loader registry / factory
# ---------------------------------------------------------------------------
_LOADER_MAP: dict[str, type[BaseDocumentLoader]] = {
    ".pdf": PDFLoader,
    ".docx": DOCXLoader,
    ".txt": TXTLoader,
}


class DocumentLoaderFactory:
    """Auto-detect file type and delegate to the appropriate loader.

    Example::

        docs = DocumentLoaderFactory.load("rfp.pdf")
    """

    @staticmethod
    def load(file_path: str) -> list[Document]:
        """Load a document, selecting the correct loader by extension.

        Args:
            file_path: Path to the file to ingest.

        Returns:
            List of ``Document`` objects with metadata.

        Raises:
            FileNotFoundError: If the file does not exist.
            ValueError: If the extension is unsupported or loading fails.
        """
        path = Path(file_path)
        if not path.is_file():
            raise FileNotFoundError(f"File not found: {file_path}")

        ext = path.suffix.lower()
        loader_cls = _LOADER_MAP.get(ext)
        if loader_cls is None:
            raise ValueError(
                f"Unsupported file type '{ext}'. "
                f"Supported types: {', '.join(sorted(SUPPORTED_EXTENSIONS))}"
            )

        logger.info("Loading '%s' with %s", file_path, loader_cls.__name__)
        return loader_cls().load(file_path)
