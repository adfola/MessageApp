from datetime import datetime, timedelta, timezone
from uuid import uuid4

from jose import ExpiredSignatureError, JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings


pwd_context = CryptContext(
    schemes=["argon2"],
    deprecated="auto",
    argon2__memory_cost=4096,   # 4 MB (was 65536 = 64 MB default, too slow)
    argon2__time_cost=2,        # 2 iterations (was 3)
    argon2__parallelism=1,      # 1 thread for speed on single-core dev machines
)


# ── Password hashing ──────────────────────────────────────────────────────────

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


# ── JWT helpers ───────────────────────────────────────────────────────────────

def create_access_token(subject: str) -> tuple[str, str]:
    """Return (token, jti) so the caller can blacklist it later."""
    jti = str(uuid4())
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.access_token_expire_minutes
    )
    payload = {
        "sub": subject,
        "jti": jti,
        "type": "access",
        "exp": expire,
        "iat": datetime.now(timezone.utc),
    }
    token = jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)
    return token, jti


def create_refresh_token(subject: str, jti: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(
        days=settings.refresh_token_expire_days
    )
    payload = {
        "sub": subject,
        "jti": jti,
        "type": "refresh",
        "exp": expire,
        "iat": datetime.now(timezone.utc),
    }
    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)


def decode_token(token: str) -> dict | None:
    """
    Decode a JWT and return the payload dict.
    Returns None if the token is invalid.
    Raises ExpiredSignatureError if the token is expired (caller decides what to do).
    """
    try:
        return jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.algorithm],
        )
    except ExpiredSignatureError:
        raise
    except JWTError:
        return None


def decode_token_unverified(token: str) -> dict | None:
    """Decode without expiry check — used for logout to extract jti from an expired token."""
    try:
        return jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.algorithm],
            options={"verify_exp": False},
        )
    except JWTError:
        return None


# ── Backend Message Encryption ────────────────────────────────────────────────

import base64
from hashlib import sha256
from cryptography.fernet import Fernet

# Derive a 32-byte key from settings.secret_key to make it compatible with Fernet
_fernet_key = base64.urlsafe_b64encode(sha256(settings.secret_key.encode()).digest())
_fernet = Fernet(_fernet_key)

def encrypt_message_content(text: str) -> str:
    """Encrypt message content on the backend using Fernet AES."""
    if not text:
        return text
    return _fernet.encrypt(text.encode("utf-8")).decode("utf-8")

def decrypt_message_content(token_str: str) -> str:
    """Decrypt message content on the backend. Fallback to raw text if decryption fails."""
    if not token_str:
        return token_str
    try:
        return _fernet.decrypt(token_str.encode("utf-8")).decode("utf-8")
    except Exception:
        # Fallback to returning raw text in case it's an old unencrypted message
        return token_str