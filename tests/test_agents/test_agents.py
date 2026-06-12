"""
ProposalFlow AI — Agent Tests
Tests for the multi-agent system components.
"""

import pytest

from agents.state import AgentState


class TestAgentState:
    """Test the AgentState TypedDict structure."""

    def test_state_has_required_keys(self):
        """Verify AgentState has all required fields."""
        state: AgentState = {
            "messages": [],
            "current_agent": "",
            "task_type": "chat",
            "client_info": None,
            "project_info": None,
            "retrieved_context": None,
            "generated_output": None,
            "next_agent": None,
        }
        assert state["task_type"] == "chat"
        assert state["messages"] == []
        assert state["next_agent"] is None

    def test_state_with_data(self):
        """Verify AgentState works with populated data."""
        state: AgentState = {
            "messages": [],
            "current_agent": "supervisor",
            "task_type": "proposal",
            "client_info": {"name": "Acme Corp", "email": "acme@test.com"},
            "project_info": {"name": "AI Platform", "budget": 50000},
            "retrieved_context": "Some RAG context here...",
            "generated_output": "Generated proposal text...",
            "next_agent": "proposal_generator",
        }
        assert state["current_agent"] == "supervisor"
        assert state["client_info"]["name"] == "Acme Corp"
        assert state["project_info"]["budget"] == 50000


class TestGraphBuilder:
    """Test the LangGraph workflow builder."""

    def test_build_graph_returns_compiled(self):
        """Verify build_agent_graph returns a compiled graph."""
        from agents.graph import build_agent_graph

        graph = build_agent_graph()
        assert graph is not None
        # Compiled graphs have an invoke method
        assert hasattr(graph, "invoke")
        assert hasattr(graph, "ainvoke")

    def test_route_agent_valid_targets(self):
        """Test routing function with valid agent targets."""
        from agents.graph import route_agent

        for target in ["client_analysis", "proposal_generator", "pricing", "email", "crm", "FINISH"]:
            state = {"next_agent": target}
            assert route_agent(state) == target

    def test_route_agent_unknown_defaults_to_finish(self):
        """Test routing function with unknown target defaults to FINISH."""
        from agents.graph import route_agent

        state = {"next_agent": "unknown_agent"}
        assert route_agent(state) == "FINISH"

    def test_route_agent_missing_defaults_to_finish(self):
        """Test routing function with missing next_agent defaults to FINISH."""
        from agents.graph import route_agent

        state = {}
        assert route_agent(state) == "FINISH"


class TestSupervisorParsing:
    """Test supervisor routing decision parsing."""

    def test_parse_valid_json(self):
        """Test parsing valid JSON routing decision."""
        from agents.supervisor import _parse_routing_decision

        result = _parse_routing_decision('{"next_agent": "pricing", "reason": "User wants a quote"}')
        assert result["next_agent"] == "pricing"
        assert "reason" in result

    def test_parse_json_with_markdown_fences(self):
        """Test parsing JSON wrapped in markdown code fences."""
        from agents.supervisor import _parse_routing_decision

        raw = '```json\n{"next_agent": "email", "reason": "Draft email"}\n```'
        result = _parse_routing_decision(raw)
        assert result["next_agent"] == "email"

    def test_parse_json_embedded_in_text(self):
        """Test parsing JSON embedded in surrounding text."""
        from agents.supervisor import _parse_routing_decision

        raw = 'I think we should route to {"next_agent": "crm", "reason": "Update CRM"} for this task.'
        result = _parse_routing_decision(raw)
        assert result["next_agent"] == "crm"
