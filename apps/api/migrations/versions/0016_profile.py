"""Profile, weight and fitness history

Revision ID: 0016_profile
Revises: 0015_auth_otp
Create Date: 2026-12-02
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0016_profile"
down_revision: str | None = "0015_auth_otp"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "user_profile",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nickname", sa.String(length=128), nullable=True),
        sa.Column("height_cm", sa.Float(), nullable=True),
        sa.Column("birth_date", sa.Date(), nullable=True),
        sa.Column("gender", sa.String(length=32), nullable=True),
        sa.Column(
            "timezone",
            sa.String(length=64),
            nullable=False,
            server_default="America/Guayaquil",
        ),
        sa.Column(
            "units", sa.String(length=16), nullable=False, server_default="metric"
        ),
        sa.Column("max_hr", sa.Integer(), nullable=True),
        sa.Column("resting_hr", sa.Integer(), nullable=True),
        sa.Column("hr_zones", sa.JSON(), nullable=True),
        sa.Column("preferences", sa.JSON(), nullable=True),
        sa.Column("onboarding_completed_at", sa.DateTime(timezone=True), nullable=True),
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
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "body_measurements",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("measured_on", sa.Date(), nullable=False),
        sa.Column("weight_kg", sa.Float(), nullable=False),
        sa.Column("body_fat_pct", sa.Float(), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_body_measurements_measured_on",
        "body_measurements",
        ["measured_on"],
    )
    op.create_table(
        "fitness_snapshots",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("captured_on", sa.Date(), nullable=False),
        sa.Column("vo2max", sa.Float(), nullable=True),
        sa.Column("running_level", sa.Integer(), nullable=True),
        sa.Column("threshold_pace_seconds_per_km", sa.Integer(), nullable=True),
        sa.Column("predictions", sa.JSON(), nullable=True),
        sa.Column(
            "source", sa.String(length=32), nullable=False, server_default="coros"
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_fitness_snapshots_captured_on",
        "fitness_snapshots",
        ["captured_on"],
    )


def downgrade() -> None:
    op.drop_index("ix_fitness_snapshots_captured_on", table_name="fitness_snapshots")
    op.drop_table("fitness_snapshots")
    op.drop_index("ix_body_measurements_measured_on", table_name="body_measurements")
    op.drop_table("body_measurements")
    op.drop_table("user_profile")
