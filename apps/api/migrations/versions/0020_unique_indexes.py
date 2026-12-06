"""Normalize unique indexes on legacy tables

Revision ID: 0020_unique_indexes
Revises: 0019_workout_foundation
Create Date: 2026-12-05

Four early migrations declared a UNIQUE constraint plus a non-unique index for
the same column, while the models and the rest of the migrations use a single
unique index (`unique=True, index=True`). This migration aligns those tables
without touching the already-applied history.
"""

from __future__ import annotations

from collections.abc import Sequence

from alembic import op

revision: str = "0020_unique_indexes"
down_revision: str | None = "0019_workout_foundation"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# (table, unique constraint, index name, column)
UNIQUE_COLUMNS = (
    ("activity_files", "uq_activity_files_activity", "ix_activity_files_activity_id", "activity_id"),
    ("health_daily", "uq_health_daily_date", "ix_health_daily_date", "date"),
    (
        "scheduled_workouts",
        "uq_scheduled_workouts_external_key",
        "ix_scheduled_workouts_external_key",
        "external_key",
    ),
    (
        "training_plans",
        "uq_training_plans_external_id",
        "ix_training_plans_external_id",
        "external_id",
    ),
)


def upgrade() -> None:
    for table, constraint, index, column in UNIQUE_COLUMNS:
        op.drop_constraint(constraint, table, type_="unique")
        op.drop_index(index, table_name=table)
        op.create_index(index, table, [column], unique=True)


def downgrade() -> None:
    for table, constraint, index, column in reversed(UNIQUE_COLUMNS):
        op.drop_index(index, table_name=table)
        op.create_index(index, table, [column], unique=False)
        op.create_unique_constraint(constraint, table, [column])
