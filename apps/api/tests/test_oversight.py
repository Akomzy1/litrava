"""M8 integration checks on the rollback-only local PostGIS fixture."""

from datetime import timedelta
from uuid import uuid4

import pytest
from sqlalchemy import text
from test_access import headers, login
from test_bookings import begin, jobs, stock
from test_operations import area, hold, second
from test_procurement import now
from test_relationships import write

from app import journal

pytest_plugins = ("test_access",)
pytestmark = pytest.mark.anyio


async def test_history_and_restricted_followup(client, monkeypatch):
    async with client() as ops, client() as other, client() as buyer:
        await login(ops, 8)
        await second(other)
        await login(buyer, 1)
        report = (await ops.get("operations")).json()
        assert "Paid adoption" in report["metrics"]
        assert not (await other.get("operations")).json()["tickets"]
        issue = next(i for i in report["tickets"] if i["category"] == "Expired credentials")
        path = "operations/tickets/" + issue["id"]
        body = dict(proof="DEMO-REVIEW", confirmed=True, step="claim")
        for c in other, buyer:
            await write(c, path, body, status=403)
        await write(ops, path, dict(body, step="close"), status=409)
        await write(ops, path, dict(body, owner=str(uuid4())), status=422)
        for i, step in enumerate(["claim", "escalate", "close", "reopen"]):
            h = headers(i)
            result = await write(ops, path, dict(body, step=step), i, h=h)
            assert result == await write(ops, path, dict(body, step=step), i, h=h)
        await write(ops, path, dict(body, step="close"), 2, status=412)
        export = (await ops.get("operations/audit")).json()
        history = next(t for t in export["follow_up"] if t["id"] == issue["id"])["history"]
        assert [h["step"] for h in history] == ["claim", "escalate", "close", "reopen"]
        assert history[1]["next_update"] and not history[2]["next_update"]
        assert not client.connection.scalar(
            text("SELECT has_table_privilege('case_steps','UPDATE')")
        )
        with monkeypatch.context() as changed:
            changed.setattr(journal, "CASE_DATA", "jsonb_build_array(c.ticket, 'altered')")
            assert (await ops.get("operations/audit")).status_code == 409
        monkeypatch.setattr(journal, "stamp", lambda *_: "tampered")
        assert (await ops.get("operations/audit")).status_code == 409


async def test_lost_approval_retry_and_suspended_booking(client, monkeypatch):
    monkeypatch.setattr("app.procurement.clock", lambda: now)
    async with client() as b, client() as s, client() as ops:
        _, url, _, body = await begin(b, s)
        h = headers(2)
        for _ in range(3):
            await write(b, url + "/awards", body, 2, 201, h)
        (first,) = await jobs(b)
        await login(ops, 8)
        report = (await ops.get("operations")).json()
        retry = next(t for t in report["tickets"] if t["category"] == "Pending alert")
        ref = "operations/tickets/" + retry["id"]
        notice = dict(step="retry", proof="DEMO-NOTICE", confirmed=True)
        await write(ops, ref, dict(notice, confirmed=False), status=422)
        assert (await jobs(b))[0]["id"] == first["id"]
        key = headers(0)
        for _ in range(2):
            await write(ops, ref, notice, h=key)
        assert (await ops.get("operations")).json()["queues"]["Pending alert"] == 0
        z = await area(ops)
        await write(ops, "operations/zones/" + z["id"], hold)
        for party in [b, s]:
            (job,) = await jobs(party)
            assert job["status"] == "awaiting_supplier" and any(
                "Eligibility changed" in e for e in job["alerts"]
            )
        await write(s, "bookings/" + first["id"] + "/confirm", stock, 1, status=409)
        assert (await ops.get("operations")).json()["queues"]["Eligibility review"] == 1
        assert client.connection.scalar(text("SELECT count(*) FROM bookings")) == 1
        assert (await b.get("ask")).status_code == 200


async def test_encrypted_evidence_and_alert_isolation(client, monkeypatch):
    monkeypatch.setattr("app.procurement.clock", lambda: now)
    async with client() as b, client() as s, client() as other, client() as ops:
        _, url, _, body = await begin(b, s)
        await write(b, url + "/awards", body, 2, 201)
        (j,) = await jobs(b)
        await write(s, "bookings/" + j["id"] + "/confirm", stock, 1)
        blob = client.connection.execute(
            text("SELECT id,content FROM review_files WHERE bill=:id"), {"id": j["id"]}
        ).one()
        assert blob.content.startswith("v1.") and "invoice" not in blob.content
        await login(other, 1)
        assert (await other.get(f"files/{blob.id}")).status_code in (403, 404)
        assert "invoice" in (await b.get(f"files/{blob.id}")).json()["content"]
        await login(ops, 8)
        monkeypatch.setattr("app.procurement.clock", lambda: now + timedelta(hours=4))
        assert len(await jobs(b)) == 1
        assert (await ops.get("operations")).status_code == 200
