"""Exact software terms and scoped simulation history. Keep the old monthly ledger intact."""

from alembic import op

revision = "0018_service_terms"
down_revision = "0017_rehearsal"


def upgrade():
    op.execute("""
    CREATE TABLE IF NOT EXISTS software_terms(
        id uuid PRIMARY KEY, organisation uuid NOT NULL REFERENCES organisations,
        actor uuid NOT NULL REFERENCES memberships, plan text NOT NULL
            CHECK(plan IN ('business','enterprise','enterprise_plus')),
        status text NOT NULL CHECK(status IN ('trial','paid','pilot','pending','cancelled','suspended','draft')),
        started timestamptz NOT NULL, expires timestamptz NOT NULL CHECK(started < expires),
        confirmed_at timestamptz, version integer NOT NULL CHECK(version>0),
        sites uuid[] NOT NULL, people uuid[] NOT NULL, site_limit int NOT NULL CHECK(site_limit>0),
        seat_limit int NOT NULL CHECK(seat_limit>0), contract_ref text, channel text NOT NULL,
        cancellation boolean NOT NULL DEFAULT false, legacy_month date,
        UNIQUE(organisation,legacy_month), UNIQUE(organisation,version),
        CHECK(plan <> 'enterprise_plus' OR nullif(trim(contract_ref),'') IS NOT NULL)
    );
    CREATE INDEX IF NOT EXISTS software_dates ON software_terms(organisation,started,expires);
    CREATE TABLE IF NOT EXISTS software_events(
        organisation uuid REFERENCES organisations, version int CHECK(version>0),
        actor uuid NOT NULL REFERENCES memberships, operation text NOT NULL,
        recorded timestamptz NOT NULL, payload jsonb NOT NULL,
        PRIMARY KEY(organisation,version)
    );
    CREATE TABLE IF NOT EXISTS software_reports(
        id uuid PRIMARY KEY, organisation uuid NOT NULL REFERENCES organisations,
        site uuid NOT NULL REFERENCES sites, actor uuid NOT NULL REFERENCES memberships,
        term uuid NOT NULL REFERENCES software_terms, created timestamptz NOT NULL, result jsonb NOT NULL
    );
    CREATE TABLE IF NOT EXISTS software_notices(
        term uuid REFERENCES software_terms, days int CHECK(days in (0,7,14)),
        due timestamptz NOT NULL, PRIMARY KEY(term,days)
    );
    INSERT INTO software_terms(id,organisation,actor,plan,status,started,expires,confirmed_at,
        version,sites,people,site_limit,seat_limit,contract_ref,channel,legacy_month)
    SELECT gen_random_uuid(),organisation,actor,plan,
        CASE WHEN status='simulated' THEN 'paid' ELSE status END, started,expires,
        CASE WHEN status IN ('trial','simulated') AND EXISTS (
          SELECT 1 FROM buyer_plan_events e WHERE e.organisation=p.organisation AND e.month=p.month
          AND e.version=1 AND e.snapshot->>'plan'=p.plan
          AND (e.snapshot->>'started')::timestamptz=p.started
          AND (e.snapshot->>'expires')::timestamptz=p.expires
        ) THEN started END,
        (max(version) OVER (PARTITION BY organisation)+row_number() OVER
          (PARTITION BY organisation ORDER BY month))::int,sites,people,site_limit,seat_limit,
        contract_ref,'legacy',month FROM buyer_plans p ON CONFLICT DO NOTHING;
    INSERT INTO software_events SELECT organisation,version,actor,'legacy',started,to_jsonb(t)
        FROM software_terms t WHERE legacy_month IS NOT NULL ON CONFLICT DO NOTHING;
    INSERT INTO software_notices SELECT id,d,expires-d*interval '24 hours'
        FROM software_terms CROSS JOIN unnest(ARRAY[0,7,14]) d WHERE confirmed_at IS NOT NULL
        AND expires-d*interval '24 hours'>greatest(confirmed_at,started,now()) ON CONFLICT DO NOTHING;
    GRANT SELECT,INSERT ON software_terms,software_events,software_notices,software_reports TO litrava_api;
    GRANT UPDATE(sites,people,status,confirmed_at,version,cancellation) ON software_terms TO litrava_api;
    REVOKE INSERT ON buyer_plans,buyer_plan_events FROM litrava_api;
    REVOKE UPDATE(sites,people,status,version) ON buyer_plans FROM litrava_api;
    """)


def downgrade():
    # Preserve evidence, fail closed and permit forward repair.
    op.execute("""
    REVOKE INSERT ON software_terms,software_events,software_notices,software_reports FROM litrava_api;
    REVOKE UPDATE(sites,people,status,confirmed_at,version,cancellation) ON software_terms FROM litrava_api;
    """)
