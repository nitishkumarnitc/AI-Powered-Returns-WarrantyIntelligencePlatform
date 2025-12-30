from typing import Dict, Optional
from langgraph.graph import StateGraph, END

from app.router import classify_intent
from app.agents.retrieval_agent import RetrievalAgent
from app.agents.report_agent import ReportAgent
from app.agents.forecasting_agent import ForecastingAgent


class AgentState(dict):
    """
    Shared state passed between LangGraph nodes.
    """
    prompt: str
    intent: Optional[str]
    response: Optional[str]


class Coordinator:
    """
    MCP-style Coordinator using LangGraph.
    Orchestrates routing and agent execution.
    """

    def __init__(self):
        self.retrieval_agent = RetrievalAgent()
        self.report_agent = ReportAgent()
        self.forecasting_agent = ForecastingAgent()

        self.graph = self._build_graph()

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
            lambda state: state["intent"],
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
        return {"intent": intent}

    def _handle_retrieval(self, state: AgentState) -> Dict:
        result = self.retrieval_agent.handle(state["prompt"])
        return {"response": result}

    def _handle_report(self, state: AgentState) -> Dict:
        result = self.report_agent.handle(state["prompt"])
        return {"response": result}

    def _handle_forecast(self, state: AgentState) -> Dict:
        result = self.forecasting_agent.handle(state["prompt"])
        return {"response": result}
