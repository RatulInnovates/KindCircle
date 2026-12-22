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

# (author, blood group, district) for the sample donors, then sample posts and comments.
DONORS = [(1, "O+", "Dhaka"), (2, "A+", "Chattogram"), (3, "B+", "Sylhet"), (4, "AB-", "Khulna")]
POSTS = [
    (1, "Our neighbourhood drain-cleaning drive is on Saturday at 8 am. Gloves and bags are provided."),
    (2, "Reminder: you can donate blood every 3 months. I gave my fifth bag today and it took 20 minutes."),
    (3, "Looking for O+ donors near the Sylhet city hospital this weekend. Please comment if you can help."),
]
COMMENTS = [(3, 0, "I'm O+ and free on Saturday."), (1, 2, "Sharing this with my district group.")]


def seed_community(db) -> None:
    """Sample donors, posts and comments. Each insert checks first, so re-running adds nothing."""
    email = lambda n: f"user{n}@kindcircle.test"
    for n, group, district in DONORS:
        params = {"e": email(n), "g": group, "d": district}
        db.execute(
            text(
                "UPDATE profiles p JOIN users u ON u.id = p.user_id SET p.blood_group = :g,"
                " p.district = :d, p.is_donor_available = 1 WHERE u.email = :e"
            ),
            params,
        )
        db.execute(
            text(
                "INSERT IGNORE INTO user_roles (user_id, role_id) SELECT u.id, r.id"
                " FROM users u, roles r WHERE u.email = :e AND r.name = 'donor'"
            ),
            params,
        )
    for n, body in POSTS:
        db.execute(
            text(
                "INSERT INTO posts (author_id, body) SELECT u.id, :b FROM users u"
                " WHERE u.email = :e AND NOT EXISTS (SELECT 1 FROM posts WHERE body = :b)"
            ),
            {"e": email(n), "b": body},
        )
    for n, post_index, body in COMMENTS:
        db.execute(
            text(
                "INSERT INTO comments (post_id, author_id, body) SELECT p.id, u.id, :b"
                " FROM posts p, users u WHERE p.body = :pb AND u.email = :e"
                " AND NOT EXISTS (SELECT 1 FROM comments WHERE body = :b)"
            ),
            {"e": email(n), "pb": POSTS[post_index][1], "b": body},
        )
    db.execute(
        text(
            "UPDATE posts SET comment_count = (SELECT COUNT(*) FROM comments"
            " WHERE comments.post_id = posts.id AND comments.status = 'active')"
        )
    )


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
        seed_community(db)
    print(f"Seeded {len(ROLES)} roles and {len(USERS)} users.")


if __name__ == "__main__":
    main()
