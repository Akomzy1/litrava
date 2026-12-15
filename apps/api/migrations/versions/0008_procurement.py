"""Simulated AGO service schedules, requests and private, immutable quote versions."""

from alembic import op

revision = "0008_procurement"
down_revision = "0007_relationships"


def upgrade():
    op.execute("""
    CREATE TABLE discovery_profiles (
        supplier uuid PRIMARY KEY REFERENCES supplier_profiles,
        opt_in boolean NOT NULL DEFAULT false,
        compact_access boolean NOT NULL DEFAULT false
    );
    CREATE TABLE service_windows (
        supplier uuid NOT NULL,
        zone_id uuid NOT NULL,
        revision int NOT NULL,
        lead_minutes integer NOT NULL CHECK(lead_minutes>0),
        opens integer NOT NULL CHECK(opens BETWEEN 0 AND 1439),
        closes integer NOT NULL CHECK(closes BETWEEN 1 AND 1440 AND closes>opens),
        PRIMARY KEY(supplier,zone_id,revision),
        FOREIGN KEY(supplier,zone_id,revision) REFERENCES service_areas
    );
    CREATE TABLE simulation_zones (
        zone_id uuid PRIMARY KEY REFERENCES service_zones,
        enabled boolean NOT NULL DEFAULT false
    );
    -- Only the owner view can touch pins. Do not grant coordinate access to the API.
    CREATE VIEW delivery_lanes WITH (security_barrier=true) AS
        SELECT s.id AS site, s.organisation_id AS buyer, a.organisation_id AS supplier,
          a.zone_id,a.revision,a.min_l,a.capacity_l,a.delivery_kobo,a.valid_from,a.valid_to,
          w.lead_minutes,w.opens,w.closes,z.version AS zone_version,s.version AS site_version,
          round(ST_Distance(s.private_point::geography,a.origin::geography))::int AS metres
        FROM sites s JOIN service_zones origin ON origin.id=s.zone_id
        JOIN service_zones z ON z.market=origin.market
        JOIN simulation_zones e ON e.zone_id=z.id AND e.enabled
        JOIN service_areas a ON a.zone_id=z.id AND z.version=a.zone_version
        JOIN service_windows w ON (w.supplier,w.zone_id,w.revision)=(a.organisation_id,a.zone_id,a.revision)
        WHERE z.preview AND origin.preview AND ST_Covers(a.boundary,s.private_point)
        AND ST_DWithin(s.private_point::geography,a.origin::geography,a.radius_m);
    CREATE TABLE preferences (
        site uuid PRIMARY KEY REFERENCES sites,
        supplier uuid REFERENCES supplier_profiles,
        version int NOT NULL DEFAULT 1
    );
    CREATE TABLE procurement_requests (
        id uuid PRIMARY KEY, buyer uuid NOT NULL, site uuid NOT NULL,
        created_by uuid NOT NULL REFERENCES memberships, created_at timestamptz NOT NULL DEFAULT now(),
        plan jsonb NOT NULL, version int NOT NULL DEFAULT 1,
        FOREIGN KEY (buyer,site) REFERENCES sites(organisation_id,id)
    );
    CREATE TABLE procurement_rounds (
        id uuid PRIMARY KEY, request_id uuid NOT NULL REFERENCES procurement_requests,
        revision int NOT NULL, plan jsonb NOT NULL, opened_at timestamptz NOT NULL,
        created_by uuid NOT NULL REFERENCES memberships,
        UNIQUE(request_id,revision)
    );
    CREATE TABLE bid_inbox (
        round_id uuid REFERENCES procurement_rounds,
        supplier uuid REFERENCES supplier_profiles,
        existing boolean NOT NULL, scope_hash text NOT NULL,
        agreement_id uuid REFERENCES term_versions, version int NOT NULL DEFAULT 0,
        declined boolean NOT NULL DEFAULT false,
        PRIMARY KEY(round_id,supplier)
    );
    CREATE INDEX own_invites ON bid_inbox(supplier,round_id);
    CREATE TABLE private_offers (
        id uuid PRIMARY KEY, round_id uuid NOT NULL, supplier uuid NOT NULL,
        revision int NOT NULL, submitted_at timestamptz NOT NULL,
        submitted_by uuid NOT NULL REFERENCES memberships,
        unit_kobo bigint NOT NULL CHECK(unit_kobo>0),
        delivery_kobo bigint NOT NULL CHECK(delivery_kobo>=0),
        additional_kobo bigint NOT NULL CHECK(additional_kobo>=0),
        tax_included boolean NOT NULL CHECK(tax_included), stock boolean NOT NULL CHECK(stock),
        arrival timestamptz NOT NULL, expires timestamptz NOT NULL,
        UNIQUE(round_id,supplier,revision),
        FOREIGN KEY(round_id,supplier) REFERENCES bid_inbox
    );
    GRANT SELECT ON delivery_lanes,discovery_profiles,service_windows,simulation_zones TO litrava_api;
    GRANT SELECT,INSERT ON procurement_requests,procurement_rounds,bid_inbox,private_offers,
        preferences TO litrava_api;
    GRANT UPDATE(version) ON procurement_requests TO litrava_api;
    GRANT UPDATE(version,declined) ON bid_inbox TO litrava_api;
    GRANT UPDATE(supplier,version) ON preferences TO litrava_api;
    """)


def downgrade():
    raise RuntimeError("Keep historical private offers intact")
