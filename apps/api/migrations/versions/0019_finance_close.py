"""Buyer-private, append-only period decisions and source identities."""

from alembic import op

revision = "0019_finance_close"
down_revision = "0018_service_terms"


def upgrade():
    op.execute("""
    CREATE TABLE IF NOT EXISTS enterprise_closes (
        organisation uuid NOT NULL REFERENCES organisations,
        site uuid NOT NULL REFERENCES sites,
        period date NOT NULL CHECK (extract(day FROM period)=1),
        revision integer NOT NULL CHECK(revision>0),
        member uuid NOT NULL REFERENCES memberships,
        event text NOT NULL,
        recorded timestamptz NOT NULL,
        snapshot jsonb NOT NULL,
        seal text NOT NULL,
        PRIMARY KEY (organisation,site,period,revision)
    );
    CREATE TABLE IF NOT EXISTS enterprise_sources (
        organisation uuid NOT NULL,
        site uuid NOT NULL,
        period date NOT NULL,
        revision integer NOT NULL,
        source text NOT NULL,
        PRIMARY KEY (organisation,source),
        FOREIGN KEY (organisation,site,period,revision)
            REFERENCES enterprise_closes(organisation,site,period,revision)
    );
    GRANT SELECT, INSERT ON enterprise_closes, enterprise_sources TO litrava_api;
    """)


def downgrade():
    op.execute("REVOKE INSERT ON enterprise_closes, enterprise_sources FROM litrava_api")
