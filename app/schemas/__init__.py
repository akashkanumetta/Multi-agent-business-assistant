"""
ProposalFlow AI — Schemas Package
"""

from app.schemas.client import (
    ClientCreate,
    ClientListResponse,
    ClientResponse,
    ClientUpdate,
)
from app.schemas.common import (
    AnalyticsOverview,
    ChatHistoryResponse,
    ChatRequest,
    ChatResponse,
    DocumentListResponse,
    DocumentResponse,
    EmailGenerateRequest,
    EmailResponse,
    FollowUpCreate,
    FollowUpResponse,
    FollowUpUpdate,
    QuotationGenerateRequest,
    QuotationResponse,
    TokenResponse,
    UserCreate,
    UserLogin,
    UserResponse,
)
from app.schemas.project import (
    ProjectCreate,
    ProjectListResponse,
    ProjectResponse,
    ProjectUpdate,
)
from app.schemas.proposal import (
    ProposalGenerateRequest,
    ProposalListResponse,
    ProposalResponse,
    ProposalUpdate,
)

__all__ = [
    "ClientCreate", "ClientUpdate", "ClientResponse", "ClientListResponse",
    "ProjectCreate", "ProjectUpdate", "ProjectResponse", "ProjectListResponse",
    "ProposalGenerateRequest", "ProposalUpdate", "ProposalResponse", "ProposalListResponse",
    "FollowUpCreate", "FollowUpUpdate", "FollowUpResponse",
    "DocumentResponse", "DocumentListResponse",
    "ChatRequest", "ChatResponse", "ChatHistoryResponse",
    "QuotationGenerateRequest", "QuotationResponse",
    "EmailGenerateRequest", "EmailResponse",
    "AnalyticsOverview",
    "UserCreate", "UserLogin", "UserResponse", "TokenResponse",
]
