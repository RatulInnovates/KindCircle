"""Seed roles and sample users. Safe to run twice.

Needs DATABASE_URL and SEED_PASSWORD (the password every sample account gets).
Roles are linked to users once KC-22 adds the user_roles table.
"""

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
    password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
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
    print(f"Seeded {len(ROLES)} roles and {len(USERS)} users.")


if __name__ == "__main__":
    main()
