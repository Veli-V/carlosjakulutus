"""Add odometer_reading to fuel_logs

Revision ID: 001
Revises: 
Create Date: 2025-01-20 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # Add odometer_reading column to fuel_logs table
    op.add_column('fuel_logs', sa.Column('odometer_reading', sa.Float(), nullable=True))
    
    # Update existing records to have a default odometer_reading of 0
    # In practice, you might want to set meaningful values for existing data
    op.execute("UPDATE fuel_logs SET odometer_reading = 0 WHERE odometer_reading IS NULL")
    
    # Make the column non-nullable after setting default values
    op.alter_column('fuel_logs', 'odometer_reading', nullable=False)


def downgrade():
    # Remove odometer_reading column from fuel_logs table
    op.drop_column('fuel_logs', 'odometer_reading')