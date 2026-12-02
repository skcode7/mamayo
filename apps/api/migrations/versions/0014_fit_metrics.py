"""FIT metrics and COROS activity detail

Revision ID: 0014_fit_metrics
Revises: 0013_ai_use_types
Create Date: 2026-12-02
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0014_fit_metrics"
down_revision: str | None = "0013_ai_use_types"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "activities",
        sa.Column("coros_detail", sa.JSON(), nullable=True),
    )
    op.create_table(
        "activity_fit_metrics",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("activity_id", sa.Integer(), nullable=False),
        sa.Column(
            "status", sa.String(length=16), nullable=False, server_default="parsed"
        ),
        sa.Column(
            "parser_version", sa.Integer(), nullable=False, server_default="1"
        ),
        sa.Column("summary", sa.JSON(), nullable=True),
        sa.Column("laps", sa.JSON(), nullable=True),
        sa.Column("sets", sa.JSON(), nullable=True),
        sa.Column("splits", sa.JSON(), nullable=True),
        sa.Column("structure", sa.JSON(), nullable=True),
        sa.Column("error", sa.Text(), nullable=True),
        sa.Column("parsed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.ForeignKeyConstraint(
            ["activity_id"], ["activities.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_activity_fit_metrics_activity_id",
        "activity_fit_metrics",
        ["activity_id"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index(
        "ix_activity_fit_metrics_activity_id",
        table_name="activity_fit_metrics",
    )
    op.drop_table("activity_fit_metrics")
    op.drop_column("activities", "coros_detail")
