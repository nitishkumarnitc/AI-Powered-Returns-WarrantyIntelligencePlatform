from app.db.repository import ReturnRepository
from app.rag.indexer import RAGIndexer
from app.rag.retriever import RAGRetriever
from app.security.encryption import encrypt
from app.security.pii_filter import redact_pii
from app.utils.hashing import generate_idempotency_key

SIMILARITY_WARNING_THRESHOLD = 0.85


class RetrievalAgent:
    """
    Handles return creation with:
    - semantic similarity warnings
    - idempotent insertion
    - post-commit indexing
    """

    REQUIRED_FIELDS = {
        "order_id",
        "product_name",
        "category",
        "store_name",
        "cost",
        "normalized_reason",
        "date",
    }

    def __init__(self):
        self.repo = ReturnRepository()
        self.indexer = RAGIndexer()
        self.retriever = RAGRetriever()

    def handle(self, state: dict) -> str:

        draft = state.get("draft") or {}
        extracted = state.get("extracted") or {}

        # Merge extracted fields
        draft.update(extracted)
        state["draft"] = draft

        missing = self.REQUIRED_FIELDS - draft.keys()

        # ---- Phase 1: Ask questions ----
        if missing:
            if "product_name" not in draft:
                return "Sure 🙂 Please tell me which item you’d like to return and why."
            if "cost" not in draft:
                return "Got it. Can you also tell me how much you bought it for?"
            if "date" not in draft:
                return "Thanks. When was the item purchased?"
            return f"I still need: {', '.join(missing)}"

        # ---- Phase 2: Commit ----
        payload = {
            "product_name": draft["product_name"],
            "store_name": draft["store_name"],
            "normalized_reason": draft["normalized_reason"],
            "return_reason": encrypt(
                redact_pii(draft.get("raw_reason", draft["normalized_reason"]))
            ),
            "cost": draft["cost"],
            "date": draft["date"],
        }

        payload["idempotency_key"] = generate_idempotency_key(payload)

        record = self.repo.insert_idempotent(payload)
        self.indexer.index_returns([record])

        # Clear draft
        state["draft"] = {}

        return (
            f"Got it. I have inserted a new item for refund which is "
            f"{record.product_name}, purchased at {record.store_name} "
            f"at {record.cost} because {draft['normalized_reason'].replace('_', ' ')}. "
            "Is there anything else I can help you with? Have a great day! 😊"
        )
    # Internal helpers
    # -------------------------
    def _check_similarity(self, draft: dict):
        similar = self.retriever.search_with_scores(
            draft["normalized_reason"]
        )
        return [
            {"return_id": d.metadata.get("return_id"), "score": s}
            for d, s in similar
            if s >= SIMILARITY_WARNING_THRESHOLD
        ]

    def _commit_return(self, draft: dict):
        # 🔐 Encrypt only at persistence boundary
        payload = {
            **draft,
            "return_reason": encrypt(
                redact_pii(draft.get("raw_reason", ""))
            ),
        }
        payload["idempotency_key"] = generate_idempotency_key(payload)

        record = self.repo.insert_idempotent(payload)
        if record:
            self.indexer.index_returns([record])
        return record
