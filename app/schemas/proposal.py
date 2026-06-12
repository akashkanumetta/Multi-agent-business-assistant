"""
ProposalFlow AI — Proposal Pydantic Schemas
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ProposalGenerateRequest(BaseModel):
    """Request schema for generating a proposal via agents."""
    project_id: int
    additional_context: Optional[str] = Field(None, description="Extra instructions for the AI")
    template_type: Optional[str] = Field(
        "software_development",
        pattern="^(software_development|ai_ml|web_application|consulting)$",
    )


class ProposalUpdate(BaseModel):
    """Schema for updating proposal status."""
    title: Optional[str] = Field(None, max_length=500)
    content: Optional[str] = None
    status: Optional[str] = Field(None, pattern="^(draft|sent|accepted|rejected)$")


class ProposalResponse(BaseModel):
    """Schema for proposal API responses."""
    id: int
    project_id: int
    title: str
    content: str
    proposal_path: Optional[str] = None
    version: int
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ProposalListResponse(BaseModel):
    """Paginated list of proposals."""
    proposals: list[ProposalResponse]
    total: int
