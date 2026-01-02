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
        # 🔹 simulated extracted payload (later comes from UI / API)
        raw_payload = {
            "order_id": "1001",
            "product": "Headphones",
            "product_name": "Sony WH-1000XM5",
            "category": "Electronics",
            "store_name": "Riverdale Outlet",
            "cost": 128,
            "approved_flag": False,
            "date": None,

            "raw_reason": encrypt(redact_pii("USB port not working")),
            "normalized_reason": "hardware_port_failure",
        }

        raw_payload["idempotency_key"] = generate_idempotency_key(raw_payload)

        # 🔍 Semantic check (safe even if vectorstore missing)
        similar = self.retriever.search_with_scores(
            raw_payload["normalized_reason"]
        )

        if not similar:
            return "No relevant historical context found. Showing summary instead."

        warnings = [
            {
                "return_id": doc.metadata.get("return_id"),
                "score": score,
            }
            for doc, score in similar
            if score >= SIMILARITY_WARNING_THRESHOLD
        ]

        # ✅ Map payload → ORM-safe dict
        db_payload = self._map_payload_to_return(raw_payload)

        # ✅ Idempotent DB insert
        record = self.repo.insert_idempotent(db_payload)

        # 📦 Index only after commit
        self.indexer.index_returns([record])

        response = (
            f"Return recorded for {record.product_name} "
            f"at {record.store_name} (Return ID: {record.id})"
        )

        if warnings:
            response += (
                f"\n⚠️ {len(warnings)} similar return(s) detected. "
                "Possible recurring defect."
            )

        return response

    def _map_payload_to_return(self, payload: dict) -> dict:
        return {
            "idempotency_key": payload["idempotency_key"],
            "order_id": payload["order_id"],
            "product": payload["product"],
            "product_name": payload["product_name"],
            "category": payload["category"],
            "return_reason": payload["raw_reason"],
            "normalized_reason": payload.get("normalized_reason"),
            "cost": payload["cost"],
            "approved_flag": payload.get("approved_flag", False),
            "store_name": payload["store_name"],
            "date": payload.get("date"),
        }
