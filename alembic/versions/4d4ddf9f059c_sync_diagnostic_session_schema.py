"""sync diagnostic session schema

Revision ID: 4d4ddf9f059c
Revises: 551b6ccf834d
Create Date: 2026-12-02 21:13:34.861564

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '4d4ddf9f059c'
down_revision: Union[str, Sequence[str], None] = '551b6ccf834d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table("diagnostic_sessions") as batch_op:
        batch_op.alter_column(
            "fault_occurence_id",
            new_column_name="fault_occurrence_id",
            existing_type=sa.Integer(),
            existing_nullable=False
        )


def downgrade() -> None:
    with op.batch_alter_table("diagnostic_sessions") as batch_op:
        batch_op.alter_column(
            "fault_occurrence_id",
            new_column_name="fault_occurence_id",
            existing_type=sa.Integer(),
            existing_nullable=False
        )
