"""Site-specific terms for the fictional comparison only."""
from alembic import op

revision = "0003_demo_terms"
down_revision = "0002_coverage"


def upgrade():
    op.execute("""
        CREATE TABLE demo_terms (
            zone_id uuid PRIMARY KEY REFERENCES service_zones,
            supplier text NOT NULL REFERENCES demo_suppliers,
            exclusive boolean NOT NULL DEFAULT false
        )
    """)
    op.execute("GRANT SELECT ON demo_terms TO litrava_api")


def downgrade():
    raise RuntimeError("Keep existing simulation data intact")
