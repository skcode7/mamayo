"""competitions

Revision ID: 0005_competitions
Revises: 0004_plan_sync
Create Date: 2026-11-30
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0005_competitions"
down_revision: str | None = "0004_plan_sync"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "competitions",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("normalized_name", sa.String(length=255), nullable=False),
        sa.Column("discipline", sa.String(length=64), nullable=True),
        sa.Column("distance_meters", sa.Integer(), nullable=True),
        sa.Column("official_time_seconds", sa.Integer(), nullable=True),
        sa.Column("pace_seconds_per_km", sa.Integer(), nullable=True),
        sa.Column("overall_position", sa.Integer(), nullable=True),
        sa.Column("category_position", sa.Integer(), nullable=True),
        sa.Column("category", sa.String(length=64), nullable=True),
        sa.Column("location", sa.String(length=255), nullable=True),
        sa.Column("event_url", sa.String(length=512), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("activity_id", sa.Integer(), nullable=True),
        sa.Column("source", sa.String(length=32), server_default="manual", nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["activity_id"], ["activities.id"], ondelete="SET NULL"
        ),
        sa.UniqueConstraint(
            "date", "normalized_name", "distance_meters", name="uq_competition_identity"
        ),
    )
    op.create_index("ix_competitions_date", "competitions", ["date"])
    op.create_index(
        "ix_competitions_normalized_name", "competitions", ["normalized_name"]
    )


def downgrade() -> None:
    op.drop_index("ix_competitions_normalized_name", table_name="competitions")
    op.drop_index("ix_competitions_date", table_name="competitions")
    op.drop_table("competitions")
