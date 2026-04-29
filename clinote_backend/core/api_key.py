import hashlib
import secrets


def hash_api_key(raw_key: str) -> str:
    """Hash an API key using SHA-256."""
    return hashlib.sha256(raw_key.encode()).hexdigest()


def generate_api_key() -> str:
    """Generate a new API key with wq_live_ prefix."""
    return "wq_live_" + secrets.token_hex(24)
