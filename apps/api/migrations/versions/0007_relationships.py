"""Private outbox, relationship scope, immutable terms and selected historical items."""
from alembic import op

revision = "0007_relationships"
down_revision = "0006_session_idle"


def upgrade():
    op.execute("""
    CREATE TABLE signing_authorities (
        member_id uuid PRIMARY KEY REFERENCES memberships,
        authority text NOT NULL,
        created_at timestamptz NOT NULL DEFAULT now()
    );
    CREATE TABLE relationships (
        id uuid PRIMARY KEY,
        buyer uuid NOT NULL REFERENCES organisations,
        supplier uuid NOT NULL REFERENCES supplier_profiles,
        sender uuid NOT NULL REFERENCES signing_authorities,
        recipient uuid NOT NULL REFERENCES signing_authorities,
        accepted_at timestamptz,
        created_at timestamptz NOT NULL DEFAULT now(),
        state text NOT NULL CHECK (state IN ('invited','declined','revoked','expired',
            'checking','connected','disconnected')),
        version integer NOT NULL DEFAULT 1,
        CHECK (buyer<>supplier AND sender<>recipient),
        UNIQUE(id,buyer), UNIQUE(id,buyer,supplier)
    );
    CREATE UNIQUE INDEX one_private_pair ON relationships(buyer,supplier)
      WHERE state IN ('invited','checking','connected');
    CREATE TABLE invitation_outbox (
        relationship_id uuid REFERENCES relationships,
        revision integer NOT NULL,
        contact_digest text NOT NULL,
        nonce uuid NOT NULL UNIQUE,
        token_hash text NOT NULL,
        issued_at timestamptz NOT NULL DEFAULT now(),
        expires_at timestamptz NOT NULL,
        PRIMARY KEY(relationship_id,revision)
    );
    CREATE TABLE relationship_sites (
        relationship_id uuid,
        buyer uuid NOT NULL,
        site_id uuid,
        PRIMARY KEY(relationship_id,site_id),
        FOREIGN KEY(relationship_id,buyer) REFERENCES relationships(id,buyer),
        FOREIGN KEY(buyer,site_id) REFERENCES sites(organisation_id,id)
    );
    CREATE TABLE term_versions (
        id uuid PRIMARY KEY,
        relationship_id uuid NOT NULL,
        site_id uuid NOT NULL,
        revision integer NOT NULL,
        created_by uuid NOT NULL REFERENCES signing_authorities,
        created_at timestamptz NOT NULL DEFAULT now(),
        terms jsonb NOT NULL,
        fingerprint text NOT NULL UNIQUE,
        UNIQUE(relationship_id,site_id,revision),
        UNIQUE(id,fingerprint),
        FOREIGN KEY(relationship_id,site_id) REFERENCES relationship_sites
    );
    CREATE TABLE term_signatures (
        document_id uuid,
        fingerprint text NOT NULL,
        party uuid REFERENCES organisations,
        signer uuid NOT NULL REFERENCES signing_authorities,
        authority text NOT NULL,
        signed_at timestamptz NOT NULL DEFAULT now(),
        PRIMARY KEY(document_id,party),
        FOREIGN KEY(document_id,fingerprint) REFERENCES term_versions(id,fingerprint)
    );
    CREATE TABLE term_holds (
        document_id uuid PRIMARY KEY REFERENCES term_versions,
        recorded_by uuid NOT NULL REFERENCES signing_authorities,
        recorded_at timestamptz NOT NULL DEFAULT now(),
        reason text NOT NULL
    );
    CREATE TABLE historical_items (
        id uuid PRIMARY KEY,
        supplier uuid NOT NULL REFERENCES supplier_profiles,
        buyer uuid NOT NULL REFERENCES organisations,
        reference text NOT NULL,
        amount_kobo bigint NOT NULL CHECK (amount_kobo>0),
        due_on date NOT NULL,
        created_by uuid NOT NULL REFERENCES signing_authorities,
        created_at timestamptz NOT NULL DEFAULT now(),
        relationship_id uuid,
        response text CHECK(response IN ('confirmed','disputed')),
        responded_by uuid REFERENCES signing_authorities,
        responded_at timestamptz,
        version integer NOT NULL DEFAULT 1,
        UNIQUE(supplier,buyer,reference),
        FOREIGN KEY(relationship_id,buyer,supplier) REFERENCES relationships(id,buyer,supplier)
    );
    GRANT SELECT ON signing_authorities TO litrava_api;
    GRANT SELECT,INSERT ON relationships,invitation_outbox,relationship_sites,term_versions,
          term_signatures,term_holds,historical_items TO litrava_api;
    GRANT UPDATE (state,version,accepted_at) ON relationships TO litrava_api;
    GRANT UPDATE (relationship_id,response,responded_by,responded_at,version)
        ON historical_items TO litrava_api;
    """)


def downgrade():
    raise RuntimeError("Preserve private consent and signed records")
