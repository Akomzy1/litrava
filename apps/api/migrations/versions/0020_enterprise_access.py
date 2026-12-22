"""Simulation-only grants, revocations and individual local invitation outcomes."""

from alembic import op

revision = "0020_enterprise_access"
down_revision = "0019_finance_close"


def upgrade():
    op.execute("""
    CREATE TABLE IF NOT EXISTS close_audit_grants (
        id uuid PRIMARY KEY, organisation uuid NOT NULL, site uuid NOT NULL,
        period date NOT NULL, revision integer NOT NULL, document text NOT NULL,
        issuer uuid NOT NULL REFERENCES memberships, issuer_version integer NOT NULL,
        viewer uuid NOT NULL REFERENCES memberships, viewer_version integer NOT NULL,
        issued timestamptz NOT NULL, expires timestamptz NOT NULL,
        CHECK(issuer<>viewer AND expires>issued AND expires<=issued+interval '168 hours'),
        FOREIGN KEY(organisation,site,period,revision)
          REFERENCES enterprise_closes(organisation,site,period,revision)
    );
    CREATE INDEX IF NOT EXISTS close_audit_scope ON close_audit_grants(organisation,site,viewer);
    CREATE TABLE IF NOT EXISTS close_audit_revocations (
        grant_id uuid PRIMARY KEY REFERENCES close_audit_grants,
        actor uuid NOT NULL REFERENCES memberships, revoked timestamptz NOT NULL
    );
    CREATE TABLE IF NOT EXISTS private_invite_batches (
        id uuid PRIMARY KEY, organisation uuid NOT NULL REFERENCES organisations,
        site uuid NOT NULL REFERENCES sites, actor uuid NOT NULL REFERENCES memberships,
        created timestamptz NOT NULL, digest text NOT NULL, outcomes jsonb NOT NULL
    );
    CREATE TABLE IF NOT EXISTS private_invite_messages (
        organisation uuid NOT NULL REFERENCES organisations, contact text NOT NULL,
        batch uuid NOT NULL REFERENCES private_invite_batches, expires timestamptz NOT NULL,
        message text NOT NULL, PRIMARY KEY(organisation,contact)
    );
    GRANT SELECT,INSERT ON close_audit_grants,close_audit_revocations,
        private_invite_batches,private_invite_messages TO litrava_api;
    """)


def downgrade():
    op.execute("""REVOKE INSERT ON close_audit_grants,close_audit_revocations,
        private_invite_batches,private_invite_messages FROM litrava_api""")
