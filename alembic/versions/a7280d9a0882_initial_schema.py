"""initial_schema

Revision ID: a7280d9a0882
Revises:
Create Date: 2026-01-03 02:04:03.028369

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = 'a7280d9a0882'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create patients table first (referenced by patient_notes)
    op.create_table('patients',
    sa.Column('id', sa.UUID(), autoincrement=False, nullable=False),
    sa.Column('mrn', sa.VARCHAR(length=50), autoincrement=False, nullable=False),
    sa.Column('first_name', sa.VARCHAR(length=100), autoincrement=False, nullable=False),
    sa.Column('last_name', sa.VARCHAR(length=100), autoincrement=False, nullable=False),
    sa.Column('date_of_birth', sa.DATE(), autoincrement=False, nullable=False),
    sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('now()'), autoincrement=False, nullable=True),
    sa.Column('updated_at', postgresql.TIMESTAMP(timezone=True), autoincrement=False, nullable=True),
    sa.PrimaryKeyConstraint('id', name=op.f('patients_pkey'))
    )
    op.create_index(op.f('ix_patients_mrn'), 'patients', ['mrn'], unique=True)

    # Create patient_notes table (references patients)
    op.create_table('patient_notes',
    sa.Column('id', sa.UUID(), autoincrement=False, nullable=False),
    sa.Column('patient_id', sa.UUID(), autoincrement=False, nullable=False),
    sa.Column('note_date', sa.DATE(), autoincrement=False, nullable=False),
    sa.Column('note_type', sa.VARCHAR(length=100), autoincrement=False, nullable=False),
    sa.Column('note_text', sa.TEXT(), autoincrement=False, nullable=True),
    sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('now()'), autoincrement=False, nullable=True),
    sa.ForeignKeyConstraint(['patient_id'], ['patients.id'], name=op.f('patient_notes_patient_id_fkey')),
    sa.PrimaryKeyConstraint('id', name=op.f('patient_notes_pkey'))
    )
    op.create_index(op.f('ix_patient_notes_patient_id'), 'patient_notes', ['patient_id'], unique=False)


def downgrade() -> None:
    # Drop patient_notes first (has FK to patients)
    op.drop_index(op.f('ix_patient_notes_patient_id'), table_name='patient_notes')
    op.drop_table('patient_notes')

    # Drop patients table
    op.drop_index(op.f('ix_patients_mrn'), table_name='patients')
    op.drop_table('patients')
