from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings

class RAGRetriever:

    def __init__(self):
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
        )
        self.db=FAISS.load_local(
            "vectorstore/faiss_index",
            self.embeddings,
            allow_dangerous_deserialization=True,
        )
    def search(self, query):
        return self.db.similarity_search(query,k=5)

    def search_with_scores(self, param):
        pass
