"""
ProposalFlow AI — Client Pydantic Schemas
Request/Response models for Client API endpoints.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class ClientBase(BaseModel):
    """Shared client fields."""
    client_name: str = Field(..., min_length=1, max_length=255, description="Client full name")
    email: str = Field(..., max_length=255, description="Client email address")
    company: Optional[str] = Field(None, max_length=255, description="Company name")
    phone: Optional[str] = Field(None, max_length=50, description="Phone number")
    industry: Optional[str] = Field(None, max_length=100, description="Industry sector")
    notes: Optional[str] = Field(None, description="Additional notes")


class ClientCreate(ClientBase):
    """Schema for creating a new client."""
    pass


class ClientUpdate(BaseModel):
    """Schema for updating a client (all fields optional)."""
    client_name: Optional[str] = Field(None, min_length=1, max_length=255)
    email: Optional[str] = Field(None, max_length=255)
    company: Optional[str] = Field(None, max_length=255)
    phone: Optional[str] = Field(None, max_length=50)
    industry: Optional[str] = Field(None, max_length=100)
    status: Optional[str] = Field(None, pattern="^(lead|active|inactive|closed)$")
    notes: Optional[str] = None


class ClientResponse(ClientBase):
    """Schema for client API responses."""
    id: int
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ClientListResponse(BaseModel):
    """Paginated list of clients."""
    clients: list[ClientResponse]
    total: int
    page: int
    page_size: int
