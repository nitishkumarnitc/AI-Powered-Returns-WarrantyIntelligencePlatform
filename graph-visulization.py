from app.main import coordinator

graph = coordinator.graph
graph.get_graph().draw_mermaid_png("docs/langgraph_flow.png")
