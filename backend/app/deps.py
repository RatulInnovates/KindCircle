"""Who is calling, and may they? Every role check happens on the server."""

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import User
from app.security import read_access_token

bearer = HTTPBearer(auto_error=False)


def optional_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> User | None:
    """None for guests. A bad or expired token is an error, so the client knows to refresh."""
    if credentials is None:
        return None
    user_id = read_access_token(credentials.credentials)
    user = db.get(User, user_id) if user_id else None
    if user is None or not user.is_active:
        raise HTTPException(401, "Please log in again.")
    return user


def current_user(user: User | None = Depends(optional_user)) -> User:
    if user is None:
        raise HTTPException(401, "Please log in.")
    return user


def require_roles(*allowed: str):
    def check(user: User = Depends(current_user)) -> User:
        if not set(allowed) & set(user.role_names):
            raise HTTPException(403, "You don't have access to this.")
        return user

    return check
