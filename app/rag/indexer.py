from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.documents import Document
from pathlib import Path

class RAGIndexer:
    def __init__(self):
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )

    def index_returns(self,returns:list):
        docs=[
            Document(
                page_content=r.raw_reason,
                metadata={
                    "product":r.product_name,
                    "store":r.store
                }
            )
            for r in returns
        ]

        db=FAISS.from_documents(docs,self.embeddings)
        db.save_local("vectorstore/faiss_index")