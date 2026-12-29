"""Persist manual links from planned sessions to activities.

Revision ID: 0023_session_activity_link
Revises: 0022_workout_suggestion
Create Date: 2026-12-28
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0023_session_activity_link"
down_revision: str | None = "0022_workout_suggestion"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "scheduled_workouts",
        sa.Column("activity_id", sa.Integer(), nullable=True),
    )
    op.add_column(
        "scheduled_workouts",
        sa.Column("activity_link_mode", sa.String(length=16), nullable=True),
    )
    op.create_foreign_key(
        "fk_scheduled_workouts_activity_id_activities",
        "scheduled_workouts",
        "activities",
        ["activity_id"],
        ["id"],
        ondelete="SET NULL",
    )
    op.create_index(
        "ix_scheduled_workouts_activity_id",
        "scheduled_workouts",
        ["activity_id"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index(
        "ix_scheduled_workouts_activity_id", table_name="scheduled_workouts"
    )
    op.drop_constraint(
        "fk_scheduled_workouts_activity_id_activities",
        "scheduled_workouts",
        type_="foreignkey",
    )
    op.drop_column("scheduled_workouts", "activity_link_mode")
    op.drop_column("scheduled_workouts", "activity_id")
