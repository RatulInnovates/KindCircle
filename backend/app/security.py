import base64
import hashlib
import time
from collections import defaultdict, deque
from datetime import UTC, datetime, timedelta

import bcrypt
import jwt
from fastapi import HTTPException, Request

from app.config import settings

ACCESS_SECONDS = 15 * 60
REFRESH_DAYS = 7


def _prehash(password: str) -> bytes:
    # bcrypt only reads 72 bytes, and the contract allows 128-character passwords.
    return base64.b64encode(hashlib.sha256(password.encode()).digest())


def hash_password(password: str) -> str:
    return bcrypt.hashpw(_prehash(password), bcrypt.gensalt()).decode()


def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(_prehash(password), password_hash.encode())


def _secret() -> str:
    if len(settings.jwt_secret) < 32:
        raise RuntimeError("Set JWT_SECRET to a random string of at least 32 characters.")
    return settings.jwt_secret


def create_access_token(user_id: int) -> str:
    expires = datetime.now(UTC) + timedelta(seconds=ACCESS_SECONDS)
    return jwt.encode({"sub": str(user_id), "exp": expires}, _secret(), algorithm="HS256")


def read_access_token(token: str) -> int | None:
    try:
        return int(jwt.decode(token, _secret(), algorithms=["HS256"])["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        return None


def token_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


# shortcut: counts live in this process's memory, move to a shared store if the API runs twice
_hits: dict[tuple[str, str], deque] = defaultdict(deque)


def rate_limit(per_minute: int):
    def check(request: Request):
        key = (request.client.host if request.client else "?", request.url.path)
        now, hits = time.monotonic(), _hits[key]
        while hits and now - hits[0] > 60:
            hits.popleft()
        if len(hits) >= per_minute:
            message = "Too many attempts. Try again in a minute."
            raise HTTPException(429, message, {"Retry-After": "60"})
        hits.append(now)

    return check


def reset_rate_limits() -> None:
    _hits.clear()
