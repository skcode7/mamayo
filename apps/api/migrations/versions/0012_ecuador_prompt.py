"""ecuadorian prompt guidance

Revision ID: 0012_ecuador_prompt
Revises: 0011_model_token_budget
Create Date: 2026-12-01
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0012_ecuador_prompt"
down_revision: str | None = "0011_model_token_budget"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

MODEL = "deepseek/deepseek-v4.1-flash"
GUIDANCE = (
    "Escribe siempre en español de Ecuador con tú y sin voseo: usa 'cuida', "
    "'revisa', 'anota', 'quieres'; evita 'cuidá', 'revisá', 'anotá', 'querés'."
)


def upgrade() -> None:
    table = sa.table(
        "ai_model_config",
        sa.column("provider", sa.String),
        sa.column("model", sa.String),
        sa.column("use_type", sa.String),
        sa.column("prompt_append", sa.Text),
    )
    op.execute(
        table.update()
        .where(
            table.c.provider == "openrouter",
            table.c.model == MODEL,
            table.c.use_type == "text",
        )
        .values(prompt_append=GUIDANCE)
    )


def downgrade() -> None:
    table = sa.table(
        "ai_model_config",
        sa.column("provider", sa.String),
        sa.column("model", sa.String),
        sa.column("use_type", sa.String),
        sa.column("prompt_append", sa.Text),
    )
    op.execute(
        table.update()
        .where(
            table.c.provider == "openrouter",
            table.c.model == MODEL,
            table.c.use_type == "text",
        )
        .values(prompt_append=None)
    )
