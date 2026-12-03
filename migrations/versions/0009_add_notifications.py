"""Add persistent in-app notifications.

Revision ID: 0009_add_notifications
Revises: 0008_add_classrooms
Create Date: 2026-11-30
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0009_add_notifications"
down_revision: str | None = "0008_add_classrooms"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    bind = op.get_bind()
    insp = sa.inspect(bind)
    if "notifications" not in set(insp.get_table_names()):
        op.create_table(
            "notifications",
            sa.Column("id", sa.String(length=36), primary_key=True),
            sa.Column(
                "recipient_id",
                sa.String(length=36),
                sa.ForeignKey("users.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("type", sa.String(length=50), nullable=False),
            sa.Column("title", sa.String(length=255), nullable=False),
            sa.Column("message", sa.Text(), nullable=False),
            sa.Column("action_url", sa.String(length=500), nullable=True),
            sa.Column("metadata", sa.JSON(), nullable=False),
            sa.Column("is_read", sa.Boolean(), nullable=False, server_default=sa.text("false")),
            sa.Column("read_at", sa.DateTime(), nullable=True),
            sa.Column("created_at", sa.DateTime(), nullable=False),
            sa.Column("expires_at", sa.DateTime(), nullable=True),
        )
        op.create_index("ix_notifications_recipient_id", "notifications", ["recipient_id"])
        op.create_index("ix_notifications_type", "notifications", ["type"])
        op.create_index("ix_notifications_is_read", "notifications", ["is_read"])
        op.create_index("ix_notifications_created_at", "notifications", ["created_at"])
        op.create_index(
            "ix_notifications_recipient_read_created",
            "notifications",
            ["recipient_id", "is_read", "created_at"],
        )


def downgrade() -> None:
    bind = op.get_bind()
    if "notifications" in set(sa.inspect(bind).get_table_names()):
        op.drop_index("ix_notifications_recipient_read_created", table_name="notifications")
        op.drop_index("ix_notifications_created_at", table_name="notifications")
        op.drop_index("ix_notifications_is_read", table_name="notifications")
        op.drop_index("ix_notifications_type", table_name="notifications")
        op.drop_index("ix_notifications_recipient_id", table_name="notifications")
        op.drop_table("notifications")
