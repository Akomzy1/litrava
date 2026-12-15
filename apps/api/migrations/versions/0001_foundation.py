"""M0 organisations, demo identities and PostGIS pilot geography."""
from alembic import op

revision = "0001_foundation"
down_revision = None


def upgrade():
    audit = """
        id uuid PRIMARY KEY,
        created_at timestamptz NOT NULL DEFAULT now(),
        created_by text NOT NULL,
        version integer NOT NULL DEFAULT 1 CHECK (version > 0)
    """
    op.execute(f"""
        CREATE TABLE organisations (
            {audit},
            name text NOT NULL,
            kind text NOT NULL CHECK (kind IN ('buyer','supplier'))
        )
    """)
    op.execute(f"""
        CREATE TABLE users (
            {audit},
            display_name text NOT NULL,
            alias text UNIQUE NOT NULL
        )
    """)
    op.execute(f"""
        CREATE TABLE memberships (
            {audit},
            user_id uuid NOT NULL REFERENCES users,
            organisation_id uuid NOT NULL REFERENCES organisations,
            role text NOT NULL,
            revoked_at timestamptz,
            UNIQUE (user_id, organisation_id)
        )
    """)
    op.execute(f"""
        CREATE TABLE service_zones (
            {audit},
            name text NOT NULL,
            active boolean NOT NULL DEFAULT false,
            boundary geometry(Polygon,4326) NOT NULL CHECK (ST_IsValid(boundary))
        )
    """)
    op.execute(f"""
        CREATE TABLE sites (
            {audit},
            organisation_id uuid NOT NULL REFERENCES organisations,
            zone_id uuid NOT NULL REFERENCES service_zones,
            name text NOT NULL,
            private_point geometry(Point,4326) NOT NULL,
            UNIQUE (organisation_id, id)
        )
    """)
    # M0 exposes only process and migration status. No tenant data grants.
    op.execute("GRANT SELECT ON TABLE alembic_version TO litrava_api")


def downgrade():
    raise RuntimeError("M0 does not permit destructive downgrades")
