import logging
from datetime import UTC, datetime, timedelta
from typing import Any

from cryptography.fernet import Fernet
from jose import jwt

from app.core.config import settings

logger = logging.getLogger(__name__)

try:
    fernet = Fernet(settings.FERNET_KEY.encode("utf-8"))
except Exception as e:
    logger.critical(f"Invalid FERNET_KEY, cannot initialize encryption: {e}")
    fernet = None


def encrypt_token(token: str) -> str:
    if not fernet:
        raise RuntimeError("Fernet encryption is not initialized. Check FERNET_KEY.")
    return fernet.encrypt(token.encode("utf-8")).decode("utf-8")


def decrypt_token(encrypted_token: str) -> str:
    if not fernet:
        raise RuntimeError("Fernet encryption is not initialized. Check FERNET_KEY.")
    return fernet.decrypt(encrypted_token.encode("utf-8")).decode("utf-8")


def create_access_token(
    data: dict[str, Any], expires_delta: timedelta | None = None
) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(UTC) + expires_delta
    else:
        expire = datetime.now(UTC) + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
    to_encode["exp"] = expire

    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
