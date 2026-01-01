from langgraph.graph import StateGraph
from typing import Dict, List
import time

class ExecutionTracer:
    """
    Lightweight execution tracer for LangGraph.
    """

    def __init__(self):
        self.events: List[Dict] = []

    def trace(self, node_name: str, state: Dict):
        self.events.append({
            "node": node_name,
            "timestamp": time.time(),
            "intent": state.get("intent"),
        })

    def export(self):
        return self.events
