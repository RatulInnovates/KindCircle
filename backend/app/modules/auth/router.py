import re
import secrets
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, EmailStr, Field, field_validator
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import current_user
from app.models import Profile, RefreshToken, Role, User, utcnow
from app.schemas import me
from app.security import (
    ACCESS_SECONDS,
    REFRESH_DAYS,
    create_access_token,
    hash_password,
    rate_limit,
    token_hash,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["auth"])


class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

    @field_validator("password")
    @classmethod
    def has_letter_and_digit(cls, value: str) -> str:
        if not (re.search(r"[A-Za-z]", value) and re.search(r"\d", value)):
            raise ValueError("Use at least one letter and one number.")
        return value


class LoginRequest(BaseModel):
    email: str
    password: str = Field(max_length=128)


class RefreshRequest(BaseModel):
    refresh_token: str


def token_pair(db: Session, user: User) -> dict:
    refresh = secrets.token_urlsafe(48)
    db.add(
        RefreshToken(
            user_id=user.id,
            token_hash=token_hash(refresh),
            expires_at=utcnow() + timedelta(days=REFRESH_DAYS),
        )
    )
    db.commit()
    return {
        "access_token": create_access_token(user.id),
        "refresh_token": refresh,
        "token_type": "bearer",
        "expires_in": ACCESS_SECONDS,
    }


@router.post("/register", status_code=201, dependencies=[Depends(rate_limit(10))])
def register(body: RegisterRequest, db: Session = Depends(get_db)):
    role = db.scalar(select(Role).where(Role.name == "user"))
    if role is None:
        raise RuntimeError("The roles table is empty. Run db/seeds/seed.py.")
    user = User(
        email=body.email.lower(),
        full_name=body.full_name.strip(),
        password_hash=hash_password(body.password),
        roles=[role],
        profile=Profile(),
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "An account with this email already exists.") from None
    return token_pair(db, user)


@router.post("/login", dependencies=[Depends(rate_limit(10))])
def login(body: LoginRequest, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == body.email.strip().lower()))
    if user is None or not user.is_active or not verify_password(body.password, user.password_hash):
        raise HTTPException(401, "Email or password is wrong.")
    user.last_login_at = utcnow()
    return token_pair(db, user)


@router.post("/refresh")
def refresh(body: RefreshRequest, db: Session = Depends(get_db)):
    # One UPDATE, so two requests can't both use the same token.
    hashed = token_hash(body.refresh_token)
    used = db.execute(
        update(RefreshToken)
        .where(
            RefreshToken.token_hash == hashed,
            RefreshToken.revoked_at.is_(None),
            RefreshToken.expires_at > utcnow(),
        )
        .values(revoked_at=utcnow())
    )
    if used.rowcount != 1:
        raise HTTPException(401, "Please log in again.")
    row = db.scalar(select(RefreshToken).where(RefreshToken.token_hash == hashed))
    user = db.get(User, row.user_id)
    if not user.is_active:
        db.commit()
        raise HTTPException(401, "Please log in again.")
    return token_pair(db, user)


@router.post("/logout", status_code=204)
def logout(body: RefreshRequest, user: User = Depends(current_user), db: Session = Depends(get_db)):
    db.execute(
        update(RefreshToken)
        .where(
            RefreshToken.token_hash == token_hash(body.refresh_token),
            RefreshToken.user_id == user.id,
        )
        .values(revoked_at=utcnow())
    )
    db.commit()
    return Response(status_code=204)


@router.get("/me")
def get_me(user: User = Depends(current_user)):
    return me(user)
