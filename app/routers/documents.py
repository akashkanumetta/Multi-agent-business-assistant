"""
ProposalFlow AI — Document Router
Endpoints for document upload, listing, deletion, and knowledge base search.
"""

import logging
from typing import Optional

from fastapi import APIRouter, Depends, Form, HTTPException, Query, UploadFile, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.common import DocumentListResponse, DocumentResponse
from app.services import document_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/documents", tags=["Documents"])


class SearchRequest(BaseModel):
    """Request body for knowledge base search."""
    query: str = Field(..., min_length=1, description="Search query for the knowledge base")
    top_k: int = Field(5, ge=1, le=20, description="Number of results to return")


class SearchResult(BaseModel):
    """A single search result from the knowledge base."""
    content: str
    metadata: dict = {}
    score: float | None = None


class SearchResponse(BaseModel):
    """Response for knowledge base search."""
    query: str
    results: list[SearchResult]
    total: int


@router.post(
    "/upload",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload a document to the knowledge base",
)
async def upload_document(
    file: UploadFile,
    description: Optional[str] = Form(None),
    db: AsyncSession = Depends(get_db),
) -> DocumentResponse:
    """Upload a document (PDF, DOCX, TXT, MD, CSV).

    The file is saved to disk, then processed through the RAG pipeline:
    loaded, chunked, and indexed into the FAISS vector store.
    """
    try:
        document = await document_service.upload_document(
            db, file=file, description=description
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    except Exception as exc:
        logger.error("Document upload failed: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Document upload failed: {exc}",
        ) from exc
    return DocumentResponse.model_validate(document)


@router.get(
    "/",
    response_model=DocumentListResponse,
    summary="List all documents",
)
async def list_documents(
    db: AsyncSession = Depends(get_db),
) -> DocumentListResponse:
    """Return all documents in the knowledge base."""
    documents, total = await document_service.get_documents(db)
    return DocumentListResponse(
        documents=[DocumentResponse.model_validate(d) for d in documents],
        total=total,
    )


@router.delete(
    "/{document_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a document",
)
async def delete_document(
    document_id: int,
    db: AsyncSession = Depends(get_db),
) -> None:
    """Delete a document from the database and disk."""
    deleted = await document_service.delete_document(db, document_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document with id {document_id} not found",
        )


@router.post(
    "/search",
    response_model=SearchResponse,
    summary="Search the knowledge base",
)
async def search_knowledge_base(
    request: SearchRequest,
) -> SearchResponse:
    """Perform semantic search against the FAISS vector store via the RAG retriever.

    This endpoint does not require a database session — it queries the
    in-memory/on-disk FAISS index directly.
    """
    try:
        from rag.retriever import retrieve_context

        results = retrieve_context(query=request.query, top_k=request.top_k)
    except Exception as exc:
        logger.error("Knowledge base search failed: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Search failed: {exc}",
        ) from exc

    search_results = []
    if isinstance(results, list):
        for item in results:
            if hasattr(item, "page_content"):
                # LangChain Document objects
                score = getattr(item, "score", None)
                search_results.append(
                    SearchResult(
                        content=item.page_content,
                        metadata=item.metadata if hasattr(item, "metadata") else {},
                        score=score,
                    )
                )
            elif isinstance(item, tuple) and len(item) == 2:
                # (Document, score) tuples
                doc, score = item
                search_results.append(
                    SearchResult(
                        content=doc.page_content if hasattr(doc, "page_content") else str(doc),
                        metadata=doc.metadata if hasattr(doc, "metadata") else {},
                        score=float(score) if score is not None else None,
                    )
                )
            elif isinstance(item, str):
                search_results.append(SearchResult(content=item))

    return SearchResponse(
        query=request.query,
        results=search_results,
        total=len(search_results),
    )
