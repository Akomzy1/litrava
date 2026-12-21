"""Private simulated assistant and separately reviewed support requests."""

from alembic import op

revision = "0011_assistant"
down_revision = "0010_finance"


def upgrade():
    op.execute("""
 CREATE TABLE ask_threads(
 id uuid PRIMARY KEY, member uuid NOT NULL REFERENCES memberships, organisation uuid NOT NULL REFERENCES organisations,
 site uuid REFERENCES sites, member_version int NOT NULL, user_role text NOT NULL,
 turns jsonb NOT NULL, version int NOT NULL, updated timestamptz NOT NULL);
 CREATE INDEX ask_member ON ask_threads(member,organisation,updated DESC);
 CREATE TABLE ask_cases(
 id uuid PRIMARY KEY, thread uuid NOT NULL REFERENCES ask_threads, topic text NOT NULL,
 record text NOT NULL, supplier uuid REFERENCES organisations, queue text NOT NULL,
 owner uuid REFERENCES memberships, status text NOT NULL, history jsonb NOT NULL,
 version int NOT NULL, updated timestamptz NOT NULL, next_update timestamptz NOT NULL,
 UNIQUE(thread,topic,record));
 GRANT SELECT, INSERT ON ask_threads,ask_cases TO litrava_api;
 GRANT UPDATE(turns,version,updated) ON ask_threads TO litrava_api;
 GRANT UPDATE(status,owner,history,version,updated,next_update) ON ask_cases TO litrava_api;
 """)


def downgrade():
    raise RuntimeError("Assistant history requires a reviewed retention decision before removal.")
