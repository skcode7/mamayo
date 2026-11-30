"""health sync tables

Revision ID: 0003_health_sync
Revises: 0002_activity_sync
Create Date: 2026-11-30
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0003_health_sync"
down_revision: str | None = "0002_activity_sync"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "health_daily",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        *[
            sa.Column(name, sa.Integer(), nullable=True)
            for name in (
                "steps",
                "calories",
                "exercise_minutes",
                "floors",
                "stress_avg",
                "sleep_total_minutes",
                "sleep_deep_minutes",
                "sleep_light_minutes",
                "sleep_rem_minutes",
                "sleep_awake_minutes",
                "sleep_deep_pct",
                "sleep_light_pct",
                "sleep_rem_pct",
                "sleep_awake_pct",
                "sleep_score",
                "naps_minutes",
                "sleep_hr_avg",
                "sleep_hr_min",
                "sleep_hr_max",
                "hrv_avg_ms",
                "hrv_baseline_ms",
                "hrv_normal_min_ms",
                "hrv_normal_max_ms",
                "resting_hr",
                "avg_hr",
                "min_hr",
                "max_hr",
                "recovery_pct",
                "recovery_eta_minutes",
            )
        ],
        sa.Column("hrv_status", sa.String(length=64), nullable=True),
        sa.Column("recovery_level", sa.String(length=64), nullable=True),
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
        sa.UniqueConstraint("date", name="uq_health_daily_date"),
    )
    op.create_index("ix_health_daily_date", "health_daily", ["date"])

    op.create_table(
        "health_timeseries",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("metric", sa.String(length=64), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.Column("raw_payload_id", sa.Integer(), nullable=True),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["raw_payload_id"], ["coros_raw_payload.id"], ondelete="SET NULL"
        ),
        sa.UniqueConstraint("date", "metric", name="uq_health_date_metric"),
    )
    op.create_index("ix_health_timeseries_date", "health_timeseries", ["date"])


def downgrade() -> None:
    op.drop_index("ix_health_timeseries_date", table_name="health_timeseries")
    op.drop_table("health_timeseries")
    op.drop_index("ix_health_daily_date", table_name="health_daily")
    op.drop_table("health_daily")
