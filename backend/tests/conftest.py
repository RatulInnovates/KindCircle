"""Tests run on SQLite by default. CI points TEST_DATABASE_URL at a migrated MySQL."""

import os
import tempfile

URL = os.environ.get("TEST_DATABASE_URL")
TMP = tempfile.mkdtemp()
os.environ["DATABASE_URL"] = URL or f"sqlite:///{TMP}/test.db"
os.environ["JWT_SECRET"] = "test-secret-that-is-long-enough-for-hs256"
os.environ["UPLOAD_DIR"] = f"{TMP}/uploads"

import uuid  # noqa: E402

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import select  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from app.db import engine  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Base, Role, User  # noqa: E402
from app.security import reset_rate_limits  # noqa: E402

if not URL:
    Base.metadata.create_all(engine)
with Session(engine) as db:
    have = set(db.scalars(select(Role.name)))
    names = ("user", "requester", "donor", "moderator", "admin")
    db.add_all(Role(name=n) for n in names if n not in have)
    db.commit()


@pytest.fixture
def client():
    reset_rate_limits()
    return TestClient(app)


@pytest.fixture
def make_user(client):
    def make(*extra_roles):
        reset_rate_limits()
        email = f"{uuid.uuid4().hex[:12]}@example.com"
        body = {"full_name": "Test Person", "email": email, "password": "passw0rd!"}
        response = client.post("/api/v1/auth/register", json=body)
        assert response.status_code == 201, response.text
        if extra_roles:
            with Session(engine) as db:
                user = db.scalar(select(User).where(User.email == email))
                user.roles += db.scalars(select(Role).where(Role.name.in_(extra_roles))).all()
                db.commit()
        tokens = response.json()
        return {"Authorization": f"Bearer {tokens['access_token']}"}, email, tokens

    return make
