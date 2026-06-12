"""
ProposalFlow AI — Project Pydantic Schemas
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ProjectBase(BaseModel):
    """Shared project fields."""
    project_name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    project_type: Optional[str] = Field(
        None, pattern="^(software_development|ai_ml|web_application|consulting)$"
    )
    budget: Optional[float] = Field(None, ge=0)
    timeline: Optional[str] = Field(None, max_length=100)
    scope: Optional[str] = None
    deliverables: Optional[str] = None
    tech_stack: Optional[str] = None
    complexity: Optional[str] = Field(None, pattern="^(low|medium|high|enterprise)$")


class ProjectCreate(ProjectBase):
    """Schema for creating a new project."""
    client_id: int


class ProjectUpdate(BaseModel):
    """Schema for updating a project (all fields optional)."""
    project_name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    project_type: Optional[str] = None
    budget: Optional[float] = Field(None, ge=0)
    timeline: Optional[str] = None
    status: Optional[str] = Field(None, pattern="^(draft|in_progress|completed|cancelled)$")
    scope: Optional[str] = None
    deliverables: Optional[str] = None
    tech_stack: Optional[str] = None
    complexity: Optional[str] = None


class ProjectResponse(ProjectBase):
    """Schema for project API responses."""
    id: int
    client_id: int
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ProjectListResponse(BaseModel):
    """Paginated list of projects."""
    projects: list[ProjectResponse]
    total: int
    page: int
    page_size: int
