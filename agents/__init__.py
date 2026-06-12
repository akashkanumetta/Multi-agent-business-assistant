"""
ProposalFlow AI — Multi-Agent System Package

LangGraph-based multi-agent workflow for business proposal automation.
Agents: Supervisor, Client Analysis, Proposal Generator, Pricing, Email, CRM.
"""

from agents.state import AgentState
from agents.graph import build_agent_graph

__all__ = [
    "AgentState",
    "build_agent_graph",
]
