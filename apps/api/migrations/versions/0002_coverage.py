"""Configurable markets and synthetic, read-only diesel coverage."""
from alembic import op

revision = "0002_coverage"
down_revision = "0001_foundation"


def upgrade():
    op.execute("""
        CREATE TABLE markets (
            code text PRIMARY KEY,
            state text NOT NULL,
            label text NOT NULL,
            phase integer NOT NULL CHECK (phase > 0),
            preview boolean NOT NULL DEFAULT false
        )
    """)
    op.execute("""
        ALTER TABLE service_zones
            ADD COLUMN market text REFERENCES markets,
            ADD COLUMN lga text,
            ADD COLUMN neighbourhood text,
            ADD COLUMN sample_point geometry(Point,4326),
            ADD COLUMN preview boolean NOT NULL DEFAULT false,
            ADD CONSTRAINT named_zone UNIQUE (market, name),
            ADD CONSTRAINT complete_zone CHECK (NOT preview OR (
                market IS NOT NULL AND lga IS NOT NULL AND neighbourhood IS NOT NULL
                AND sample_point IS NOT NULL AND ST_Covers(boundary, sample_point)
            ))
    """)
    op.execute("CREATE INDEX zone_shape ON service_zones USING gist(boundary)")
    op.execute("""
        CREATE TABLE demo_suppliers (
            code text PRIMARY KEY,
            name text NOT NULL,
            origin geometry(Point,4326) NOT NULL,
            verified boolean NOT NULL DEFAULT false,
            eligible boolean NOT NULL DEFAULT false,
            discoverable boolean NOT NULL DEFAULT false,
            capacity_l integer CHECK (capacity_l BETWEEN 1 AND 1000000),
            payment text NOT NULL,
            unit_kobo integer CHECK (unit_kobo BETWEEN 1 AND 100000000),
            otif integer CHECK (otif BETWEEN 0 AND 100),
            resolved integer NOT NULL CHECK (resolved >= 0)
        )
    """)
    op.execute("""
        CREATE TABLE demo_delivery_rules (
            supplier text REFERENCES demo_suppliers,
            zone_id uuid REFERENCES service_zones,
            verified boolean NOT NULL DEFAULT false,
            radius_m integer NOT NULL CHECK (radius_m > 0),
            min_l integer NOT NULL CHECK (min_l > 0),
            delivery_kobo bigint CHECK (delivery_kobo BETWEEN 0 AND 100000000000),
            eta_minutes integer CHECK (eta_minutes > 0),
            PRIMARY KEY (supplier,zone_id)
        )
    """)
    op.execute("""
        GRANT SELECT ON markets, demo_suppliers, demo_delivery_rules TO litrava_api
    """)
    op.execute("""
        GRANT SELECT (id,name,market,lga,neighbourhood,boundary,sample_point,preview)
        ON service_zones TO litrava_api
    """)


def downgrade():
    raise RuntimeError("Keep existing simulation data intact")
