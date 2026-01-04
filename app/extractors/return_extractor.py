import re
from datetime import datetime, timedelta

PRODUCT_KEYWORDS = ["apple tv", "iphone", "ipad", "macbook"]
STORE_PATTERNS = ["apple store", "taipei 101"]

def extract_return_fields(prompt: str) -> dict:
    text = prompt.lower()
    extracted = {}

    # Product
    for p in PRODUCT_KEYWORDS:
        if p in text:
            extracted["product_name"] = p.title()

    # Store
    for s in STORE_PATTERNS:
        if s in text:
            extracted["store_name"] = s.title()

    # Reason
    if "not working" in text or "broken" in text:
        extracted["raw_reason"] = prompt
        extracted["normalized_reason"] = "hardware_failure"

    # Date
    if "last week" in text:
        extracted["date"] = datetime.utcnow() - timedelta(days=7)

    # Cost (e.g. 3000 NTD)
    price_match = re.search(r"(\d{3,6})\s*(ntd|usd|inr)?", text)
    if price_match:
        extracted["cost"] = int(price_match.group(1))

    return extracted
