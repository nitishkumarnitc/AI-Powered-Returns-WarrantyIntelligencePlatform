from datetime import datetime
from typing import Dict, Optional, Any, List
from langgraph.graph import StateGraph, END

from app.extractors.return_extractor import extract_return_fields
from app.router import classify_intent
from app.agents.retrieval_agent import RetrievalAgent
from app.agents.report_agent import ReportAgent
from app.agents.forecasting_agent import ForecastingAgent
from app.utils.audit import log_audit_event
from app.utils.tracing import ExecutionTracer


class AgentState(dict):
    """
    Shared mutable state across LangGraph nodes.
    This is the single source of truth for a request.
    """

    # 🔹 Input
    prompt: str

    # 🔹 Metadata
    request_id: str
    created_at: datetime

    # 🔹 Routing
    intent: Optional[str]

    # 🔹 Working memory (multi-turn safe)
    draft: Optional[Dict[str, Any]]
    extracted: Optional[Dict[str, Any]]

    # 🔹 Agent outputs (isolated)
    retrieval_result: Optional[Any]
    report_result: Optional[Any]
    forecast_result: Optional[Any]

    # 🔹 Safety controls
    requires_confirmation: bool
    confirmed: bool
    write_allowed: bool

    # 🔹 Final response
    response: Optional[str]

    # 🔹 Observability
    trace: List[Dict[str, Any]]
    errors: List[str]


class Coordinator:
    """
    MCP-style Coordinator using LangGraph.
    """

    def __init__(self):
        print("Initializing Coordinator...")
        self.tracer = ExecutionTracer()

        self.retrieval_agent = RetrievalAgent()
        self.report_agent = ReportAgent()
        self.forecasting_agent = ForecastingAgent()

        self.graph = self._build_graph()

    def _build_graph(self):
        graph = StateGraph(dict)

        # Nodes
        graph.add_node("route", self._route_intent)
        graph.add_node("retrieval", self._handle_retrieval)
        graph.add_node("report", self._handle_report)
        graph.add_node("forecast", self._handle_forecast)

        # Entry
        graph.set_entry_point("route")

        # Routing
        graph.add_conditional_edges(
            "route",
            lambda s: s["intent"],
            {
                "write": "retrieval",
                "read": "report",
                "forecast": "forecast",
            },
        )

        # Terminal
        graph.add_edge("retrieval", END)
        graph.add_edge("report", END)
        graph.add_edge("forecast", END)

        return graph.compile()

    # =========================
    # Node Implementations
    # =========================

    def _route_intent(self, state: Dict) -> Dict:
        intent = classify_intent(state["prompt"])
        state["intent"] = intent

        self._trace(state, "route", {"intent": intent})

        log_audit_event(
            request_id=state["request_id"],
            actor="user",
            component="coordinator",
            action="intent_classified",
            details={"intent": intent},
        )

        return state

    def _handle_retrieval(self, state: dict) -> dict:
        self._trace(state, "retrieval")

        extracted = extract_return_fields(state["prompt"])
        state.setdefault("draft", {}).update(extracted)

        response_text = self.retrieval_agent.handle(state)
        state["response"] = response_text

        return state
    def _handle_report(self, state: Dict) -> Dict:
        self._trace(state, "report")

        log_audit_event(
            request_id=state["request_id"],
            actor="system",
            component="report_agent",
            action="invoked",
        )

        result = self.report_agent.handle(state)
        state["report_result"] = result
        state["response"] = result

        return state

    def _handle_forecast(self, state: Dict) -> Dict:
        self._trace(state, "forecast")

        log_audit_event(
            request_id=state["request_id"],
            actor="system",
            component="forecasting_agent",
            action="invoked",
        )

        result:str = self.forecasting_agent.handle(state)
        state["forecast_result"] = result
        state["response"] = result

        return state

    # =========================
    # RESPONSE COMPOSER
    # =========================
    def _compose_response(self, result: Dict) -> str:
        if not result:
            return "Sure 😊 How can I help you today?"

        if result["status"] == "COLLECTING":
            fields = ", ".join(result["missing"])
            return (
                "Sure 😊 I just need a bit more information:\n"
                f"• {fields}"
            )

        if result["status"] == "COMPLETED":
            msg = (
                f"Got it! I’ve recorded a return for "
                f"{result['product_name']} from {result['store_name']}."
            )

            if result.get("warnings"):
                msg += (
                    "\n\n⚠️ We’ve seen similar issues before. "
                    "This might indicate a recurring defect."
                )

            return msg + "\n\nIs there anything else I can help you with?"

        return "Thanks! Let me know how I can help further."

    # =========================
    # Helpers
    # =========================

    def _trace(self, state: Dict, node: str, extra: Dict = None):
        state.setdefault("trace", []).append({
            "node": node,
            "timestamp": datetime.utcnow().isoformat(),
            **(extra or {}),
        })
        self.tracer.trace(node, state)