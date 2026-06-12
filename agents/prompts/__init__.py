"""
ProposalFlow AI — Agent Prompts Package

Each sub-module exports a ``SYSTEM_PROMPT`` string constant that is injected
as the system message for the corresponding agent node.
"""

from agents.prompts.supervisor import SYSTEM_PROMPT as SUPERVISOR_PROMPT
from agents.prompts.client_analysis import SYSTEM_PROMPT as CLIENT_ANALYSIS_PROMPT
from agents.prompts.proposal import SYSTEM_PROMPT as PROPOSAL_PROMPT
from agents.prompts.pricing import SYSTEM_PROMPT as PRICING_PROMPT
from agents.prompts.email import SYSTEM_PROMPT as EMAIL_PROMPT
from agents.prompts.crm import SYSTEM_PROMPT as CRM_PROMPT

__all__ = [
    "SUPERVISOR_PROMPT",
    "CLIENT_ANALYSIS_PROMPT",
    "PROPOSAL_PROMPT",
    "PRICING_PROMPT",
    "EMAIL_PROMPT",
    "CRM_PROMPT",
]
