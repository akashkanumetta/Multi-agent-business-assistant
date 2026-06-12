"""
ProposalFlow AI — Document Service
Handles file upload, RAG ingestion, and document management.
"""

import logging
import uuid
from pathlib import Path
from typing import Optional

from fastapi import UploadFile
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.document import Document

logger = logging.getLogger(__name__)

# Allowed file extensions for upload
ALLOWED_EXTENSIONS = {"pdf", "docx", "txt", "md", "csv"}


def _get_extension(filename: str) -> str:
    """Extract lowercased file extension without the dot."""
    return Path(filename).suffix.lstrip(".").lower()


async def upload_document(
    db: AsyncSession,
    file: UploadFile,
    description: Optional[str] = None,
) -> Document:
    """Upload a document, process it through the RAG pipeline, and persist metadata.

    Steps:
        1. Validate file extension.
        2. Save to UPLOAD_DIR with a unique name.
        3. Load & chunk via RAG utilities.
        4. Add chunks to the FAISS vector store.
        5. Store metadata in the database.

    Args:
        db: Async database session.
        file: The uploaded file object.
        description: Optional human-readable description.

    Returns:
        The persisted Document instance.

    Raises:
        ValueError: If the file type is not supported.
        RuntimeError: If RAG processing fails.
    """
    original_filename = file.filename or "unknown"
    ext = _get_extension(original_filename)
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(
            f"File type '.{ext}' is not supported. "
            f"Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}"
        )

    # Save file to disk
    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)

    unique_name = f"{uuid.uuid4().hex}_{original_filename}"
    file_path = upload_dir / unique_name

    content = await file.read()
    file_path.write_bytes(content)
    file_size = len(content)

    # RAG processing: load → chunk → vectorize
    chunk_count = 0
    try:
        from rag.loader import DocumentLoaderFactory
        from rag.chunker import chunk_documents
        from rag.vector_store import FAISSManager

        loaded_docs = DocumentLoaderFactory.load(str(file_path))
        chunks = chunk_documents(loaded_docs)
        chunk_count = len(chunks)

        faiss_manager = FAISSManager(index_path=settings.FAISS_INDEX_PATH)
        faiss_manager.add_documents(chunks)

        logger.info(
            "RAG processed '%s': %d chunks indexed", original_filename, chunk_count
        )
    except Exception as exc:
        logger.warning(
            "RAG processing failed for '%s': %s — document saved anyway",
            original_filename,
            exc,
        )

    # Persist metadata
    document = Document(
        filename=unique_name,
        original_filename=original_filename,
        file_path=str(file_path),
        file_type=ext,
        file_size=file_size,
        chunk_count=chunk_count,
        description=description,
        status="processed" if chunk_count > 0 else "failed",
    )
    db.add(document)
    await db.commit()
    await db.refresh(document)
    logger.info("Uploaded document id=%s filename='%s'", document.id, original_filename)
    return document


async def get_documents(db: AsyncSession) -> tuple[list[Document], int]:
    """List all documents ordered by creation date.

    Args:
        db: Async database session.

    Returns:
        Tuple of (list of Document objects, total count).
    """
    query = select(Document).order_by(Document.created_at.desc())
    result = await db.execute(query)
    documents = list(result.scalars().all())

    total_result = await db.execute(select(func.count(Document.id)))
    total = total_result.scalar_one()

    return documents, total


async def delete_document(db: AsyncSession, document_id: int) -> bool:
    """Delete a document record and its file from disk.

    Args:
        db: Async database session.
        document_id: The document's primary key.

    Returns:
        True if deleted, False if not found.
    """
    result = await db.execute(select(Document).where(Document.id == document_id))
    document = result.scalar_one_or_none()
    if document is None:
        return False

    # Remove file from disk if it exists
    file_path = Path(document.file_path)
    if file_path.exists():
        try:
            file_path.unlink()
            logger.info("Deleted file: %s", file_path)
        except OSError as exc:
            logger.warning("Failed to delete file %s: %s", file_path, exc)

    await db.delete(document)
    await db.commit()
    logger.info("Deleted document id=%s", document_id)
    return True
