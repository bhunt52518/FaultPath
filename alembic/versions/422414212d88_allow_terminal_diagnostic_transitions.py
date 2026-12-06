"""Allow terminal diagnostic transitions

Revision ID: 422414212d88
Revises: 19ed8aaa911e
Create Date: 2026-12-05 11:25:39.910841

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '422414212d88'
down_revision: Union[str, Sequence[str], None] = '19ed8aaa911e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None



def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table("diagnostic_transitions") as batch_op:
        batch_op.alter_column(
            "to_step_id",
            existing_type=sa.INTEGER(),
            existing_nullable=False,
            nullable=True
        )


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table("diagnostic_transitions") as batch_op:
        batch_op.alter_column(
            "to_step_id",
            existing_type=sa.INTEGER(),
            existing_nullable=True,
            nullable=False
        )

    # ### end Alembic commands ###
