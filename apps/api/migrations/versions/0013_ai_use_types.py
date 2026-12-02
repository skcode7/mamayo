"""process-oriented AI use types

Revision ID: 0013_ai_use_types
Revises: 0012_ecuador_prompt
Create Date: 2026-12-01
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0013_ai_use_types"
down_revision: str | None = "0012_ecuador_prompt"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

MODEL = "deepseek/deepseek-v4.1-flash"


def upgrade() -> None:
    table = sa.table(
        "ai_model_config",
        sa.column("provider", sa.String),
        sa.column("model", sa.String),
        sa.column("use_type", sa.String),
        sa.column("settings", sa.JSON),
    )
    op.execute(
        table.update()
        .where(
            table.c.provider == "openrouter",
            table.c.model == MODEL,
            table.c.use_type == "text",
        )
        .values(
            use_type="activity_analysis",
            settings={
                "temperature": 0.2,
                "max_tokens": 2500,
                "reasoning": {"effort": "none"},
            },
        )
    )


def downgrade() -> None:
    table = sa.table(
        "ai_model_config",
        sa.column("provider", sa.String),
        sa.column("model", sa.String),
        sa.column("use_type", sa.String),
        sa.column("settings", sa.JSON),
    )
    op.execute(
        table.update()
        .where(
            table.c.provider == "openrouter",
            table.c.model == MODEL,
            table.c.use_type == "activity_analysis",
        )
        .values(
            use_type="text",
            settings={"temperature": 0.2, "max_tokens": 2500},
        )
    )
