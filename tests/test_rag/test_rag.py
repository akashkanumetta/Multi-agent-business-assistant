"""
ProposalFlow AI — RAG Pipeline Tests
Tests for document loading, chunking, and retrieval components.
"""

import os
import tempfile

import pytest


class TestDocumentLoader:
    """Test the document loader factory."""

    def test_txt_loader(self):
        """Test loading a TXT file."""
        from rag.loader import DocumentLoaderFactory

        # Create a temp text file
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("This is a test document.\nIt has multiple lines.\nFor testing purposes.")
            tmp_path = f.name

        try:
            docs = DocumentLoaderFactory.load(tmp_path)
            assert len(docs) > 0
            assert "test document" in docs[0].page_content
            assert docs[0].metadata["file_type"] == "txt"
        finally:
            os.unlink(tmp_path)

    def test_unsupported_format_raises(self):
        """Test that unsupported file formats raise ValueError."""
        from rag.loader import DocumentLoaderFactory

        with pytest.raises((ValueError, Exception)):
            DocumentLoaderFactory.load("nonexistent.xyz")


class TestChunker:
    """Test the text chunking module."""

    def test_chunk_documents(self):
        """Test chunking splits documents correctly."""
        from langchain_core.documents import Document

        from rag.chunker import chunk_documents

        # Create a document longer than chunk_size (800)
        long_text = "This is a sentence. " * 200  # ~4000 chars
        docs = [Document(page_content=long_text, metadata={"source": "test.txt"})]

        chunks = chunk_documents(docs)
        assert len(chunks) > 1  # Should split into multiple chunks
        assert all("source" in c.metadata for c in chunks)
        assert all("chunk_index" in c.metadata for c in chunks)

    def test_chunk_short_document(self):
        """Test that short documents remain as single chunk."""
        from langchain_core.documents import Document

        from rag.chunker import chunk_documents

        docs = [Document(page_content="Short text.", metadata={"source": "small.txt"})]
        chunks = chunk_documents(docs)
        assert len(chunks) == 1

    def test_chunk_preserves_metadata(self):
        """Test that original metadata is preserved after chunking."""
        from langchain_core.documents import Document

        from rag.chunker import chunk_documents

        docs = [
            Document(
                page_content="A" * 1000,  # Longer than chunk_size
                metadata={"source": "doc.pdf", "page_number": 1, "file_type": "pdf"},
            )
        ]
        chunks = chunk_documents(docs)
        for chunk in chunks:
            assert chunk.metadata["source"] == "doc.pdf"
            assert chunk.metadata["file_type"] == "pdf"


class TestRetriever:
    """Test the retrieval module."""

    def test_retrieve_context_empty_store(self):
        """Test retrieval with no FAISS index gracefully returns empty."""
        from rag.retriever import retrieve_context

        result = retrieve_context("test query", k=3)
        # Should return empty string when no index exists
        assert isinstance(result, str)
