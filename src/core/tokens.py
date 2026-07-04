import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any

import jwt

from src.core.config import settings


def create_access_token(
    user_id: int,
    expire_minutes: int = settings.jwt.access_token_expire_minutes,
    expected_type: str = "access",
    issuer: str = settings.app_name,
) -> str:
    now = datetime.now(tz=timezone.utc)
    expire_delta = timedelta(minutes=expire_minutes)
    payload = {
        "sub": str(user_id),
        "type": expected_type,
        "iat": now,
        "exp": now + expire_delta,
        "iss": issuer,
    }
    return jwt.encode(
        payload,
        key=settings.jwt.secret_key,
        algorithm=settings.jwt.algorithm,
    )


def create_refresh_token() -> str:
    return secrets.token_urlsafe(48)


def hash_refresh_token(refresh_token: str) -> str:
    return hashlib.sha256(refresh_token.encode("utf-8")).hexdigest()


def get_refresh_token_ttl_seconds(
    refresh_token_expire_days: int = settings.jwt.refresh_token_expire_days,
) -> int:
    now = datetime.now(tz=timezone.utc)
    expire_delta = timedelta(days=refresh_token_expire_days)
    expired_at = now + expire_delta
    refresh_token_ttl_seconds = int(expired_at.timestamp())
    return refresh_token_ttl_seconds


def decode_access_token(
    access_token: str,
    expected_type: str = "access",
) -> dict[str, Any]:
    payload = jwt.decode(
        access_token,
        key=settings.jwt.secret_key,
        algorithms=[settings.jwt.algorithm],
    )
    if payload.get("type") != expected_type:
        raise jwt.InvalidTokenError("Invalid token type")
    return payload
