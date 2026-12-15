"""Expire unattended workspaces independently of background reads."""
from alembic import op

revision = "0006_session_idle"
down_revision = "0005_private_sites"


def upgrade():
    op.execute("ALTER TABLE sessions ADD COLUMN last_action timestamptz NOT NULL DEFAULT now()")
    op.execute("GRANT UPDATE (last_action) ON sessions TO litrava_api")


def downgrade():
    raise RuntimeError("Retain idle expiry")
