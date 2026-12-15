"""M4. Local bookings, immutable approvals, evidence, events and deduplicated notices."""

from alembic import op

revision = "0009_delivery"
down_revision = "0008_procurement"


def upgrade():
    op.execute("""
    CREATE TABLE site_approvers(
        site uuid REFERENCES sites, member uuid REFERENCES memberships,
        PRIMARY KEY(site,member)
    );
    CREATE TABLE approval_reviews(
        token_hash text PRIMARY KEY, request_id uuid NOT NULL REFERENCES procurement_requests,
        member uuid NOT NULL REFERENCES memberships, offer uuid NOT NULL REFERENCES private_offers,
        fingerprint text NOT NULL, valid_until timestamptz NOT NULL
    );
    CREATE TABLE bookings(
        id uuid PRIMARY KEY, request_id uuid NOT NULL REFERENCES procurement_requests,
        round_id uuid NOT NULL UNIQUE REFERENCES procurement_rounds,
        proof text NOT NULL UNIQUE REFERENCES approval_reviews,
        supplier uuid NOT NULL REFERENCES supplier_profiles, recipient uuid NOT NULL REFERENCES memberships,
        snapshot jsonb NOT NULL, approved_at timestamptz NOT NULL, confirm_by timestamptz NOT NULL,
        status text NOT NULL CHECK (status IN ('awaiting_supplier','booked','in_transit',
          'awaiting_receipt','delivered','disputed','expired','cancelled')),
        payment text NOT NULL CHECK (payment IN ('unpaid','reported','cleared','contested','resolved')),
        details jsonb NOT NULL DEFAULT '{}', version integer NOT NULL DEFAULT 1,
        previous uuid REFERENCES bookings, CHECK (confirm_by>approved_at)
    );
    CREATE UNIQUE INDEX one_booking ON bookings(request_id)
        WHERE status NOT IN ('expired','cancelled') OR payment NOT IN ('unpaid','resolved');
    CREATE INDEX pending_expiry ON bookings(confirm_by) WHERE status='awaiting_supplier';
    CREATE INDEX supplier_jobs ON bookings(supplier,approved_at);
    CREATE TABLE booking_events(
        job uuid REFERENCES bookings, version int, member uuid REFERENCES memberships,
        event text NOT NULL, data jsonb NOT NULL, occurred_at timestamptz NOT NULL,
        PRIMARY KEY(job,version)
    );
    CREATE TABLE booking_alerts(
        job uuid REFERENCES bookings, audience text NOT NULL, event text NOT NULL,
        created_at timestamptz NOT NULL, PRIMARY KEY(job,audience,event)
    );
    CREATE TABLE transfer_refs(
        reference text PRIMARY KEY, job uuid UNIQUE NOT NULL REFERENCES bookings,
        amount_kobo bigint NOT NULL CHECK(amount_kobo>0), reported_at timestamptz NOT NULL
    );
    CREATE TABLE delivery_cases(
        job uuid PRIMARY KEY REFERENCES bookings, difference_l int NOT NULL,
        problem text NOT NULL, evidence text NOT NULL, opened_at timestamptz NOT NULL,
        fee_frozen boolean NOT NULL CHECK(fee_frozen)
    );
    GRANT SELECT ON site_approvers TO litrava_api;
    GRANT SELECT, INSERT ON approval_reviews,bookings,booking_events,booking_alerts,
        transfer_refs,delivery_cases TO litrava_api;
    GRANT UPDATE(version,status,payment,details) ON bookings TO litrava_api;
    GRANT UPDATE(plan) ON procurement_requests TO litrava_api;
    """)


def downgrade():
    raise RuntimeError("Retain approvals, delivery evidence and payment records")
