from typing import Dict, Optional
from langgraph.graph import StateGraph, END

from app.router import classify_intent
from app.agents.retrieval_agent import RetrievalAgent
from app.agents.report_agent import ReportAgent
from app.agents.forecasting_agent import ForecastingAgent
from app.utils.audit import log_audit_event
from app.utils.tracing import ExecutionTracer


class AgentState(dict):
    """
    Shared state passed between LangGraph nodes.
    """
    prompt: str
    request_id: str
    intent: Optional[str]
    response: Optional[str]


class Coordinator:
    """
    MCP-style Coordinator using LangGraph.
    Orchestrates routing and agent execution.
    """

    def __init__(self):
        print("Initializing Coordinator...")
        self.tracer = ExecutionTracer()
        self.retrieval_agent = RetrievalAgent()
        self.report_agent = ReportAgent()
        self.forecasting_agent = ForecastingAgent()

        self.graph = self._build_graph()
        self.tracer = ExecutionTracer()

    def _build_graph(self):
        graph = StateGraph(AgentState)

        # --------------------
        # Nodes
        # --------------------
        graph.add_node("route", self._route_intent)
        graph.add_node("retrieval", self._handle_retrieval)
        graph.add_node("report", self._handle_report)
        graph.add_node("forecast", self._handle_forecast)

        # --------------------
        # Entry Point
        # --------------------
        graph.set_entry_point("route")

        # --------------------
        # Conditional Routing
        # --------------------
        graph.add_conditional_edges(
            "route",
            lambda state: state.get("intent", "read"),
            {
                "write": "retrieval",
                "read": "report",
                "forecast": "forecast",
            },
        )

        # --------------------
        # Terminal Edges
        # --------------------
        graph.add_edge("retrieval", END)
        graph.add_edge("report", END)
        graph.add_edge("forecast", END)

        return graph.compile()

    # ====================
    # Node Implementations
    # ====================

    def _route_intent(self, state: AgentState) -> Dict:
        intent = classify_intent(state["prompt"])

        new_state = {
            **state,
            "intent": intent,
        }

        self.tracer.trace("route", new_state)

        log_audit_event(
            request_id=new_state["request_id"],
            actor="user",
            component="coordinator",
            action="intent_classified",
            details={"intent": intent}
        )

        return new_state

    def _handle_retrieval(self, state: AgentState) -> Dict:
        self.tracer.trace("retrieval", state)
        log_audit_event(
            request_id=state["request_id"],
            actor="system",
            component="retrieval_agent",
            action="handle",
        )
        result = self.retrieval_agent.handle(state["prompt"])
        return {**state,"response": result}

    def _handle_report(self, state: AgentState) -> Dict:
        self.tracer.trace("report", state)
        log_audit_event(
            request_id=state["request_id"],
            actor="system",
            component="report_agent",
            action="handle",
        )
        result = self.report_agent.handle(state["prompt"])
        return {**state,"response": result}

    def _handle_forecast(self, state: AgentState) -> Dict:
        self.tracer.trace("forecast", state)
        log_audit_event(
            request_id=state["request_id"],
            actor="system",
            component="forecasting_agent",
            action="handle",
        )
        result = self.forecasting_agent.handle(state["prompt"])
        return {**state,"response": result}
