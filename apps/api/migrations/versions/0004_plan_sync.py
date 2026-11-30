"""training plans and schedule

Revision ID: 0004_plan_sync
Revises: 0003_health_sync
Create Date: 2026-11-30
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0004_plan_sync"
down_revision: str | None = "0003_health_sync"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "training_plans",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("external_id", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("status", sa.String(length=64), nullable=True),
        sa.Column("plan_type", sa.String(length=64), nullable=True),
        sa.Column("record_role", sa.String(length=32), nullable=True),
        sa.Column("editable", sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column("overview", sa.String(length=128), nullable=True),
        sa.Column("start_date", sa.Date(), nullable=True),
        sa.Column("end_date", sa.Date(), nullable=True),
        sa.Column("weeks", sa.Integer(), nullable=True),
        sa.Column("frequency", sa.Float(), nullable=True),
        sa.Column("score", sa.Float(), nullable=True),
        sa.Column("days_count", sa.Integer(), server_default="0", nullable=False),
        sa.Column("workouts_count", sa.Integer(), server_default="0", nullable=False),
        sa.Column("rest_days", sa.Integer(), server_default="0", nullable=False),
        sa.Column("raw_payload_id", sa.Integer(), nullable=True),
        sa.Column("detail_raw_payload_id", sa.Integer(), nullable=True),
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
            ["raw_payload_id"], ["coros_raw_payload.id"], ondelete="SET NULL"
        ),
        sa.ForeignKeyConstraint(
            ["detail_raw_payload_id"], ["coros_raw_payload.id"], ondelete="SET NULL"
        ),
        sa.UniqueConstraint("external_id", name="uq_training_plans_external_id"),
    )
    op.create_index("ix_training_plans_external_id", "training_plans", ["external_id"])

    op.create_table(
        "scheduled_workouts",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("external_key", sa.String(length=255), nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("plan_external_id", sa.String(length=64), nullable=True),
        sa.Column("id_in_plan", sa.Integer(), nullable=True),
        sa.Column("sport_type", sa.Integer(), nullable=True),
        sa.Column("status", sa.String(length=64), nullable=True),
        sa.Column("score", sa.Float(), nullable=True),
        sa.Column("estimated_seconds", sa.Integer(), nullable=True),
        sa.Column("raw_payload_id", sa.Integer(), nullable=True),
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
            ["raw_payload_id"], ["coros_raw_payload.id"], ondelete="SET NULL"
        ),
        sa.UniqueConstraint("external_key", name="uq_scheduled_workouts_external_key"),
    )
    op.create_index("ix_scheduled_workouts_external_key", "scheduled_workouts", ["external_key"])
    op.create_index("ix_scheduled_workouts_date", "scheduled_workouts", ["date"])


def downgrade() -> None:
    op.drop_index("ix_scheduled_workouts_date", table_name="scheduled_workouts")
    op.drop_index(
        "ix_scheduled_workouts_external_key", table_name="scheduled_workouts"
    )
    op.drop_table("scheduled_workouts")
    op.drop_index("ix_training_plans_external_id", table_name="training_plans")
    op.drop_table("training_plans")
