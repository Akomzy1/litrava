"""Keep independent area review separate from the finance and credential desks."""
from alembic import op

revision = "0016_zone_reviewer"
down_revision = "0015_operations"


def upgrade():
    op.execute("""
    ALTER TABLE zone_history ADD COLUMN IF NOT EXISTS role text NOT NULL DEFAULT 'reviewer'
        CHECK(role IN ('reviewer','zone_reviewer'));
    UPDATE memberships m SET role='zone_reviewer', version=m.version+1
        FROM users u, organisations o WHERE m.user_id=u.id AND u.alias='area-reviewer-demo'
        AND o.id=m.organisation_id AND o.kind='operations' AND m.role='reviewer'
        AND m.created_by='seed';
    INSERT INTO ops_markets(member,market)
        SELECT m.id,'ng-la' FROM memberships m JOIN users u ON m.user_id=u.id
        JOIN organisations o ON o.id=m.organisation_id
        WHERE u.alias IN ('reviewer-demo','area-reviewer-demo') AND m.created_by='seed'
        AND o.kind='operations' AND m.revoked_at IS NULL AND NOT m.invited
        AND EXISTS(SELECT 1 FROM markets WHERE code='ng-la') ON CONFLICT DO NOTHING;
    """)


def downgrade():
    # Never promote a restricted reviewer or discard signed events on rollback.
    pass
