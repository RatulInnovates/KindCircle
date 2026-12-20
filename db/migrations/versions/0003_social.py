"""media, posts, comments, votes, reports (KC-27)

Revision ID: 0003
"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import mysql

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None

BIGINT = mysql.BIGINT(unsigned=True)
OPTS = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}
NOW = sa.text("CURRENT_TIMESTAMP")


def pk():
    return sa.Column("id", BIGINT, primary_key=True, autoincrement=True)


def fk(name, target, nullable=False, **kw):
    return sa.Column(name, BIGINT, sa.ForeignKey(target, **kw), nullable=nullable)


def stamp(name="created_at"):
    return sa.Column(name, sa.DateTime, nullable=False, server_default=NOW)


def enum(name, *values):
    return sa.Column(name, sa.Enum(*values), nullable=False, server_default=values[0])


def upgrade() -> None:
    op.create_table(
        "media",
        pk(),
        fk("owner_id", "users.id"),
        sa.Column("kind", sa.Enum("image", "video", "document"), nullable=False),
        sa.Column("mime_type", sa.String(50), nullable=False),
        sa.Column("size_bytes", sa.Integer, nullable=False),
        sa.Column("storage_key", sa.String(100), nullable=False, unique=True),
        stamp(),
        **OPTS,
    )
    op.create_foreign_key("fk_profiles_avatar", "profiles", "media", ["avatar_media_id"], ["id"])
    op.create_table(
        "posts",
        pk(),
        fk("author_id", "users.id"),
        sa.Column("body", sa.Text, nullable=False),
        enum("status", "active", "hidden", "removed"),
        sa.Column("score", sa.Integer, nullable=False, server_default=sa.text("0")),
        sa.Column("comment_count", sa.Integer, nullable=False, server_default=sa.text("0")),
        stamp(),
        stamp("updated_at"),
        **OPTS,
    )
    op.create_index("ix_posts_feed", "posts", ["status", "created_at"])
    op.create_table(
        "post_media",
        sa.Column("post_id", BIGINT, sa.ForeignKey("posts.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("media_id", BIGINT, sa.ForeignKey("media.id"), primary_key=True),
        sa.Column("position", mysql.TINYINT, nullable=False),
        **OPTS,
    )
    op.create_table(
        "comments",
        pk(),
        fk("post_id", "posts.id", ondelete="CASCADE"),
        fk("author_id", "users.id"),
        fk("parent_id", "comments.id", nullable=True),
        sa.Column("body", sa.Text, nullable=False),
        enum("status", "active", "hidden", "removed"),
        stamp(),
        stamp("updated_at"),
        **OPTS,
    )
    op.create_index("ix_comments_post", "comments", ["post_id", "created_at"])
    op.create_table(
        "votes",
        pk(),
        fk("user_id", "users.id"),
        fk("post_id", "posts.id", ondelete="CASCADE"),
        sa.Column("value", mysql.TINYINT, nullable=False),
        stamp(),
        sa.UniqueConstraint("user_id", "post_id", name="uq_votes_user_post"),
        **OPTS,
    )
    op.create_table(
        "reports",
        pk(),
        fk("reporter_id", "users.id"),
        sa.Column("target_type", sa.Enum("post", "comment", "user"), nullable=False),
        sa.Column("target_id", BIGINT, nullable=False),
        sa.Column(
            "reason",
            sa.Enum("spam", "harassment", "misinformation", "violence", "other"),
            nullable=False,
        ),
        sa.Column("details", sa.String(500)),
        enum("status", "open", "actioned", "dismissed"),
        fk("reviewed_by", "users.id", nullable=True),
        sa.Column("reviewed_at", sa.DateTime),
        stamp(),
        sa.UniqueConstraint("reporter_id", "target_type", "target_id", name="uq_reports_once"),
        **OPTS,
    )
    op.create_index("ix_reports_queue", "reports", ["status", "created_at"])
    op.create_index("ix_reports_target", "reports", ["target_type", "target_id"])


def downgrade() -> None:
    for table in ("reports", "votes", "comments", "post_media", "posts"):
        op.drop_table(table)
    op.drop_constraint("fk_profiles_avatar", "profiles", type_="foreignkey")
    op.drop_table("media")
