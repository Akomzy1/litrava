"""Expose only site labels and references, never stored private pins."""
from alembic import op

revision = "0005_private_sites"
down_revision = "0004_access"


def upgrade():
    op.execute("REVOKE SELECT ON sites FROM litrava_api")
    op.execute("GRANT SELECT (id,name,organisation_id,zone_id) ON sites TO litrava_api")


def downgrade():
    raise RuntimeError("Do not widen access to private pins")
