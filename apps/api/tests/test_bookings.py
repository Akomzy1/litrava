"""Exercise the restricted API with explicit fictional actors and a controlled WAT day."""

from datetime import timedelta

import pytest
from test_access import headers, login
from test_procurement import desk, draft, now, plan_for, quote, reviewed
from test_relationships import write

pytest_plugins = ("test_access",)
pytestmark = pytest.mark.anyio
stock = dict(available=True, dispatch_by="2027-01-14T11:00:00Z")
departure = dict(action="depart", eta="2027-01-14T12:00:00Z")


@pytest.fixture(autouse=True)
def freeze(monkeypatch):
    monkeypatch.setattr("app.procurement.clock", lambda: now)


async def jobs(c):
    r = await c.get("bookings")
    assert r.status_code == 200, r.text
    return r.json()


async def preview(b, url, version=2):
    q = (await b.get(url + "/comparison")).json()["offers"][0]
    review = await write(
        b, url + "/preview", dict(offer=q["id"], revision=q["revision"], request_version=version)
    )
    return dict(
        review_token=review["review_token"],
        offer=q["id"],
        revision=q["revision"],
        total_kobo=q["total_kobo"],
        replacement=version > 2,
        confirmed=True,
    )


async def begin(b, s):
    plan = await plan_for(b, 17)
    url = "requests/" + await draft(b, plan)
    await write(b, url + "/rounds", await reviewed(b, plan), 1, 201)
    await login(s, 11)
    row = (await desk(s))["inbox"][0]
    path = f"rounds/{row['round_id']}/quotes"
    await write(s, path, quote(1), status=201)
    await plan_for(b)
    return plan, url, path, await preview(b, url)


async def award(b, s):
    plan, url, path, body = await begin(b, s)
    h = headers(2)
    first = await write(b, url + "/awards", body, 2, 201, h)
    assert first == await write(b, url + "/awards", body, 2, 201, h)
    await write(b, url + "/awards", body, 2, 412)
    await write(s, path, quote(1), 1, 404)
    (book,) = await jobs(b)
    assert book["alerts"] == ["Approval recorded"] and book["total_kobo"] == 76600000
    assert not (await desk(b))["requests"]
    return plan, url, "bookings/" + book["id"]


@pytest.mark.parametrize("accepted", [570, 600])
async def test_fulfilment(client, monkeypatch, accepted):
    async with (
        client() as b,
        client() as s,
        client() as f,
        client() as r,
        client() as ops,
        client() as other,
    ):
        _, _, job = await award(b, s)
        await login(f, 14)
        await plan_for(r, 16)
        await login(ops, 8)
        await login(other, 5)
        assert not await jobs(other)
        assert not (await jobs(s))[0]["location"]
        assert not (await jobs(b))[0]["payee"]
        h = headers(1)
        await write(s, job + "/confirm", stock, 1, h=h)
        await write(s, job + "/confirm", stock, 1, h=h)
        info = (await jobs(b))[0]
        assert info["payee"] and info["payment"] == "unpaid"
        assert not (await jobs(r))[0]["total_kobo"]
        assert not (await jobs(f))[0]["location"]
        assignment = {"team": "Crew A"}
        for c, code in [(b, 409), (ops, 404), (other, 404), (f, 409)]:
            await write(c, job + "/assignments", assignment, 2, code)
        await write(s, job + "/assignments", assignment, 2)
        transfer = dict(reference="DEMO-TEST2211", payee=info["payee"], amount_kobo=76600000)
        await write(b, job + "/payment-reports", dict(transfer, payee="other"), 3, 409)
        await write(b, job + "/payment-reports", transfer, 3)
        await write(s, job + "/milestones", departure, 4, 409)
        await write(s, job + "/receipts", dict(decision="received"), 4, 409)
        await write(f, job + "/receipts", dict(decision="received"), 4)
        await write(s, job + "/milestones", departure, 5)
        await write(
            s, job + "/milestones", dict(action="ticket", ticket="METER-9876", reported_l=600), 6
        )
        monkeypatch.setattr("app.procurement.clock", lambda: now + timedelta(minutes=16))
        assert (await jobs(r))[0]["status"] == "awaiting_receipt"
        assert "Recipient response overdue" in (await ops.get("booking-alerts")).text
        path = job.replace("bookings", "deliveries") + "/responses"
        reply = dict(accepted_l=accepted, issue="none", evidence="", confirmed=True)
        await write(b, path, reply, 7, 409)
        if accepted == 570:
            await write(r, path, reply, 7, 409)
            reply["evidence"] = "DEMO-SHORT30"
        await write(r, path, reply, 7)
        row = (await jobs(b))[0]
        queues = (await ops.get("operations")).json()["queues"]
        assert queues["Payment or volume anomaly"] == int(accepted != 600)
        assert queues["Delivery disputes"] == int(accepted != 600)
        assert row["payment"] == "cleared" and row["short_l"] == 600 - accepted
        assert not row["fee_frozen"]
        assert (row["status"] == "disputed") == (accepted == 570)
        assert row["status"] == ("disputed" if accepted == 570 else "delivered")
        assert ("receipt" in row["details"]) == (accepted == 600)
        assert "reference" not in (await jobs(r))[0]["details"]
        if accepted == 570:
            assert "30 L difference · Assigned to you" in (await ops.get("booking-alerts")).text


async def test_expiry_and_fresh_consent(client, monkeypatch):
    async with client() as b, client() as s, client() as a:
        plan, url, job = await award(b, s)
        monkeypatch.setattr("app.procurement.clock", lambda: now + timedelta(minutes=5))
        await write(s, job + "/confirm", stock, 1, 409)
        assert (await jobs(b))[0]["status"] == "expired"
        assert (await jobs(b))[0]["alerts"].count("Confirmation expired") == 1
        await plan_for(b, 17)
        choice = await reviewed(b, dict(plan, mode="private"))
        await write(b, url + "/rounds", choice, 3, 409)
        await write(b, url + "/rounds", dict(choice, replacement=True), 3, 201)
        assert not (await desk(s))["inbox"]
        await login(a, 5)
        row = (await desk(a))["inbox"][0]
        await write(a, f"rounds/{row['round_id']}/quotes", quote(0), status=201)
        await plan_for(b)
        approval = await preview(b, url, 4)
        assert approval["total_kobo"] == 77100000
        await write(b, url + "/awards", dict(approval, replacement=False), 4, 409)
        await write(b, url + "/awards", approval, 4, 201)
        replacement = (await jobs(a))[0]
        await write(
            b, "bookings/" + replacement["id"] + "/cancel", {"reason": "buyer withdrawal"}, 1
        )
        assert (await jobs(a))[0]["status"] == "cancelled"


async def test_stale_approval(client, monkeypatch):
    async with client() as b, client() as s:
        _, url, path, body = await begin(b, s)
        await write(b, url + "/awards", dict(body, total_kobo=1), 2, 409)
        await write(s, path, quote(1, additional_kobo=5), 1, 201)
        await write(b, url + "/awards", body, 2, 409)
        fresh = await preview(b, url)
        monkeypatch.setattr("app.procurement.clock", lambda: now + timedelta(minutes=2))
        await write(b, url + "/awards", fresh, 2, 409)
        assert not await jobs(b)


async def test_paid_cancellation(client, monkeypatch):
    async with client() as b, client() as s, client() as f, client() as ops:
        plan, url, job = await award(b, s)
        await login(f, 14)
        await login(ops, 8)
        await write(s, job + "/confirm", dict(stock, dispatch_by="2027-01-14T08:05:00Z"), 1)
        info = (await jobs(b))[0]
        await write(
            b,
            job + "/payment-reports",
            dict(reference="DEMO-CASE8877", payee=info["payee"], amount_kobo=76600000),
            2,
        )
        monkeypatch.setattr("app.procurement.clock", lambda: now + timedelta(minutes=16))
        events = (await ops.get("booking-alerts")).text
        assert "Dispatch deadline missed" in events and "Payment confirmation overdue" in events
        await write(f, job + "/receipts", dict(decision="contested"), 3)
        await write(s, job + "/cancel", dict(reason="missed dispatch"), 4)
        choice = dict(await reviewed(b, plan), replacement=True)
        await write(b, url + "/rounds", choice, 3, 409)
        await write(f, job + "/receipts", dict(decision="resolved with buyer"), 5)
        await write(b, url + "/rounds", choice, 3, 409)
        await write(b, job + "/receipts", dict(decision="accept resolution"), 6)
        await write(b, url + "/rounds", choice, 3, 201)


async def test_parallel_awards(isolated, monkeypatch):
    """Two actual PostgreSQL transactions. Only the test's own disposable table copies is removed."""
    import asyncio
    import re
    from uuid import uuid4

    from httpx import ASGITransport, AsyncClient
    from sqlalchemy import event, text

    from app.db import database
    from app.main import create_app

    owner = database(isolated, owner=True)
    db = database(isolated)
    schema = "race_" + uuid4().hex
    tables = (
        "pair_origins",
        "access_audit",
        "commands",
        "sessions",
        "challenges",
        "procurement_requests",
        "procurement_rounds",
        "private_offers",
        "bid_inbox",
        "bookings",
        "approval_reviews",
        "booking_alerts",
        "booking_events",
    )
    with owner.begin() as conn:
        assert conn.execute(
            text(
                "SELECT current_database(),shobj_description(oid,'pg_database') FROM pg_database WHERE datname=current_database()"
            )
        ).one() == ("litrava_test", "Litrava M0 isolated test database")

        for name in tables:
            conn.exec_driver_sql(f"CREATE TABLE {schema}_{name} (LIKE public.{name} INCLUDING ALL)")
            conn.exec_driver_sql(f"GRANT SELECT,INSERT,UPDATE ON {schema}_{name} TO litrava_api")
    try:
        # Redirect the writable relations only. The migration role cannot create schemas.
        pattern = re.compile(r"\b(" + "|".join(tables) + r")\b")

        @event.listens_for(db, "before_cursor_execute", retval=True)
        def path(conn, cursor, statement, parameters, context, executemany):
            return pattern.sub(lambda match: schema + "_" + match[0], statement), parameters

        monkeypatch.setattr("app.main.database", lambda _: db)
        app = create_app(isolated)

        def browser():
            return AsyncClient(
                transport=ASGITransport(app=app),
                base_url="https://127.0.0.1/api/v1/",
                headers={"X-Litrava": "workspace"},
            )

        async with browser() as buyer, browser() as supplier:
            _, url, _, body = await begin(buyer, supplier)
            results = await asyncio.gather(
                *(buyer.post(url + "/awards", json=body, headers=headers(2)) for _ in range(2))
            )
            assert sorted(r.status_code for r in results) == [201, 412], [r.text for r in results]
            assert len(await jobs(buyer)) == 1
            with db.begin() as c:
                assert c.scalar(text("SELECT count(*) FROM bookings")) == 1
                assert c.scalar(text("SELECT count(*) FROM booking_alerts")) == 2
    finally:
        db.dispose()
        with owner.begin() as conn:
            for name in tables:
                conn.exec_driver_sql(f"DROP TABLE {schema}_{name}")
        owner.dispose()


async def test_payee_review_pauses_instructions(client):
    async with client() as b, client() as s, client() as ops:
        _, _, job = await award(b, s)
        await write(s, job + "/confirm", stock, 1)
        alias = (await jobs(b))[0]["payee"]
        await login(ops, 8)
        seller = (await s.get("me")).json()["suppliers"][0]["id"]
        profile = (await ops.get("suppliers/" + seller)).json()
        bank = next(v for v in profile["credentials"] if v["subject"] == "bank")
        endpoint = f"credentials/{bank['id']}/reviews"
        body = dict(
            evidence=bank["number_ref"], decision="suspended", reason="Recheck required", days=90
        )
        await write(s, endpoint, body, bank["version"], 403)
        await write(ops, endpoint, body, bank["version"])
        assert alias and not (await jobs(b))[0]["payee"]
        await write(
            b,
            job + "/payment-reports",
            dict(payee=alias, amount_kobo=76600000, reference="DEMO-NEWBANK"),
            2,
            409,
        )


async def test_duplicate_transfer_does_not_clear(client):
    async with client() as b, client() as s, client() as ops:
        await login(ops, 8)
        for i in range(2):
            _, url, _, body = await begin(b, s)
            await write(b, url + "/awards", body, 2, 201)
            info = next(j for j in await jobs(b) if j["status"] == "awaiting_supplier")
            job = "bookings/" + info["id"]
            await write(s, job + "/confirm", stock, 1)
            alias = next(j for j in await jobs(b) if j["id"] == info["id"])["payee"]
            await write(
                b,
                job + "/payment-reports",
                dict(reference="DEMO-REPLAY", payee=alias, amount_kobo=76600000),
                2,
            )
        assert sorted(j["payment"] for j in await jobs(b)) == ["reported", "unpaid"]
        assert "Duplicate reference" in (await ops.get("booking-alerts")).text
