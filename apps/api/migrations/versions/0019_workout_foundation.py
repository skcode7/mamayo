"""Workout foundation: training preferences and planned workout structure

Revision ID: 0019_workout_foundation
Revises: 0018_analysis_inputs
Create Date: 2026-12-05
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0019_workout_foundation"
down_revision: str | None = "0018_analysis_inputs"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "user_profile",
        sa.Column("training_preferences", sa.JSON(), nullable=True),
    )
    op.add_column(
        "scheduled_workouts",
        sa.Column("structure", sa.JSON(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("scheduled_workouts", "structure")
    op.drop_column("user_profile", "training_preferences")
