"""
ProposalFlow AI — FollowUp, Document, Chat, Quotation, Email Schemas
"""

from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field


# ---- FollowUp Schemas ----

class FollowUpCreate(BaseModel):
    client_id: int
    project_id: Optional[int] = None
    follow_up_date: date
    follow_up_type: Optional[str] = Field(None, pattern="^(call|email|meeting|demo)$")
    notes: Optional[str] = None


class FollowUpUpdate(BaseModel):
    follow_up_date: Optional[date] = None
    follow_up_type: Optional[str] = None
    notes: Optional[str] = None
    status: Optional[str] = Field(None, pattern="^(pending|completed|cancelled)$")


class FollowUpResponse(BaseModel):
    id: int
    client_id: int
    project_id: Optional[int] = None
    follow_up_date: date
    follow_up_type: Optional[str] = None
    notes: Optional[str] = None
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


# ---- Document Schemas ----

class DocumentResponse(BaseModel):
    id: int
    filename: str
    original_filename: str
    file_type: str
    file_size: Optional[int] = None
    chunk_count: Optional[int] = None
    description: Optional[str] = None
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class DocumentListResponse(BaseModel):
    documents: list[DocumentResponse]
    total: int


# ---- Chat Schemas ----

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, description="User message")
    session_id: Optional[str] = Field(None, description="Chat session ID (auto-generated if not provided)")


class ChatResponse(BaseModel):
    session_id: str
    response: str
    agent_used: Optional[str] = None


class ChatHistoryResponse(BaseModel):
    session_id: str
    messages: list[dict]


# ---- Quotation Schemas ----

class QuotationGenerateRequest(BaseModel):
    project_id: int
    include_breakdown: bool = True
    discount_percent: Optional[float] = Field(None, ge=0, le=50)


class QuotationResponse(BaseModel):
    project_id: int
    project_name: str
    client_name: str
    quotation_content: str
    total_estimated_cost: Optional[float] = None
    generated_at: datetime


# ---- Email Schemas ----

class EmailGenerateRequest(BaseModel):
    client_id: int
    project_id: Optional[int] = None
    email_type: str = Field(
        ..., pattern="^(initial_outreach|follow_up|proposal_delivery|thank_you)$"
    )
    additional_context: Optional[str] = None


class EmailResponse(BaseModel):
    subject: str
    body: str
    to_email: str
    email_type: str
    generated_at: datetime


# ---- Analytics Schemas ----

class AnalyticsOverview(BaseModel):
    total_clients: int
    active_projects: int
    proposals_sent: int
    proposals_accepted: int
    pending_follow_ups: int
    total_revenue: Optional[float] = None


# ---- Auth Schemas ----

class UserCreate(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., min_length=8)
    full_name: str = Field(..., min_length=1, max_length=255)
    role: str = Field("user", pattern="^(user|admin)$")


class UserLogin(BaseModel):
    email: str
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    role: str
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
