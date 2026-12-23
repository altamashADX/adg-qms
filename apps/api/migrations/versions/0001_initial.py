"""Initial schema."""
from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    # The development baseline uses SQLAlchemy metadata.create_all.
    # Replace this scaffold with explicit reviewed operations before production.
    pass

def downgrade():
    pass
