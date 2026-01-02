import hashlib
import json

def generate_idempotency_key(payload: dict) -> str:
    """
    Deterministically generate an idempotency key
    from business-identifying fields only.
    """

    canonical = {
        "order_id": payload.get("order_id"),
        "product_name": payload.get("product_name"),
        "store_name": payload.get("store_name"),
        "date": str(payload.get("date")),
        "normalized_reason": payload.get("normalized_reason"),
    }

    # Remove None values
    canonical = {k: v for k, v in canonical.items() if v is not None}

    encoded = json.dumps(canonical, sort_keys=True).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()
