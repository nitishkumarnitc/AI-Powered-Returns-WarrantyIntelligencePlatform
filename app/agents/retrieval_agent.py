from app.db.repository import ReturnRepository
from app.rag.indexer import RAGIndexer
from app.rag.retriever import RAGRetriever
from app.security.encryption import encrypt
from app.security.pii_filter import redact_pii
from app.utils.hashing import generate_idempotency_key

SIMILARITY_WARNING_THRESHOLD = 0.85

class RetrievalAgent:
    def __init__(self):
        self.repo = ReturnRepository()
        self.indexer = RAGIndexer()
        self.retriever = RAGRetriever()

    def handle(self, prompt: str):
        payload = {
            "product_name": "Apple TV",
            "store": "Taipei 101 Apple Store",
            "price_paid": 3000,
            "discount_pct": 10,
            "purchase_date": "2024-12-01",
            "raw_reason": encrypt(redact_pii("USB port not working")),
            "normalized_reason": "hardware_port_failure",
        }

        payload["idempotency_key"] = generate_idempotency_key(payload)

        # 🔍 Soft semantic check (BEFORE insert)
        similar = self.retriever.search_with_scores(payload["raw_reason"])

        warnings = [
            {
                "return_id": doc.metadata.get("return_id"),
                "score": score,
                "product": doc.metadata.get("product"),
                "store": doc.metadata.get("store"),
            }
            for doc, score in similar
            if score >= SIMILARITY_WARNING_THRESHOLD
        ]

        # ✅ Hard idempotent insert
        record = self.repo.insert_idempotent(payload)

        # Index only after DB commit
        self.indexer.index_returns([record])

        response = (
            f"Return recorded for {record.product_name} at {record.store} "
            f"(Return ID: {record.id})."
        )

        if warnings:
            response += (
                f"\n⚠️ Note: {len(warnings)} similar return(s) detected "
                f"for the same issue. This may indicate a recurring defect."
            )

        return response
