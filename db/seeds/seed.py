"""Seed roles, sample users, their roles and empty profiles. Safe to run twice.

Needs DATABASE_URL and SEED_PASSWORD (the password every sample account gets).
"""

import base64
import hashlib
import os
import sys

import bcrypt
from sqlalchemy import create_engine, text

ROLES = ["user", "requester", "donor", "moderator", "admin"]
USERS = [("admin@kindcircle.test", "Admin"), ("moderator@kindcircle.test", "Moderator")] + [
    (f"user{n}@kindcircle.test", f"Sample User {n}") for n in range(1, 11)
]


def main() -> None:
    url, password = os.environ.get("DATABASE_URL"), os.environ.get("SEED_PASSWORD", "")
    if not url or len(password) < 8:
        sys.exit("Set DATABASE_URL and SEED_PASSWORD (at least 8 characters).")
    # Same scheme as backend/app/security.py: SHA-256 first, because bcrypt stops at 72 bytes.
    digest = base64.b64encode(hashlib.sha256(password.encode()).digest())
    password_hash = bcrypt.hashpw(digest, bcrypt.gensalt()).decode()
    with create_engine(url).begin() as db:
        for name in ROLES:
            db.execute(text("INSERT IGNORE INTO roles (name) VALUES (:name)"), {"name": name})
        for email, full_name in USERS:
            db.execute(
                text(
                    "INSERT IGNORE INTO users (email, full_name, password_hash)"
                    " VALUES (:email, :full_name, :hash)"
                ),
                {"email": email, "full_name": full_name, "hash": password_hash},
            )
            name = email.split("@")[0]
            for role in ["user", name] if name in ("admin", "moderator") else ["user"]:
                db.execute(
                    text(
                        "INSERT IGNORE INTO user_roles (user_id, role_id) SELECT u.id, r.id"
                        " FROM users u, roles r WHERE u.email = :email AND r.name = :role"
                    ),
                    {"email": email, "role": role},
                )
            db.execute(
                text("INSERT IGNORE INTO profiles (user_id) SELECT id FROM users WHERE email = :e"),
                {"e": email},
            )
    print(f"Seeded {len(ROLES)} roles and {len(USERS)} users.")


if __name__ == "__main__":
    main()
