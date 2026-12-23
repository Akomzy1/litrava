"""M8 destructive restore drill limited to databases created by this invocation."""

import hashlib
import os
import re
import secrets
import shutil
import subprocess
from uuid import uuid4

import psycopg
from alembic.migration import MigrationContext
from alembic.operations import Operations
from alembic.script import ScriptDirectory
from dotenv import dotenv_values
from psycopg import sql
from sqlalchemy import create_engine, text
from sqlalchemy.pool import NullPool

from app import finance
from app.config import ROOT, settings
from app.db import current_head, migrations
from app.journal import evidence_key, verify


def exercise():
    cfg = settings(test=True)
    password = dotenv_values(ROOT / ".env", interpolate=False)["POSTGRES_PASSWORD"]
    base = dict(
        host="127.0.0.1", user="litrava_admin", port=cfg.port, password=password, connect_timeout=20
    )
    created = {}
    key = secrets.token_hex(32)

    def tool(name, db, *flags, data=None):
        binary = ROOT / ".local" / "pgsql" / "bin" / (name + ".exe")
        executable = str(binary) if binary.is_file() else shutil.which(name)
        if not executable:
            raise RuntimeError(f"Missing {name}")
        return subprocess.run(
            [
                executable,
                "-h",
                "127.0.0.1",
                "-p",
                str(cfg.port),
                "-w",
                "-U",
                "litrava_admin",
                "-d",
                db,
                *flags,
            ],
            input=data,
            env={
                "PATH": os.environ["PATH"],
                "PGPASSWORD": password,
                **{n: os.environ[n] for n in ("SystemRoot", "TEMP", "TMP") if n in os.environ},
            },
            check=True,
            stdout=subprocess.PIPE,
            timeout=300,
        ).stdout

    def provision(admin):
        name = "litrava_drill_" + uuid4().hex
        admin.execute(sql.SQL("CREATE DATABASE {} TEMPLATE template0").format(sql.Identifier(name)))
        created[name] = admin.execute(
            "SELECT oid FROM pg_database WHERE datname=%s", (name,)
        ).fetchone()[0]
        admin.execute(sql.SQL("REVOKE ALL ON DATABASE {} FROM PUBLIC").format(sql.Identifier(name)))
        admin.execute(
            sql.SQL("GRANT CONNECT ON DATABASE {} TO litrava_owner,litrava_api").format(
                sql.Identifier(name)
            )
        )
        return name

    def app(db, owner=False):
        assert db in created
        return create_engine(
            cfg.url(owner=owner).set(database=db), poolclass=NullPool, hide_parameters=True
        )

    def snapshot(db):
        with psycopg.connect(**base, dbname=db) as c:
            names = c.execute("""SELECT tablename FROM pg_tables WHERE schemaname='public'
                AND tableowner='litrava_owner' ORDER BY tablename""").fetchall()
            counts = {
                n: c.execute(
                    sql.SQL("select count(*) from {}").format(sql.Identifier(n))
                ).fetchone()[0]
                for (n,) in names
            }
            assert len(counts) > 20 and counts["review_files"] and counts["commands"]
            blobs = []
            for content, checksum in c.execute(
                """SELECT pgp_sym_decrypt(decode(substr(content,4),'base64'),%s),checksum
            FROM review_files ORDER BY id""",
                (evidence_key(cfg.session_secret),),
            ):
                assert hashlib.sha256(content.encode()).hexdigest() == checksum
                blobs.append(checksum)
        with app(db).begin() as conn:
            assert conn.scalar(text("SELECT version_num FROM alembic_version")) == current_head()
            assert not conn.scalar(
                text(
                    "SELECT has_table_privilege('command_journal','UPDATE') OR has_table_privilege('match_entries','INSERT') OR has_table_privilege('sites','SELECT')"
                )
            )
            signed = verify(conn, cfg.session_secret)
            assert signed > 0
            balances = [
                finance.totals(conn, b).outstanding
                for b in conn.execute(text(finance.SQL + "true ORDER BY b.id")).mappings()
            ]
            assert balances and sum(balances) == 50000
            refs = conn.execute(
                text("SELECT member_id,key,result_version FROM commands ORDER BY member_id,key")
            ).all()
            return counts, blobs, balances, refs, signed

    with psycopg.connect(**base, dbname="postgres", autocommit=True) as admin:
        marker = admin.execute(
            "SELECT shobj_description(oid,'pg_database') FROM pg_database WHERE datname='litrava_test'"
        ).fetchone()
        if marker != ("Litrava M0 isolated test database",):
            raise RuntimeError("Unexpected source")
        try:
            source = provision(admin)
            target = provision(admin)
            tool(
                "pg_restore",
                source,
                "--exit-on-error",
                "--single-transaction",
                data=tool("pg_dump", "litrava_test", "-Fc"),
            )
            # Exercise real command journaling, AES evidence and duplicate-command handling.
            from datetime import date
            from types import SimpleNamespace

            from app import journal
            from app.identity import Input, command
            from app.seed import key as seed_id

            member = seed_id("hotel-member")
            bill = uuid4()
            cmd = uuid4()
            req = SimpleNamespace(
                headers={"idempotency-key": str(cmd), "if-match": "0"},
                state=SimpleNamespace(request_id=uuid4()),
                app=SimpleNamespace(state=SimpleNamespace(journal_key=cfg.session_secret)),
            )
            actor = dict(member=member, role="admin")

            def insert(conn):
                conn.execute(
                    text("""INSERT INTO bills(id,buyer,site,supplier,reference,amount_kobo,issued,due,origin,source_ref,verified)
                VALUES(:b,:buyer,:site,:seller,'DEMO-RECOVERY',50000,:today,:today,'direct','DEMO-RESTORE',true)"""),
                    dict(
                        b=bill,
                        buyer=seed_id("hotel"),
                        site=seed_id("hotel-main"),
                        seller=seed_id("supplier"),
                        today=date.today(),
                    ),
                )
                conn.info["evidence_key"] = journal.evidence_key(cfg.session_secret)
                finance.evidence(conn, {"id": bill}, member, {"source": "DEMO-RESTORE"})

            with app(source).begin() as conn:
                command(conn, req, actor, "recovery.sample", bill, 0, Input(), lambda: insert(conn))
            expected = snapshot(source)
            # Only ciphertext is retained between dump and restore. No key or backup file.
            with psycopg.connect(**base, dbname=source, autocommit=True) as vault:
                archive = vault.execute(
                    "SELECT pgp_sym_encrypt_bytea(%s,%s,'cipher-algo=aes256')",
                    (tool("pg_dump", source, "-Fc"), key),
                ).fetchone()[0]
                tool(
                    "pg_restore",
                    target,
                    "--exit-on-error",
                    "--single-transaction",
                    data=vault.execute(
                        "SELECT pgp_sym_decrypt_bytea(%s,%s)", (archive, key)
                    ).fetchone()[0],
                )
            with app(target).begin() as conn:
                for _ in range(2):
                    result = command(
                        conn, req, actor, "recovery.sample", bill, 1, Input(), lambda: insert(conn)
                    )
                    assert result.version == 1
            assert snapshot(target) == expected
            with app(target, True).begin() as conn:
                script = (
                    ScriptDirectory.from_config(migrations()).get_revision(current_head()).module
                )
                assert script.revision == "0021_operating_evidence"
                with Operations.context(MigrationContext.configure(conn)):
                    script.downgrade()
                    assert not conn.scalar(
                        text("SELECT has_table_privilege('litrava_api','operating_evidence','INSERT')")
                    )
                    script.upgrade()
            assert snapshot(target) == expected
            print(
                "PASS encrypted restore",
                len(expected[0]),
                "tables, evidence hashes, signed commands, permission isolation, outstanding kobo",
                sum(expected[2]),
                "two replays, rollback and forward repair",
            )
        finally:
            for name, oid in created.items():
                if re.fullmatch("litrava_drill_[a-f0-9]{32}", name) and admin.execute(
                    "SELECT oid FROM pg_database WHERE datname=%s", (name,)
                ).fetchone() == (oid,):
                    admin.execute(sql.SQL("DROP DATABASE {}").format(sql.Identifier(name)))
            print("Disposable rehearsal databases released")


if __name__ == "__main__":
    exercise()
