import os
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings

FAISS_PATH = "data/faiss/returns_index"


class RAGIndexer:
    def __init__(self):
        self.embedder = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )

    def index_returns(self, returns: list):
        """
        Index new Return rows into FAISS.
        Safe to call multiple times.
        """
        if not returns:
            return

        docs = []
        for r in returns:
            if not r:
                continue
            text = r.normalized_reason or r.return_reason
            docs.append(
                Document(
                    page_content=text,
                    metadata={
                        "return_id": r.id,
                        "product": r.product_name,
                        "store": r.store_name,
                        "category": r.category,
                        "date": str(r.date),
                    },
                )
            )
            if not docs:
                return

        # 🔹 Load existing index OR create new
        if os.path.exists(FAISS_PATH):
            db = FAISS.load_local(
                FAISS_PATH,
                self.embedder,
                allow_dangerous_deserialization=True,
            )
            db.add_documents(docs)
        else:
            db = FAISS.from_documents(docs, self.embedder)

        db.save_local(FAISS_PATH)
