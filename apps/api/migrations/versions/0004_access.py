"""Local identity, site grants and simulation-only supplier and release records."""
from alembic import op

revision = "0004_access"
down_revision = "0003_demo_terms"


def upgrade():
    op.execute("""
    ALTER TABLE organisations DROP CONSTRAINT organisations_kind_check;
    ALTER TABLE organisations ADD CHECK (kind IN ('buyer','supplier','operations','household'));
    ALTER TABLE users ADD COLUMN mobile text UNIQUE;
    ALTER TABLE memberships ADD UNIQUE (organisation_id, id);
    ALTER TABLE memberships ADD COLUMN invited boolean NOT NULL DEFAULT false;

    CREATE TABLE site_grants (
        organisation_id uuid NOT NULL,
        member_id uuid NOT NULL,
        site_id uuid NOT NULL,
        role text NOT NULL CHECK (role IN ('requester','approver','recipient','household')),
        created_at timestamptz NOT NULL DEFAULT now(),
        created_by uuid NOT NULL REFERENCES memberships,
        PRIMARY KEY (member_id, site_id),
        FOREIGN KEY (organisation_id, member_id) REFERENCES memberships(organisation_id,id),
        FOREIGN KEY (organisation_id, site_id) REFERENCES sites(organisation_id,id)
    );
    CREATE TABLE challenges (
        digest text PRIMARY KEY,
        member_id uuid NOT NULL REFERENCES memberships,
        member_version integer NOT NULL,
        factor text NOT NULL CHECK (factor IN ('mobile','operations')),
        issued_at timestamptz NOT NULL DEFAULT now(),
        expires_at timestamptz NOT NULL,
        attempts integer NOT NULL DEFAULT 0,
        consumed boolean NOT NULL DEFAULT false
    );
    CREATE INDEX throttle ON challenges(member_id, issued_at);
    CREATE TABLE sessions (
        digest text PRIMARY KEY,
        member_id uuid NOT NULL REFERENCES memberships,
        member_version integer NOT NULL,
        site_id uuid REFERENCES sites,
        mfa boolean NOT NULL,
        version integer NOT NULL DEFAULT 1,
        issued_at timestamptz NOT NULL DEFAULT now(),
        expires_at timestamptz NOT NULL,
        revoked boolean NOT NULL DEFAULT false
    );
    CREATE TABLE supplier_profiles (
        organisation_id uuid PRIMARY KEY REFERENCES organisations,
        supplier text UNIQUE NOT NULL REFERENCES demo_suppliers,
        suspended boolean NOT NULL DEFAULT false,
        version integer NOT NULL DEFAULT 1
    );
    CREATE TABLE service_areas (
        organisation_id uuid REFERENCES supplier_profiles,
        zone_id uuid REFERENCES service_zones,
        revision integer NOT NULL,
        zone_version integer NOT NULL,
        product text NOT NULL CHECK (product='AGO'),
        activity text NOT NULL,
        origin geometry(Point,4326) NOT NULL,
        boundary geometry(Polygon,4326) NOT NULL,
        radius_m integer NOT NULL CHECK (radius_m>0),
        min_l integer NOT NULL CHECK (min_l>0),
        capacity_l integer NOT NULL CHECK (capacity_l>0),
        delivery_kobo bigint NOT NULL CHECK (delivery_kobo>=0),
        verified boolean NOT NULL,
        valid_from timestamptz NOT NULL,
        valid_to timestamptz NOT NULL CHECK (valid_to>valid_from),
        PRIMARY KEY (organisation_id,zone_id,revision)
    );
    CREATE TABLE credentials (
        id uuid PRIMARY KEY,
        organisation_id uuid NOT NULL REFERENCES supplier_profiles,
        subject text NOT NULL,
        issuer text NOT NULL,
        number_ref text NOT NULL UNIQUE,
        zone_id uuid REFERENCES service_zones,
        product text NOT NULL CHECK(product='AGO'),
        activity text NOT NULL,
        version integer NOT NULL DEFAULT 1,
        CHECK ((subject='permit')=(zone_id IS NOT NULL)),
        UNIQUE NULLS NOT DISTINCT (organisation_id,subject,zone_id)
    );
    CREATE TABLE reviews (
        credential_id uuid REFERENCES credentials,
        version integer NOT NULL,
        reviewer uuid NOT NULL REFERENCES memberships,
        decision text NOT NULL CHECK(decision IN ('verified','suspended','denied','pending')),
        evidence text NOT NULL,
        reason text NOT NULL,
        reviewed_at timestamptz NOT NULL DEFAULT now(),
        valid_to timestamptz NOT NULL,
        PRIMARY KEY (credential_id,version)
    );
    CREATE INDEX expiry ON reviews(valid_to);
    CREATE TABLE policy_decisions (
        id uuid PRIMARY KEY,
        simulation boolean NOT NULL DEFAULT true CHECK (simulation),
        entity text NOT NULL, activity text NOT NULL, product text NOT NULL,
        customer_type text NOT NULL, territory uuid NOT NULL REFERENCES service_zones,
        fee_basis text NOT NULL, authority text NOT NULL, evidence text NOT NULL,
        outcome text NOT NULL, conditions text NOT NULL, permit_ref text, permit_until timestamptz,
        founder text, counsel text, decided_at timestamptz NOT NULL, review_at timestamptz,
        revision integer NOT NULL, reason text NOT NULL,
        UNIQUE (entity,activity,product,customer_type,territory,fee_basis,revision)
    );
    CREATE TABLE commands (
        member_id uuid REFERENCES memberships,
        key uuid NOT NULL, fingerprint text NOT NULL, operation text NOT NULL,
        result_version integer NOT NULL, completed_at timestamptz NOT NULL DEFAULT now(),
        PRIMARY KEY(member_id,key)
    );
    CREATE TABLE access_audit (
        id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
        member_id uuid REFERENCES memberships, action text NOT NULL,
        subject_id uuid, recorded_at timestamptz NOT NULL DEFAULT now()
    );
    GRANT SELECT (id,display_name,mobile) ON users TO litrava_api;
    GRANT SELECT ON organisations, sites, memberships, site_grants, sessions, challenges,
      supplier_profiles, service_areas, credentials, reviews, policy_decisions, commands TO litrava_api;
    GRANT SELECT (version) ON service_zones TO litrava_api;
    GRANT INSERT ON sessions, challenges, commands, access_audit, reviews TO litrava_api;
    GRANT UPDATE (attempts,consumed) ON challenges TO litrava_api;
    GRANT UPDATE (site_id,version,revoked) ON sessions TO litrava_api;
    GRANT UPDATE (invited,version,revoked_at) ON memberships TO litrava_api;
    GRANT UPDATE (version) ON credentials TO litrava_api;
    GRANT INSERT, DELETE ON site_grants TO litrava_api
    """)


def downgrade():
    raise RuntimeError("Retain access and decision history")
