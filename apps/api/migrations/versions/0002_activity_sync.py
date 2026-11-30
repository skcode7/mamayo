"""activity sync tables

Revision ID: 0002_activity_sync
Revises: 0001_initial
Create Date: 2026-11-29
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0002_activity_sync"
down_revision: str | None = "0001_initial"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "sync_runs",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("scope", sa.String(length=32), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("days", sa.Integer(), nullable=False),
        sa.Column(
            "started_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("found", sa.Integer(), nullable=False),
        sa.Column("created", sa.Integer(), nullable=False),
        sa.Column("updated", sa.Integer(), nullable=False),
        sa.Column("skipped", sa.Integer(), nullable=False),
        sa.Column("files_downloaded", sa.Integer(), nullable=False),
        sa.Column("files_skipped", sa.Integer(), nullable=False),
        sa.Column("files_failed", sa.Integer(), nullable=False),
        sa.Column("warnings", sa.JSON(), nullable=True),
        sa.Column("error", sa.Text(), nullable=True),
    )
    op.create_index("ix_sync_runs_scope", "sync_runs", ["scope"])

    op.create_table(
        "coros_raw_payload",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("tool_name", sa.String(length=64), nullable=False),
        sa.Column("scope", sa.String(length=32), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.Column("sync_run_id", sa.Integer(), nullable=True),
        sa.Column(
            "fetched_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["sync_run_id"], ["sync_runs.id"], ondelete="SET NULL"
        ),
    )
    op.create_index("ix_coros_raw_payload_tool_name", "coros_raw_payload", ["tool_name"])

    op.create_table(
        "activities",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("external_id", sa.String(length=128), nullable=False),
        sa.Column("sport_type", sa.Integer(), nullable=False),
        sa.Column("sport_name", sa.String(length=128), nullable=False),
        sa.Column("location", sa.String(length=255), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("ended_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("duration_seconds", sa.Integer(), nullable=True),
        sa.Column("distance_meters", sa.Integer(), nullable=True),
        sa.Column("avg_pace_seconds_per_km", sa.Integer(), nullable=True),
        sa.Column("avg_hr", sa.Integer(), nullable=True),
        sa.Column("calories", sa.Integer(), nullable=True),
        sa.Column("sets", sa.Integer(), nullable=True),
        sa.Column("source", sa.String(length=32), nullable=False),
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
        sa.UniqueConstraint(
            "external_id", "sport_type", name="uq_activity_external_sport"
        ),
    )
    op.create_index("ix_activities_external_id", "activities", ["external_id"])

    op.create_table(
        "activity_files",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("activity_id", sa.Integer(), nullable=False),
        sa.Column("s3_key", sa.String(length=512), nullable=False),
        sa.Column("size_bytes", sa.Integer(), nullable=False),
        sa.Column("sha256", sa.String(length=64), nullable=False),
        sa.Column("content_type", sa.String(length=64), nullable=False),
        sa.Column(
            "downloaded_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["activity_id"], ["activities.id"], ondelete="CASCADE"
        ),
        sa.UniqueConstraint("activity_id", name="uq_activity_files_activity"),
        sa.UniqueConstraint("s3_key", name="uq_activity_files_s3_key"),
    )
    op.create_index("ix_activity_files_activity_id", "activity_files", ["activity_id"])


def downgrade() -> None:
    op.drop_index("ix_activity_files_activity_id", table_name="activity_files")
    op.drop_table("activity_files")
    op.drop_index("ix_activities_external_id", table_name="activities")
    op.drop_table("activities")
    op.drop_index("ix_coros_raw_payload_tool_name", table_name="coros_raw_payload")
    op.drop_table("coros_raw_payload")
    op.drop_index("ix_sync_runs_scope", table_name="sync_runs")
    op.drop_table("sync_runs")
