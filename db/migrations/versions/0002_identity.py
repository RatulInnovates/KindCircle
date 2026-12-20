"""user_roles, profiles, refresh_tokens (KC-22)

Revision ID: 0002
"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import mysql

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None

BIGINT = mysql.BIGINT(unsigned=True)
OPTS = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}
NOW = sa.text("CURRENT_TIMESTAMP")


def user_fk(**kw):
    return sa.Column("user_id", BIGINT, sa.ForeignKey("users.id", ondelete="CASCADE"), **kw)


def flag(name):
    return sa.Column(name, sa.Boolean, nullable=False, server_default=sa.text("0"))


def upgrade() -> None:
    op.create_table(
        "user_roles",
        user_fk(primary_key=True),
        sa.Column("role_id", mysql.TINYINT(unsigned=True), sa.ForeignKey("roles.id"), primary_key=True),
        sa.Column("granted_at", sa.DateTime, nullable=False, server_default=NOW),
        sa.Column("granted_by", BIGINT, sa.ForeignKey("users.id")),
        **OPTS,
    )
    op.create_index("ix_user_roles_role_id", "user_roles", ["role_id"])
    op.create_table(
        "profiles",
        user_fk(primary_key=True),
        sa.Column("bio", sa.String(500)),
        sa.Column("avatar_media_id", BIGINT),  # foreign key added with the media table
        sa.Column("district", sa.String(50)),
        sa.Column("blood_group", sa.Enum("A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-")),
        flag("is_donor_available"),
        sa.Column("last_donation_date", sa.Date),
        flag("show_phone"),
        flag("location_consent"),
        sa.Column("approx_lat", sa.Numeric(8, 5)),
        sa.Column("approx_lng", sa.Numeric(8, 5)),
        sa.Column("location_expires_at", sa.DateTime),
        sa.Column("impact_score", sa.Integer, nullable=False, server_default=sa.text("0")),
        sa.Column("updated_at", sa.DateTime, nullable=False, server_default=NOW),
        **OPTS,
    )
    op.create_index(
        "ix_profiles_donor_search", "profiles", ["blood_group", "district", "is_donor_available"]
    )
    op.create_table(
        "refresh_tokens",
        sa.Column("id", BIGINT, primary_key=True, autoincrement=True),
        user_fk(nullable=False),
        sa.Column("token_hash", sa.CHAR(64), nullable=False, unique=True),
        sa.Column("expires_at", sa.DateTime, nullable=False),
        sa.Column("revoked_at", sa.DateTime),
        sa.Column("created_at", sa.DateTime, nullable=False, server_default=NOW),
        **OPTS,
    )


def downgrade() -> None:
    op.drop_table("refresh_tokens")
    op.drop_table("profiles")
    op.drop_table("user_roles")
