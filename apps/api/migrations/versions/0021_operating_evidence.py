"""Local monthly operating evidence. Preserve history on permission rollback."""

from alembic import op

revision = "0021_operating_evidence"
down_revision = "0020_enterprise_access"


def upgrade():
    op.execute("""
    CREATE TABLE IF NOT EXISTS operating_evidence(
        organisation uuid NOT NULL REFERENCES organisations,
        site uuid NOT NULL REFERENCES sites,
        period date NOT NULL CHECK (extract(day FROM period)=1),
        revision int NOT NULL CHECK (revision>0),
        reference text NOT NULL, member uuid NOT NULL REFERENCES memberships,
        recorded timestamptz NOT NULL, payload jsonb NOT NULL, seal text NOT NULL,
        PRIMARY KEY (organisation,site,period,revision),
        UNIQUE (organisation,site,reference)
    );
    CREATE INDEX IF NOT EXISTS operating_source ON operating_evidence(organisation,reference);
    GRANT SELECT,INSERT ON operating_evidence TO litrava_api;
    """)


def downgrade():
    op.execute("REVOKE INSERT ON operating_evidence FROM litrava_api")
