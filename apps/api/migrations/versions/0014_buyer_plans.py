"""Retire billing writes. Retain historical evidence across code rollbacks."""
from alembic import op

revision = "0014_buyer_plans"
down_revision = "0013_diesel_review"


def upgrade():
    op.execute("""
    REVOKE INSERT ON match_entries,plan_trials,trial_exits FROM litrava_api;
    CREATE TABLE IF NOT EXISTS buyer_plans(
      organisation uuid NOT NULL REFERENCES organisations, month date NOT NULL,
      plan text NOT NULL CHECK(plan IN ('business','enterprise','enterprise_plus')),
      site_limit int NOT NULL CHECK(site_limit>0), seat_limit int NOT NULL CHECK(seat_limit>0),
      sites uuid[] NOT NULL, people uuid[] NOT NULL,
      actor uuid NOT NULL REFERENCES memberships, started timestamptz NOT NULL,
      expires timestamptz NOT NULL CHECK(expires>started),
      version integer NOT NULL DEFAULT 1, status text NOT NULL DEFAULT 'trial'
        CHECK(status IN ('trial','simulated','suspended','cancelled','draft')),
      contract_ref text, PRIMARY KEY (organisation,month),
      CHECK(plan <> 'enterprise_plus' OR nullif(trim(contract_ref),'') IS NOT NULL),
      CHECK(cardinality(sites)<=site_limit AND cardinality(people)<=seat_limit)
    );
    CREATE TABLE IF NOT EXISTS buyer_plan_events(
      organisation uuid, month date, version integer, actor uuid NOT NULL REFERENCES memberships,
      snapshot jsonb NOT NULL, recorded timestamptz DEFAULT now(),
      PRIMARY KEY(organisation,month,version),
      FOREIGN KEY(organisation,month) REFERENCES buyer_plans(organisation,month)
    );
    GRANT SELECT,INSERT ON buyer_plans,buyer_plan_events TO litrava_api;
    GRANT UPDATE(sites,people,status,version) ON buyer_plans TO litrava_api;
    """)


def downgrade():
    # Roll back access without deleting evidence or restoring retired writes.
    op.execute("REVOKE ALL ON buyer_plans,buyer_plan_events FROM litrava_api")
    op.execute("REVOKE UPDATE(sites,people,status,version) ON buyer_plans FROM litrava_api")
