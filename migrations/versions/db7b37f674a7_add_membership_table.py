"""add membership table

Revision ID: db7b37f674a7
Revises: e8307494565f
Create Date: 2026-03-24 13:47:50.393602

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "db7b37f674a7"
down_revision: Union[str, Sequence[str], None] = "e8307494565f"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "company_members",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("company_id", sa.Integer(), nullable=False),
        sa.Column(
            "status",
            sa.Enum(
                "INVITED", "REQUESTED", "ACCEPTED", "DECLINED", name="membershipstatus"
            ),
            nullable=False,
        ),
        sa.Column("role", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "company_id", name="uq_user_company_membership"),
    )
    op.create_index(
        op.f("ix_company_members_company_id"),
        "company_members",
        ["company_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_company_members_user_id"), "company_members", ["user_id"], unique=False
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.execute("DROP TYPE membershipstatus;")
    op.drop_index(op.f("ix_company_members_user_id"), table_name="company_members")
    op.drop_index(op.f("ix_company_members_company_id"), table_name="company_members")
    op.drop_table("company_members")
