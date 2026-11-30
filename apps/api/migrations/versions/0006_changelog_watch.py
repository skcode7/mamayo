"""COROS MCP changelog watcher

Revision ID: 0006_changelog_watch
Revises: 0005_competitions
Create Date: 2026-11-30
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0006_changelog_watch"
down_revision: str | None = "0005_competitions"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

PRIMARY_URL = "https://raw.githubusercontent.com/coroslab/COROS-MCP/main/changelog/CHANGELOG.md"
SECONDARY_URL = "https://coros.com/stories/coros-metrics/mcp-testing"


def upgrade() -> None:
    op.create_table(
        "source_watch",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("name", sa.String(length=64), nullable=False),
        sa.Column("url", sa.String(length=512), nullable=False),
        sa.Column(
            "source_type", sa.String(length=32), server_default="changelog", nullable=False
        ),
        sa.Column("enabled", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column("etag", sa.String(length=255), nullable=True),
        sa.Column("last_modified", sa.String(length=255), nullable=True),
        sa.Column("content_hash", sa.String(length=64), nullable=True),
        sa.Column("content_snapshot", sa.Text(), nullable=True),
        sa.Column("last_checked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_changed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_error", sa.Text(), nullable=True),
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
    )
    op.create_index("ix_source_watch_name", "source_watch", ["name"], unique=True)

    op.create_table(
        "changelog_events",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("watch_id", sa.Integer(), nullable=False),
        sa.Column("previous_hash", sa.String(length=64), nullable=True),
        sa.Column("new_hash", sa.String(length=64), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["watch_id"], ["source_watch.id"], ondelete="CASCADE"
        ),
    )
    op.create_index("ix_changelog_events_watch_id", "changelog_events", ["watch_id"])
    op.create_index(
        "ix_changelog_events_created_at", "changelog_events", ["created_at"]
    )

    source_watch = sa.table(
        "source_watch",
        sa.column("name", sa.String),
        sa.column("url", sa.String),
        sa.column("source_type", sa.String),
        sa.column("enabled", sa.Boolean),
    )
    op.bulk_insert(
        source_watch,
        [
            {
                "name": "coros-mcp-changelog",
                "url": PRIMARY_URL,
                "source_type": "changelog",
                "enabled": True,
            },
            {
                "name": "coros-mcp-stories",
                "url": SECONDARY_URL,
                "source_type": "editorial",
                "enabled": False,
            },
        ],
    )


def downgrade() -> None:
    op.drop_index("ix_changelog_events_created_at", table_name="changelog_events")
    op.drop_index("ix_changelog_events_watch_id", table_name="changelog_events")
    op.drop_table("changelog_events")
    op.drop_index("ix_source_watch_name", table_name="source_watch")
    op.drop_table("source_watch")
