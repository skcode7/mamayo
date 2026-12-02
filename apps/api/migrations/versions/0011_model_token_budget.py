"""raise default analysis token budget

Revision ID: 0011_model_token_budget
Revises: 0010_ai_prompt_append
Create Date: 2026-12-01
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0011_model_token_budget"
down_revision: str | None = "0010_ai_prompt_append"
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
        .values(settings={"temperature": 0.2, "max_tokens": 2500})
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
            table.c.use_type == "text",
        )
        .values(settings={"temperature": 0.2, "max_tokens": 800})
    )
