import os
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

FAISS_PATH = "data/faiss/returns_index"


class RAGRetriever:
    def __init__(self):
        self.embedder = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )
        self.db = self._load_db()

    def _load_db(self):
        if not os.path.exists(FAISS_PATH):
            return None

        return FAISS.load_local(
            FAISS_PATH,
            self.embedder,
            allow_dangerous_deserialization=True,
        )

    def search_with_scores(self, query: str, k: int = 5):
        if not self.db:
            return []  # 🔥 CRITICAL: prevents NoneType crash

        return self.db.similarity_search_with_score(query, k=k)

    def retrieve(self, query: str, k: int = 5):
        if not self.db:
            return []

        return self.db.similarity_search(query, k=k)
