"""Analysis inputs: note kinds and per-exercise feedback

Revision ID: 0018_analysis_inputs
Revises: 0017_body_composition
Create Date: 2026-12-04
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0018_analysis_inputs"
down_revision: str | None = "0017_body_composition"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "activity_notes",
        sa.Column(
            "kind",
            sa.String(length=16),
            nullable=False,
            server_default="intention",
        ),
    )
    op.create_table(
        "activity_exercise_feedback",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "activity_id",
            sa.Integer(),
            sa.ForeignKey("activities.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("exercise_key", sa.String(length=128), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint(
            "activity_id", "exercise_key", name="uq_exercise_feedback_key"
        ),
    )
    op.create_index(
        "ix_activity_exercise_feedback_activity_id",
        "activity_exercise_feedback",
        ["activity_id"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_activity_exercise_feedback_activity_id",
        table_name="activity_exercise_feedback",
    )
    op.drop_table("activity_exercise_feedback")
    op.drop_column("activity_notes", "kind")
