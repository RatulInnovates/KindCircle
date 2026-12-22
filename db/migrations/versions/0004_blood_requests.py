"""blood_requests, blood_responses, request_status_history (KC-36)

Revision ID: 0004
"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import mysql

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None

BIGINT = mysql.BIGINT(unsigned=True)
OPTS = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}
NOW = sa.text("CURRENT_TIMESTAMP")
GROUPS = ("A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-")
STATUSES = ("open", "matched", "in_progress", "completed", "cancelled")


def upgrade() -> None:
    op.create_table(
        "blood_requests",
        sa.Column("id", BIGINT, primary_key=True, autoincrement=True),
        sa.Column("requester_id", BIGINT, sa.ForeignKey("users.id"), nullable=False),
        sa.Column("patient_initials", sa.String(10)),
        sa.Column("blood_group", sa.Enum(*GROUPS), nullable=False),
        sa.Column("units_needed", mysql.TINYINT(unsigned=True), nullable=False),
        sa.Column("urgency", sa.Enum("normal", "urgent", "critical"), nullable=False),
        sa.Column("hospital_name", sa.String(150), nullable=False),
        sa.Column("address_text", sa.String(255), nullable=False),
        sa.Column("district", sa.String(50), nullable=False),
        sa.Column("approx_lat", sa.Numeric(8, 5)),
        sa.Column("approx_lng", sa.Numeric(8, 5)),
        sa.Column("contact_phone", sa.String(20), nullable=False),
        sa.Column("needed_by", sa.DateTime, nullable=False),
        sa.Column("status", sa.Enum(*STATUSES), nullable=False, server_default="open"),
        sa.Column("created_at", sa.DateTime, nullable=False, server_default=NOW),
        sa.Column("updated_at", sa.DateTime, nullable=False, server_default=NOW),
        **OPTS,
    )
    op.create_index("ix_blood_requests_search", "blood_requests", ["status", "blood_group", "district"])
    op.create_index("ix_blood_requests_queue", "blood_requests", ["status", "urgency", "needed_by"])
    op.create_table(
        "blood_responses",
        sa.Column("id", BIGINT, primary_key=True, autoincrement=True),
        sa.Column("request_id", BIGINT, sa.ForeignKey("blood_requests.id", ondelete="CASCADE"), nullable=False),
        sa.Column("donor_id", BIGINT, sa.ForeignKey("users.id"), nullable=False),
        sa.Column("message", sa.String(255)),
        sa.Column(
            "status",
            sa.Enum("pending", "accepted", "declined", "withdrawn"),
            nullable=False,
            server_default="pending",
        ),
        sa.Column("created_at", sa.DateTime, nullable=False, server_default=NOW),
        sa.Column("updated_at", sa.DateTime, nullable=False, server_default=NOW),
        sa.UniqueConstraint("request_id", "donor_id", name="uq_blood_responses_once"),
        **OPTS,
    )
    op.create_index("ix_blood_responses_donor", "blood_responses", ["donor_id", "status"])
    op.create_table(
        "request_status_history",
        sa.Column("id", BIGINT, primary_key=True, autoincrement=True),
        sa.Column("request_id", BIGINT, sa.ForeignKey("blood_requests.id", ondelete="CASCADE"), nullable=False),
        sa.Column("from_status", sa.Enum(*STATUSES)),
        sa.Column("to_status", sa.Enum(*STATUSES), nullable=False),
        sa.Column("changed_by", BIGINT, sa.ForeignKey("users.id"), nullable=False),
        sa.Column("note", sa.String(255)),
        sa.Column("created_at", sa.DateTime, nullable=False, server_default=NOW),
        **OPTS,
    )
    op.create_index("ix_status_history_request", "request_status_history", ["request_id", "created_at"])


def downgrade() -> None:
    for table in ("request_status_history", "blood_responses", "blood_requests"):
        op.drop_table(table)
