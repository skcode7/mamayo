"""activity notes and AI analysis

Revision ID: 0009_notes_ai
Revises: 0008_activity_crud
Create Date: 2026-12-01
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0009_notes_ai"
down_revision: str | None = "0008_activity_crud"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "ai_model_config",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("provider", sa.String(length=32), nullable=False),
        sa.Column("model", sa.String(length=128), nullable=False),
        sa.Column("use_type", sa.String(length=32), nullable=False),
        sa.Column("display_name", sa.String(length=128), nullable=False),
        sa.Column("base_url", sa.String(length=255), nullable=True),
        sa.Column("enabled", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column("is_default", sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column("settings", sa.JSON(), nullable=True),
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
        sa.UniqueConstraint(
            "provider", "model", "use_type", name="uq_ai_model_provider_model_use"
        ),
    )
    op.create_index("ix_ai_model_config_use_type", "ai_model_config", ["use_type"])

    op.create_table(
        "activity_notes",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("activity_id", sa.Integer(), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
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
            ["activity_id"], ["activities.id"], ondelete="CASCADE"
        ),
    )
    op.create_index("ix_activity_notes_activity_id", "activity_notes", ["activity_id"])

    op.create_table(
        "activity_analysis",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("activity_id", sa.Integer(), nullable=False),
        sa.Column("model_config_id", sa.Integer(), nullable=True),
        sa.Column("provider", sa.String(length=32), nullable=False),
        sa.Column("model", sa.String(length=128), nullable=False),
        sa.Column("status", sa.String(length=32), server_default="completed", nullable=False),
        sa.Column("prompt", sa.Text(), nullable=False),
        sa.Column("content", sa.Text(), nullable=True),
        sa.Column("error", sa.Text(), nullable=True),
        sa.Column("input_tokens", sa.Integer(), nullable=True),
        sa.Column("output_tokens", sa.Integer(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["activity_id"], ["activities.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["model_config_id"], ["ai_model_config.id"], ondelete="SET NULL"
        ),
    )
    op.create_index(
        "ix_activity_analysis_activity_id", "activity_analysis", ["activity_id"]
    )
    op.create_index(
        "ix_activity_analysis_created_at", "activity_analysis", ["created_at"]
    )

    ai_model_config = sa.table(
        "ai_model_config",
        sa.column("provider", sa.String),
        sa.column("model", sa.String),
        sa.column("use_type", sa.String),
        sa.column("display_name", sa.String),
        sa.column("base_url", sa.String),
        sa.column("enabled", sa.Boolean),
        sa.column("is_default", sa.Boolean),
        sa.column("settings", sa.JSON),
    )
    op.bulk_insert(
        ai_model_config,
        [
            {
                "provider": "openrouter",
                "model": "deepseek/deepseek-v4.1-flash",
                "use_type": "text",
                "display_name": "DeepSeek V4.1 Flash (OpenRouter)",
                "base_url": "https://openrouter.ai/api/v1",
                "enabled": True,
                "is_default": True,
                "settings": {"temperature": 0.2, "max_tokens": 800},
            }
        ],
    )


def downgrade() -> None:
    op.drop_index("ix_activity_analysis_created_at", table_name="activity_analysis")
    op.drop_index("ix_activity_analysis_activity_id", table_name="activity_analysis")
    op.drop_table("activity_analysis")
    op.drop_index("ix_activity_notes_activity_id", table_name="activity_notes")
    op.drop_table("activity_notes")
    op.drop_index("ix_ai_model_config_use_type", table_name="ai_model_config")
    op.drop_table("ai_model_config")
