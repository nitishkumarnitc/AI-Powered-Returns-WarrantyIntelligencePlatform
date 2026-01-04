from app.db.repository import  ReturnRepository
from app.rag.retriever import RAGRetriever



class ReportAgent:
    """
    Handles analytics and report generation.
    """
    def __init__(self):
        self.repo = ReturnRepository()
        self.rag = RAGRetriever()

    def handle(self, state: dict)->str:
        prompt=state.get("prompt","")
        docs = self.rag.retrieve(prompt,k=5)
        if not docs:
            return (
                "Insights generated from transactional data. "
                "Semantic similarity is temporarily unavailable."
            )

        # 🔹 Minimal insight synthesis (safe, deterministic)
        products={d.metadata.get("product") for d in docs if d.metadata}
        stores={d.metadata.get("store")  for d in docs if d.metadata}

        return (
            "Insight from historical return patterns:\n"
            f"-Related products:{', '.join(filter(None, products)) or 'N/A'}\n"
            f"- Impacted stores: {', '.join(filter(None, stores)) or 'N/A'}\n"
            "- Pattern indicates recurring return behavior."
        )




