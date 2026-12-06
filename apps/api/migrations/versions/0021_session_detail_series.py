"""Session detail series for heart rate buckets

Revision ID: 0021_session_detail_series
Revises: 0020_unique_indexes
Create Date: 2026-12-05
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0021_session_detail_series"
down_revision: str | None = "0020_unique_indexes"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "activity_fit_metrics",
        sa.Column("series", sa.JSON(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("activity_fit_metrics", "series")
