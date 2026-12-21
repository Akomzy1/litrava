"""Append-only evidence of successful commands and blocked simulation probes."""

import hashlib
import hmac
import json
from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy import text


def stamp(secret, payload):
    data = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hmac.new(secret.encode(), ("command/v1/" + data).encode(), hashlib.sha256).hexdigest()


# Normalise all instants independently of the database session's time zone.
CASE_DATA = """
    jsonb_build_array(c.ticket,c.revision,c.zone,c.category,c.owner,c.step,c.proof,
        c.at_time AT TIME ZONE 'UTC',c.next_update AT TIME ZONE 'UTC',c.request_id,
        c.opened AT TIME ZONE 'UTC')
"""


def record(conn, request, a, operation, subject, version, key, details=None, source="workspace"):
    # The membership row is locked by actor for the entire transaction.
    tail = conn.execute(
        text("""SELECT seq,seal FROM command_journal WHERE member=:member
        ORDER BY seq DESC LIMIT 1"""),
        dict(member=a["member"]),
    ).first()
    seq = tail.seq + 1 if tail else 1
    data = dict(
        member=str(a["member"]),
        seq=seq,
        previous=tail.seal if tail else "",
        role=a["role"],
        source=source,
        request_id=str(request.state.request_id),
        subject=str(subject) if subject else None,
        operation=operation,
        version=version,
        command=str(key),
        recorded_at=datetime.now(timezone.utc).isoformat(),
        details=details or {},
    )
    if operation.startswith("desk."):
        data["case"] = conn.execute(
            text(f"SELECT {CASE_DATA} FROM case_steps c WHERE c.request_id=:request_id"),
            {"request_id": request.state.request_id},
        ).scalar_one()
    seal = stamp(request.app.state.journal_key, data)
    conn.execute(
        text("""INSERT INTO command_journal(member,seq,entry,seal)
        VALUES(:member,:seq,CAST(:entry AS jsonb),:seal)"""),
        dict(member=a["member"], seq=seq, entry=json.dumps(data), seal=seal),
    )


def verify(conn, secret):
    chains = {}
    # Use one snapshot to reject missing, extra or altered follow-up records.
    for member, seq, data, seal, step in conn.execute(
        text(f"""
            SELECT j.member,j.seq,j.entry,j.seal,
                CASE WHEN c.ticket IS NOT NULL THEN {CASE_DATA} END
            FROM command_journal j FULL JOIN case_steps c
              ON j.entry->>'request_id'=c.request_id::text
              AND j.entry->>'operation' LIKE 'desk.%'
            ORDER BY j.member,j.seq
        """)
    ):
        number, previous = chains.get(member, (0, ""))
        if (
            not data
            or data.get("case") != step
            or data["member"] != str(member)
            or seq != number + 1
            or data["seq"] != seq
            or data["previous"] != previous
            or not hmac.compare_digest(seal, stamp(secret, data))
        ):
            raise HTTPException(409, "Audit verification failed. Pause and investigate.")
        chains[member] = (seq, seal)
    return sum(n for n, _ in chains.values())


def evidence_key(secret):
    return hmac.new(secret.encode(), b"review-file/v1", hashlib.sha256).hexdigest()
