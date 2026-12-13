"""Workout suggestions and local app sessions

Revision ID: 0022_workout_suggestion
Revises: 0021_session_detail_series
Create Date: 2026-12-13
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0022_workout_suggestion"
down_revision: str | None = "0021_session_detail_series"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "scheduled_workouts",
        sa.Column(
            "origin",
            sa.String(length=16),
            nullable=False,
            server_default="coros",
        ),
    )
    op.create_table(
        "workout_suggestion",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("target_date", sa.Date(), nullable=False),
        sa.Column(
            "status",
            sa.String(length=16),
            nullable=False,
            server_default="pending",
        ),
        sa.Column("sport", sa.String(length=32), nullable=False),
        sa.Column("title", sa.String(length=128), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("rationale", sa.Text(), nullable=False),
        sa.Column("duration_seconds", sa.Integer(), nullable=True),
        sa.Column("intensity", sa.String(length=64), nullable=True),
        sa.Column("phases", sa.JSON(), nullable=True),
        sa.Column(
            "scheduled_workout_id",
            sa.Integer(),
            sa.ForeignKey("scheduled_workouts.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "model_config_id",
            sa.Integer(),
            sa.ForeignKey("ai_model_config.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("provider", sa.String(length=32), nullable=False),
        sa.Column("model", sa.String(length=128), nullable=False),
        sa.Column("prompt", sa.Text(), nullable=False),
        sa.Column("error", sa.Text(), nullable=True),
        sa.Column("input_tokens", sa.Integer(), nullable=True),
        sa.Column("output_tokens", sa.Integer(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column("decided_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index(
        "ix_workout_suggestion_target_date",
        "workout_suggestion",
        ["target_date"],
    )
    op.create_index(
        "ix_workout_suggestion_status",
        "workout_suggestion",
        ["status"],
    )
    op.create_index(
        "ix_workout_suggestion_scheduled_workout_id",
        "workout_suggestion",
        ["scheduled_workout_id"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index(
        "ix_workout_suggestion_scheduled_workout_id",
        table_name="workout_suggestion",
    )
    op.drop_index(
        "ix_workout_suggestion_status", table_name="workout_suggestion"
    )
    op.drop_index(
        "ix_workout_suggestion_target_date", table_name="workout_suggestion"
    )
    op.drop_table("workout_suggestion")
    op.drop_column("scheduled_workouts", "origin")
