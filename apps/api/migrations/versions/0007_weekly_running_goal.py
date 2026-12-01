"""weekly running goal

Revision ID: 0007_weekly_running_goal
Revises: 0006_changelog_watch
Create Date: 2026-12-01
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0007_weekly_running_goal"
down_revision: str | None = "0006_changelog_watch"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "weekly_running_goal",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("effective_from", sa.Date(), nullable=False),
        sa.Column("target_distance_meters", sa.Integer(), nullable=False),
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
        sa.CheckConstraint(
            "target_distance_meters > 0",
            name="ck_weekly_running_goal_target_positive",
        ),
        sa.UniqueConstraint(
            "effective_from", name="uq_weekly_running_goal_effective_from"
        ),
    )


def downgrade() -> None:
    op.drop_table("weekly_running_goal")
