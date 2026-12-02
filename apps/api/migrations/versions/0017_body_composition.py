"""Bioimpedance fields for weight history

Revision ID: 0017_body_composition
Revises: 0016_profile
Create Date: 2026-12-02
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0017_body_composition"
down_revision: str | None = "0016_profile"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


COLUMNS = (
    ("muscle_mass_kg", sa.Float()),
    ("body_water_pct", sa.Float()),
    ("bone_mass_kg", sa.Float()),
    ("visceral_fat", sa.Integer()),
    ("bmr_kcal", sa.Integer()),
    ("metabolic_age", sa.Integer()),
    ("protein_pct", sa.Float()),
)


def upgrade() -> None:
    for name, column_type in COLUMNS:
        op.add_column(
            "body_measurements",
            sa.Column(name, column_type, nullable=True),
        )


def downgrade() -> None:
    for name, _ in reversed(COLUMNS):
        op.drop_column("body_measurements", name)
