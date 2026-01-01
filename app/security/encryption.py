from cryptography.fernet import Fernet
import os
KEY=os.environ.get("ENCRYPTION_KEY")

fernet=Fernet(KEY)

def encrypt(value: str) -> str:
    return fernet.encrypt(value.encode()).decode()
def decrypt(value: str) -> str:
    return fernet.decrypt(value.encode()).decode()