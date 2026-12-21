"""Bind operational asset scopes, preserve origin decisions and trial history."""

from alembic import op

revision = "0013_diesel_review"
down_revision = "0012_controls"


def upgrade():
    op.execute("""
    -- Keep existing site IDs as the record partition. One physical location can
    -- now have independently granted asset/centre partitions with no inheritance.
    CREATE TABLE asset_locations (
        scope uuid PRIMARY KEY REFERENCES site_controls(site),
        organisation uuid NOT NULL, location uuid NOT NULL REFERENCES site_controls(site),
        FOREIGN KEY(organisation,scope) REFERENCES sites(organisation_id,id),
        FOREIGN KEY(organisation,location) REFERENCES sites(organisation_id,id),
        CHECK(scope<>location)
    );
    CREATE OR REPLACE VIEW permitted_grants WITH (security_barrier=true) AS
      SELECT g.*,c.region,c.asset,c.centre,coalesce(l.location,c.site) AS location_id
      FROM site_grants g JOIN site_controls c ON c.site=g.site_id
      LEFT JOIN asset_locations l ON l.scope=c.site
      JOIN sites a ON a.id=c.site AND a.organisation_id=g.organisation_id
      JOIN sites b ON b.id=coalesce(l.location,c.site) AND b.organisation_id=a.organisation_id
      JOIN site_controls root ON root.site=b.id
      WHERE g.scope_key=jsonb_build_array(c.region,c.asset,c.centre)::text
        AND g.delegated_until>clock_timestamp()
        AND (l.scope IS NULL OR (root.region=c.region AND a.zone_id=b.zone_id
             AND ST_Equals(a.private_point,b.private_point)));
    ALTER TABLE pair_origins ADD COLUMN referral uuid NOT NULL DEFAULT gen_random_uuid() UNIQUE;
    CREATE TABLE origin_reviews (
        referral uuid PRIMARY KEY REFERENCES pair_origins(referral),
        reviewer uuid NOT NULL REFERENCES memberships, reviewed_at timestamptz NOT NULL,
        decision text NOT NULL CHECK (decision IN ('marketplace','existing')),
        evidence text NOT NULL, rationale text NOT NULL
    );
    CREATE TABLE trial_exits (
        organisation uuid NOT NULL, month date NOT NULL,
        actor uuid NOT NULL REFERENCES memberships, recorded timestamptz NOT NULL,
        PRIMARY KEY(organisation,month),
        FOREIGN KEY(organisation,month) REFERENCES plan_trials(organisation,month)
    );
    GRANT SELECT ON asset_locations TO litrava_api;
    GRANT SELECT,INSERT ON origin_reviews,trial_exits TO litrava_api;
    """)


def downgrade():
    raise RuntimeError("Retain grant partitions and review history.")
