"""Queue follow-up, local notice retries and a signed journal of material commands."""

from alembic import op
from sqlalchemy import text

from app.config import settings
from app.journal import evidence_key

revision = "0017_rehearsal"
down_revision = "0016_zone_reviewer"


def upgrade():
    op.execute("""
    CREATE TABLE IF NOT EXISTS command_journal (
        member uuid REFERENCES memberships, seq bigint CHECK(seq>0),
        entry jsonb NOT NULL,seal text NOT NULL,
        PRIMARY KEY(member,seq)
    );
    CREATE UNIQUE INDEX IF NOT EXISTS journal_action ON command_journal(member,(entry->>'command'));
    CREATE TABLE IF NOT EXISTS case_steps (
        ticket uuid,revision int CHECK(revision>0),zone uuid NOT NULL REFERENCES simulation_zones,
        category text NOT NULL,owner uuid NOT NULL REFERENCES memberships,
        step text NOT NULL CHECK(step IN ('claim','escalate','close','reopen','retry')),
        proof text NOT NULL,at_time timestamptz NOT NULL,next_update timestamptz,
        request_id uuid UNIQUE NOT NULL, opened timestamptz NOT NULL, PRIMARY KEY(ticket,revision)
    );
    GRANT SELECT,INSERT ON command_journal,case_steps TO litrava_api;
    ALTER TABLE review_files DROP CONSTRAINT IF EXISTS review_files_content_check;
    """)
    op.get_bind().execute(
        text("""
    UPDATE review_files SET content='v1.' || encode(pgp_sym_encrypt(content,:key,'cipher-algo=aes256'),'base64')
    WHERE left(content,3)<>'v1.'"""),
        {"key": evidence_key(settings().session_secret)},
    )
    op.execute("""ALTER TABLE review_files ADD CONSTRAINT review_files_content_check
        CHECK(left(content,3)='v1.' AND length(content)<=4096)""")


def downgrade():
    # Preserve journals, encrypted objects and grants needed for forward repair.
    # Prior builds must not accept encrypted data as plain evidence.
    op.execute("REVOKE INSERT ON command_journal,case_steps FROM litrava_api")
