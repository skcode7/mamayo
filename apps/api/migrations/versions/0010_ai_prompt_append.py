"""ai model prompt append

Revision ID: 0010_ai_prompt_append
Revises: 0009_notes_ai
Create Date: 2026-12-01
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0010_ai_prompt_append"
down_revision: str | None = "0009_notes_ai"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "ai_model_config",
        sa.Column("prompt_append", sa.Text(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("ai_model_config", "prompt_append")
