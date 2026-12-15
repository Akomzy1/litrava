"""Local supplier ledgers, review evidence and private reporting."""

from alembic import op

revision = "0010_finance"
down_revision = "0009_delivery"


def upgrade():
    op.execute("""
    CREATE TABLE bills(
        id uuid PRIMARY KEY,
        buyer uuid NOT NULL REFERENCES organisations,
        site uuid NOT NULL,
        supplier uuid NOT NULL REFERENCES supplier_profiles,
        reference text NOT NULL,
        amount_kobo bigint NOT NULL CHECK (amount_kobo>0),
        issued date NOT NULL,
        due date NOT NULL,
        origin text NOT NULL CHECK(origin IN ('direct','marketplace','imported')),
        source_ref text NOT NULL,
        job uuid UNIQUE REFERENCES bookings,
        history uuid UNIQUE REFERENCES historical_items,
        verified boolean NOT NULL,
        version int NOT NULL DEFAULT 1,
        data jsonb NOT NULL DEFAULT '{}',
        UNIQUE(supplier,reference),
        FOREIGN KEY (buyer,site) REFERENCES sites(organisation_id,id)
    );
    CREATE INDEX bills_by_site ON bills(site,issued);
    CREATE TABLE finance_events(
        id uuid PRIMARY KEY, bill uuid NOT NULL REFERENCES bills, revision int NOT NULL,
        actor uuid NOT NULL REFERENCES memberships, party text NOT NULL,
        action text NOT NULL, payload jsonb NOT NULL, recorded timestamptz NOT NULL,
        UNIQUE (bill,revision)
    );
    CREATE TABLE invoice_transfers(
        id uuid PRIMARY KEY, bill uuid NOT NULL REFERENCES bills, reference text NOT NULL UNIQUE,
        amount_kobo bigint NOT NULL CHECK(amount_kobo>0), cleared boolean NOT NULL DEFAULT false,
        version integer NOT NULL DEFAULT 1
    );
    CREATE TABLE applications(
        id uuid PRIMARY KEY, transfer uuid NOT NULL REFERENCES invoice_transfers,
        bill uuid NOT NULL REFERENCES bills, kobo bigint NOT NULL CHECK(kobo<>0),
        reverses uuid UNIQUE REFERENCES applications,
        CHECK ((kobo<0)=(reverses IS NOT NULL))
    );
    CREATE UNIQUE INDEX one_active_posting ON applications(transfer,bill) WHERE reverses IS NULL;
    CREATE TABLE invoice_notices(
        bill uuid REFERENCES bills, member uuid REFERENCES memberships, due_day date NOT NULL,
        kobo bigint NOT NULL CHECK(kobo>0),PRIMARY KEY(bill,member,due_day)
    );
    CREATE TABLE refill_dates(
        site uuid REFERENCES sites,member uuid REFERENCES memberships,next_date date,
        litres int NOT NULL CHECK(litres>0),version int NOT NULL DEFAULT 1,PRIMARY KEY(site,member)
    );
    CREATE TABLE plan_trials(
        organisation uuid REFERENCES organisations, month date NOT NULL,plan text NOT NULL,
        kobo bigint NOT NULL CHECK(kobo>0),actor uuid REFERENCES memberships,
        created timestamptz NOT NULL,PRIMARY KEY(organisation,month)
    );
    CREATE TABLE match_entries(
        bill uuid PRIMARY KEY REFERENCES bills,litres integer NOT NULL CHECK(litres>=0),
        kobo bigint NOT NULL CHECK(kobo>=0),recorded timestamptz NOT NULL
    );
    CREATE TABLE review_files(
        id uuid PRIMARY KEY, bill uuid NOT NULL REFERENCES bills,
        creator uuid NOT NULL REFERENCES memberships, content text NOT NULL CHECK(length(content)<=512),
        checksum text NOT NULL, recorded timestamptz NOT NULL, UNIQUE(bill,checksum)
    );
    GRANT SELECT,INSERT ON bills,finance_events,invoice_transfers,applications,
        invoice_notices,refill_dates,plan_trials,match_entries,review_files TO litrava_api;
    GRANT UPDATE(verified,version,data) ON bills TO litrava_api;
    GRANT UPDATE(cleared,version) ON invoice_transfers TO litrava_api;
    GRANT UPDATE(next_date,litres,version) ON refill_dates TO litrava_api;
    INSERT INTO bills(id,buyer,site,supplier,reference,amount_kobo,issued,due,origin,source_ref,job,verified)
        SELECT b.id,p.buyer,p.site,b.supplier,b.details->>'invoice',
        (b.snapshot->'offer'->>'total_kobo')::bigint,
        (coalesce(e.occurred_at,b.approved_at) AT TIME ZONE 'Africa/Lagos')::date,
        ((b.details->>'due')::timestamptz AT TIME ZONE 'Africa/Lagos')::date,
        CASE WHEN (b.snapshot->'offer'->>'existing')::boolean THEN 'direct' ELSE 'marketplace' END,
        b.details->>'invoice',b.id,true FROM bookings b JOIN procurement_requests p ON p.id=b.request_id
        LEFT JOIN booking_events e ON e.job=b.id AND e.event='Supplier confirmed'
        WHERE b.details ? 'invoice';
    """)


def downgrade():
    raise RuntimeError("Keep private financial and case history intact")
