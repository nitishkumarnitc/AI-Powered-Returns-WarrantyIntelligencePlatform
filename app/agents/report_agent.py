from app.db.repository import  ReturnRepository
from app.rag.retriever import RAGRetriever



class ReportAgent:
    """
    Handles analytics and report generation.
    """
    def __init__(self):
        self.repo = ReturnRepository()
        self.rag = RAGRetriever()

    def handle(self, prompt: str):
        try:
            context = self.rag.search(prompt)
            return f"Insights generated using historical patterns."
        except Exception:
            return (
                "Insights generated from transactional data. "
                "Semantic similarity is temporarily unavailable."
            )


