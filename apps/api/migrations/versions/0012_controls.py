"""Scoped purchasing and reconciliation evidence for the v1.7 diesel simulation."""

from alembic import op

revision = "0012_controls"
down_revision = "0011_assistant"


def upgrade():
    op.execute("""
    CREATE TABLE site_controls (
      site uuid PRIMARY KEY REFERENCES sites,
      region text NOT NULL, asset text NOT NULL, centre text NOT NULL,
      sealed boolean NOT NULL DEFAULT true,
      monthly_kobo bigint NOT NULL DEFAULT 500000000 CHECK (monthly_kobo>0),
      ceiling_kobo bigint NOT NULL DEFAULT 200000000 CHECK (ceiling_kobo>0)
    );
    INSERT INTO site_controls(site,region,asset,centre)
    SELECT s.id,coalesce(z.lga,z.market,'Unmapped'),'Tank '||left(s.id::text,6),'Facilities '||left(s.id::text,6)
    FROM sites s JOIN service_zones z ON s.zone_id=z.id;
    UPDATE site_controls SET sealed=false WHERE site IN
      (SELECT s.id FROM sites s JOIN organisations o ON o.id=s.organisation_id
       WHERE o.kind='household' OR o.name='Harbour Hotel Demo');
    ALTER TABLE site_grants ADD COLUMN scope_key text,
      ADD COLUMN delegated_until timestamptz DEFAULT '2099-01-01';
    UPDATE site_grants g SET scope_key=jsonb_build_array(c.region,c.asset,c.centre)::text
      FROM site_controls c WHERE c.site=g.site_id;
    CREATE FUNCTION bind_diesel_grant() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN
      SELECT jsonb_build_array(region,asset,centre)::text INTO NEW.scope_key
        FROM site_controls WHERE site=NEW.site_id;
      RETURN NEW;
    END $$;
    CREATE TRIGGER bind_scope BEFORE INSERT ON site_grants FOR EACH ROW EXECUTE FUNCTION bind_diesel_grant();
    CREATE VIEW permitted_grants WITH (security_barrier=true) AS
      SELECT g.*,c.region,c.asset,c.centre FROM site_grants g JOIN site_controls c ON c.site=g.site_id
      WHERE g.scope_key=jsonb_build_array(c.region,c.asset,c.centre)::text
        AND g.delegated_until>clock_timestamp();

    CREATE TABLE link_sources (
      link uuid REFERENCES relationships, actor uuid REFERENCES memberships, direction text NOT NULL,
      purpose text NOT NULL, proof text NOT NULL, sites jsonb NOT NULL, recorded timestamptz DEFAULT now(),
      PRIMARY KEY(link,actor)
    );
    CREATE TABLE pair_origins (
      buyer uuid REFERENCES organisations, supplier uuid REFERENCES organisations,
      source text NOT NULL CHECK(source IN ('marketplace','existing')),
      disputed boolean NOT NULL DEFAULT false, recorded timestamptz NOT NULL DEFAULT now(),
      PRIMARY KEY(buyer,supplier)
    );
    INSERT INTO pair_origins (buyer,supplier,source)
      SELECT DISTINCT ON (p.buyer,b.supplier) p.buyer,b.supplier,
      CASE WHEN (b.snapshot->'offer'->>'existing')::boolean THEN 'existing' ELSE 'marketplace' END
      FROM bookings b JOIN procurement_requests p ON p.id=b.request_id
      ORDER BY p.buyer,b.supplier,b.approved_at;
    INSERT INTO pair_origins(buyer,supplier,source)
      SELECT buyer,supplier,'existing' FROM relationships WHERE accepted_at IS NOT NULL
      ON CONFLICT DO NOTHING;
    CREATE TABLE sealed_openings (
      round_id uuid PRIMARY KEY REFERENCES procurement_rounds, reviewer uuid REFERENCES memberships,
      recorded timestamptz NOT NULL, declaration text NOT NULL, exception text NOT NULL
    );
    CREATE TABLE reconciliation_events (
      id uuid PRIMARY KEY, site uuid NOT NULL REFERENCES sites, supplier uuid NOT NULL REFERENCES organisations,
      actor uuid NOT NULL REFERENCES memberships, party text NOT NULL, action text NOT NULL,
      reference text NOT NULL, data jsonb NOT NULL, recorded timestamptz NOT NULL,
      revision integer NOT NULL, source_hash text NOT NULL,
      UNIQUE(site,supplier,revision), UNIQUE(site,supplier,reference)
    );
    GRANT SELECT ON site_controls,permitted_grants TO litrava_api;
    GRANT SELECT,INSERT ON link_sources,pair_origins,sealed_openings,reconciliation_events TO litrava_api;
    GRANT UPDATE(disputed) ON pair_origins TO litrava_api;
    """)


def downgrade():
    raise RuntimeError("Preserve approvals, grants and reconciliation history.")
