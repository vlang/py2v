import hashlib
import hashlib

def sha256(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()

print(sha256("abc")[:8])
