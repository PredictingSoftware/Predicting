"""init

Revision ID: 0001
Revises: 
Create Date: 2026-03-05
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = '0001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('orgs', sa.Column('id', sa.Integer(), primary_key=True), sa.Column('name', sa.String(255), nullable=False), sa.Column('plan', sa.String(50)), sa.Column('created_at', sa.DateTime()))
    op.create_unique_constraint('uq_org_name', 'orgs', ['name'])
    op.create_table('users', sa.Column('id', sa.Integer(), primary_key=True), sa.Column('org_id', sa.Integer(), sa.ForeignKey('orgs.id')), sa.Column('email', sa.String(255)), sa.Column('password_hash', sa.String(255)), sa.Column('role', sa.String(50)), sa.Column('is_active', sa.Boolean()), sa.Column('created_at', sa.DateTime()))
    op.create_index('ix_users_email','users',['email'],unique=True)
    # Remaining tables are created by metadata on app startup for local dev.

def downgrade():
    op.drop_table('users')
    op.drop_table('orgs')
