"""
ProposalFlow AI — LangGraph Workflow

Builds and compiles the multi-agent state graph.  The supervisor node sits
at the centre: every request enters through it, gets routed to a specialist
agent, and then loops back to the supervisor for further routing or
termination.

Usage::

    from agents.graph import build_agent_graph

    graph = build_agent_graph()
    result = graph.invoke({
        "messages": [HumanMessage(content="Draft a proposal for Acme Corp")],
        "current_agent": "",
        "task_type": "",
        "client_info": None,
        "project_info": None,
        "retrieved_context": None,
        "generated_output": None,
        "next_agent": None,
    })
"""

import logging
from typing import Any

from langgraph.graph import END, START, StateGraph

from agents.client_analysis import client_analysis_node
from agents.crm_agent import crm_node
from agents.email_agent import email_node
from agents.pricing import pricing_node
from agents.proposal_generator import proposal_generator_node
from agents.state import AgentState
from agents.supervisor import supervisor_node

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Routing function used by conditional edges
# ---------------------------------------------------------------------------

def route_agent(state: AgentState) -> str:
    """Determine the next node based on the supervisor's routing decision.

    Args:
        state: Current shared agent state (after supervisor has set
            ``next_agent``).

    Returns:
        The name of the next node to execute, or ``"FINISH"`` to end.
    """
    next_agent = state.get("next_agent", "FINISH")

    valid_targets = {
        "client_analysis",
        "proposal_generator",
        "pricing",
        "email",
        "crm",
        "FINISH",
    }

    if next_agent not in valid_targets:
        logger.warning(
            "route_agent received unknown target '%s'; defaulting to FINISH.",
            next_agent,
        )
        return "FINISH"

    logger.info("route_agent → %s", next_agent)
    return next_agent


# ---------------------------------------------------------------------------
# Graph builder
# ---------------------------------------------------------------------------

def build_agent_graph() -> Any:
    """Construct and compile the ProposalFlow AI multi-agent graph.

    The compiled graph is a runnable that accepts an ``AgentState`` dict
    and returns the final state after the supervisor decides to ``FINISH``.

    Returns:
        A compiled LangGraph ``CompiledGraph`` instance.
    """
    workflow = StateGraph(AgentState)

    # ---- Register nodes ----
    workflow.add_node("supervisor", supervisor_node)
    workflow.add_node("client_analysis", client_analysis_node)
    workflow.add_node("proposal_generator", proposal_generator_node)
    workflow.add_node("pricing", pricing_node)
    workflow.add_node("email", email_node)
    workflow.add_node("crm", crm_node)

    # ---- Entry edge ----
    workflow.add_edge(START, "supervisor")

    # ---- Conditional routing from supervisor ----
    workflow.add_conditional_edges(
        "supervisor",
        route_agent,
        {
            "client_analysis": "client_analysis",
            "proposal_generator": "proposal_generator",
            "pricing": "pricing",
            "email": "email",
            "crm": "crm",
            "FINISH": END,
        },
    )

    # ---- All specialist agents loop back to supervisor ----
    for agent_name in (
        "client_analysis",
        "proposal_generator",
        "pricing",
        "email",
        "crm",
    ):
        workflow.add_edge(agent_name, "supervisor")

    # ---- Compile and return ----
    compiled = workflow.compile()
    logger.info("ProposalFlow AI agent graph compiled successfully.")
    return compiled
