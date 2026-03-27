"""roles added

Revision ID: db04838de191
Revises: db7b37f674a7
Create Date: 2026-03-26 13:13:31.538333

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "db04838de191"
down_revision: Union[str, Sequence[str], None] = "db7b37f674a7"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute("CREATE TYPE role AS ENUM ('MEMBER', 'ADMIN', 'OWNER');")

    op.alter_column(
        "company_members",
        "role",
        existing_type=sa.VARCHAR(),
        type_=sa.Enum("MEMBER", "ADMIN", "OWNER", name="role"),
        postgresql_using="UPPER(role)::role",
        existing_nullable=False,
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.alter_column(
        "company_members",
        "role",
        existing_type=sa.Enum("MEMBER", "ADMIN", "OWNER", name="role"),
        type_=sa.VARCHAR(),
        existing_nullable=False,
        postgresql_using="role::text",
    )

    op.execute("DROP TYPE role;")
