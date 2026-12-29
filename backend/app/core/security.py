import hashlib
import hmac
import secrets

from app.core.config import get_settings


def generate_room_code() -> str:
    """Generate a 6-digit numeric room code."""
    return f'{secrets.randbelow(900000) + 100000}'


def generate_session_token() -> str:
    """Generate a cryptographically random URL-safe session or host token."""
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> str:
    """Hash a token with the app secret key for safe DB storage."""
    secret = get_settings().SECRET_KEY.encode('utf-8')
    return hmac.new(secret, token.encode('utf-8'), hashlib.sha256).hexdigest()


def verify_token(raw_token: str, expected_hash: str) -> bool:
    """Constant-time verification against a stored token hash."""
    if not raw_token or not expected_hash:
        return False
    return hmac.compare_digest(hash_token(raw_token), expected_hash)
