"""
ProposalFlow AI — Client Router
CRUD endpoints for client management.
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.client import (
    ClientCreate,
    ClientListResponse,
    ClientResponse,
    ClientUpdate,
)
from app.services import client_service

router = APIRouter(prefix="/clients", tags=["Clients"])


@router.post(
    "/",
    response_model=ClientResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new client",
)
async def create_client(
    client_data: ClientCreate,
    db: AsyncSession = Depends(get_db),
) -> ClientResponse:
    """Create a new client record in the CRM."""
    try:
        client = await client_service.create_client(db, client_data)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    return ClientResponse.model_validate(client)


@router.get(
    "/",
    response_model=ClientListResponse,
    summary="List clients with pagination",
)
async def list_clients(
    skip: int = Query(0, ge=0, description="Records to skip"),
    limit: int = Query(20, ge=1, le=100, description="Max records to return"),
    status_filter: str | None = Query(
        None, alias="status", pattern="^(lead|active|inactive|closed)$"
    ),
    db: AsyncSession = Depends(get_db),
) -> ClientListResponse:
    """Return a paginated list of clients with optional status filtering."""
    clients, total = await client_service.get_clients(
        db, skip=skip, limit=limit, status=status_filter
    )
    return ClientListResponse(
        clients=[ClientResponse.model_validate(c) for c in clients],
        total=total,
        page=(skip // limit) + 1,
        page_size=limit,
    )


@router.get(
    "/{client_id}",
    response_model=ClientResponse,
    summary="Get a single client",
)
async def get_client(
    client_id: int,
    db: AsyncSession = Depends(get_db),
) -> ClientResponse:
    """Fetch a client by its primary key."""
    client = await client_service.get_client(db, client_id)
    if client is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Client with id {client_id} not found",
        )
    return ClientResponse.model_validate(client)


@router.put(
    "/{client_id}",
    response_model=ClientResponse,
    summary="Update a client",
)
async def update_client(
    client_id: int,
    client_data: ClientUpdate,
    db: AsyncSession = Depends(get_db),
) -> ClientResponse:
    """Partially update a client's fields."""
    client = await client_service.update_client(db, client_id, client_data)
    if client is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Client with id {client_id} not found",
        )
    return ClientResponse.model_validate(client)


@router.delete(
    "/{client_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a client",
)
async def delete_client(
    client_id: int,
    db: AsyncSession = Depends(get_db),
) -> None:
    """Delete a client and all associated projects (cascade)."""
    deleted = await client_service.delete_client(db, client_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Client with id {client_id} not found",
        )
