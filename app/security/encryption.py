import os
from cryptography.fernet import Fernet

KEY = os.environ.get("ENCRYPTION_KEY")

if not KEY:
    raise RuntimeError(
        "ENCRYPTION_KEY is not set. "
        "Please configure it via environment variables."
    )

fernet = Fernet(KEY.encode())

def encrypt(value: str) -> str:
    return fernet.encrypt(value.encode()).decode()

def decrypt(value: str) -> str:
    return fernet.decrypt(value.encode()).decode()
