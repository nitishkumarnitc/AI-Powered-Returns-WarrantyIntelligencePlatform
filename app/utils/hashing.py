import hashlib
import json

def generate_idempotency_key(payload:dict)->str:
    """
    Deterministically generate an idempotency key
    from business-identifying fields.
    """

    canonical={
        "product_name":payload.get("product_name"),
        "store":payload.get("store"),
        "purchase_date": str(payload.get("purchase_date")),
        "price_paid": payload.get("price_paid"),
        "normalized_reason": payload.get("normalized_reason"),
    }
    encoded=json.dumps(canonical,sort_keys=True).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()
