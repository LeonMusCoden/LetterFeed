"""Add sender email to entries.

Revision ID: b7ef52cb670c
Revises: 75ed3dbf1e16
"""

import sqlalchemy as sa
from alembic import op

revision = "b7ef52cb670c"
down_revision = "75ed3dbf1e16"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Add the optional sender email column."""
    op.add_column("entries", sa.Column("sender_email", sa.String(), nullable=True))


def downgrade() -> None:
    """Remove the sender email column."""
    op.drop_column("entries", "sender_email")
