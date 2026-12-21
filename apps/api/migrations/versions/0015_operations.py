"""Market-scoped control of simulated AGO lanes. No live grant."""

from alembic import op

revision = "0015_operations"
down_revision = "0014_buyer_plans"


def upgrade():
    op.execute("""
    ALTER TABLE service_zones ADD COLUMN IF NOT EXISTS ops_parent uuid REFERENCES service_zones;
    GRANT SELECT(ops_parent) ON service_zones TO litrava_api;
    CREATE TABLE IF NOT EXISTS ops_markets (
      member uuid REFERENCES memberships,
      market text REFERENCES markets,
      PRIMARY KEY (member,market)
    );
    CREATE TABLE IF NOT EXISTS zone_history (
      zone_id uuid REFERENCES simulation_zones,
      revision integer CHECK(revision>0),
      member uuid NOT NULL REFERENCES memberships,
      action text NOT NULL CHECK(action IN ('create','activate','suspend')),
      recorded_at timestamptz NOT NULL,
      request_id uuid NOT NULL UNIQUE,
      evidence text NOT NULL,
      reason text NOT NULL,
      previous text NOT NULL,
      seal text NOT NULL,
      PRIMARY KEY(zone_id,revision)
    );
    CREATE TABLE IF NOT EXISTS coverage_samples (
      token text PRIMARY KEY,
      cohort text NOT NULL,
      zone_id uuid NOT NULL REFERENCES simulation_zones,
      day date NOT NULL,
      segment text NOT NULL CHECK(segment IN ('household','buyer')),
      outcome text NOT NULL
    );
    GRANT SELECT ON ops_markets TO litrava_api;
    GRANT SELECT,INSERT ON zone_history,coverage_samples TO litrava_api;
    GRANT INSERT(zone_id,enabled),UPDATE(enabled) ON simulation_zones TO litrava_api;
    GRANT INSERT(id,ops_parent,created_by,market,lga,neighbourhood,name,boundary,sample_point,preview)
       ON service_zones TO litrava_api;
    """)


def downgrade():
    # Retain evidence. A prior build cannot write these controls.
    op.execute("""
    REVOKE INSERT(zone_id,enabled),UPDATE(enabled) ON simulation_zones FROM litrava_api;
    REVOKE INSERT(id,ops_parent,created_by,market,lga,neighbourhood,name,boundary,sample_point,preview)
       ON service_zones FROM litrava_api;
    REVOKE SELECT,INSERT ON zone_history,coverage_samples FROM litrava_api;
    REVOKE SELECT ON ops_markets FROM litrava_api;
    """)
