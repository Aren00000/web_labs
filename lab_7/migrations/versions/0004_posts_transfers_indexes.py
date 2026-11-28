import sqlalchemy as sa
from alembic import op

revision = '0004'
down_revision = '0003'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'posts',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column(
            'user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=False
        ),
        sa.Column('title', sa.String(100), nullable=False),
    )
    op.create_table(
        'transfers',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column(
            'from_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=False
        ),
        sa.Column(
            'to_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=False
        ),
        sa.Column('amount', sa.Integer(), nullable=False),
        sa.Column(
            'created_at',
            sa.DateTime(),
            nullable=False,
            server_default=sa.text('CURRENT_TIMESTAMP'),
        ),
    )
    op.create_index('idx_users_role', 'users', ['role'])
    op.create_index('idx_posts_user_id', 'posts', ['user_id'])
    op.create_index('idx_transfers_from_id', 'transfers', ['from_id'])
    op.create_index('idx_transfers_to_id', 'transfers', ['to_id'])


def downgrade():
    op.drop_index('idx_transfers_to_id')
    op.drop_index('idx_transfers_from_id')
    op.drop_index('idx_posts_user_id')
    op.drop_index('idx_users_role')
    op.drop_table('transfers')
    op.drop_table('posts')
