def classify_intent(prompt: str) -> str:
    """
    Lightweight intent classifier.
    Can be replaced by an LLM later.
    """
    text = prompt.lower()

    if "return" in text or "refund" in text:
        return "write"

    if "forecast" in text or "predict" in text:
        return "forecast"

    return "read"
