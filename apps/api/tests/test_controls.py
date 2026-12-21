"""Pre-M7 diesel controls exercised through the restricted API."""

import hashlib
import json

import pytest
from fastapi import HTTPException
from sqlalchemy import text
from test_access import headers, login
from test_bookings import award, departure, jobs, preview, stock
from test_finance import current, event, pay, remedy, setup
from test_finance import desk as finance_desk
from test_procurement import desk, draft, now, plan_for, quote, reviewed
from test_relationships import BUYER, SUPPLIER, YES, board, link, terms, write

from app.bookings import reserve
from app.domain.terms import Terms, restriction

pytestmark = pytest.mark.anyio
pytest_plugins = ("test_access",)


@pytest.fixture(autouse=True)
def clock(monkeypatch):
    monkeypatch.setattr("app.procurement.clock", lambda: now)


async def account(c):
    res = await c.get("reconciliation")
    assert res.status_code == 200, res.text
    return res.json()[0]


def selection(view):
    return dict(invoice=view["rows"][0]["id"], snapshot=view["snapshot"], confirmed=True)


async def record(c, action, reference, status=200, **fields):
    view = await account(c)
    return await write(
        c,
        "reconciliation/events",
        dict(**selection(view), action=action, reference=reference, **fields),
        view["version"],
        status,
    )


@pytest.mark.parametrize("prior", [False, True])
async def test_crossed_and_terms(client, prior):
    async with client() as b, client() as s:
        a = await login(b, 1)
        await login(s, 5)
        site = a["sites"][0]["id"]
        await write(b, "invitations", dict(**SUPPLIER, sites=[site]), status=201)
        await write(s, "invitations", dict(**BUYER, sites=[]), status=201)
        row = await link(s)
        if prior:
            client.connection.execute(
                text("""INSERT INTO pair_origins (buyer,supplier,source)
            SELECT buyer,supplier,'marketplace' FROM relationships WHERE id=:r"""),
                dict(r=row["id"]),
            )
        assert len((await board(b))["links"]) == 1 and len(set(row["directions"])) == 2
        assert row["state"] == "invited"
        await write(
            s,
            f"invitations/{row['id']}/respond",
            dict(**YES, proof=row["proof"], choice="accept", sites=[]),
            row["version"],
        )
        if prior:
            assert "free participation" in (await link(b))["source"]
            assert (await b.get("booking-alerts")).status_code == 404
            async with client() as ops:
                await login(ops, 8)
                queue = (await ops.get("booking-alerts")).json()
                assert any(
                    row["id"][:8].upper() in item and "free participation" in item for item in queue
                )
                assert "Palm Quay" not in str(queue)
            assert (
                client.connection.scalar(
                    text(
                        "SELECT count(*) FROM pair_origins WHERE disputed AND source='marketplace'"
                    )
                )
                == 1
            )
        else:
            assert (await link(b))["source"] == "existing"
        for payment in ["net15", "net45", "net60", "net90", "custom"]:
            t = Terms(
                **terms(
                    site,
                    payment=payment,
                    due_days=22 if payment == "custom" else 0,
                    deposit_kobo=100,
                    rebate_kobo=90,
                    penalty_kobo=80,
                )
            )
            assert restriction(t, now.date())


async def test_maker_cannot_award(client):
    async with client() as b, client() as s:
        plan = await plan_for(b)
        assert (await desk(b))["private_default"]
        path = "requests/" + await draft(b, plan)
        await write(b, path + "/rounds", await reviewed(b, plan), 1, 201)
        await login(s, 11)
        row = (await desk(s))["inbox"][0]
        await write(s, f"rounds/{row['round_id']}/quotes", quote(1), status=201)
        body = await preview(b, path)
        assert not body["review_token"]
        await write(b, path + "/awards", dict(body, review_token="0" * 64), 2, 403)


async def test_bilateral(client):
    async with client() as b, client() as s, client() as recipient, client() as other:
        data = await setup(b, s)
        data["amount_kobo"] = 1300000000
        await write(s, "invoices", data, status=201)
        await record(b, "confirm", "EARLY", 409)
        await event(b, await current(b), "verify")
        await plan_for(recipient, 16)
        await login(other, 4)
        stale = selection(await account(b))
        await write(other, "reconciliation/export", stale, status=404)
        await write(recipient, "reconciliation/export", stale, status=403)
        assert not (await account(recipient))["totals"]
        line = dict(litres=10000, rate=130000)
        await record(b, "purchase", "PO-1", **line)
        await record(s, "line", "INV-1", 409, **line, tax=1)
        await record(s, "line", "INV-1", **line)
        await record(b, "drop", "GRN-1", 403, litres=5000)
        await record(recipient, "drop", "GRN-1", litres=5000)
        await record(recipient, "drop", "GRN-1", 409, litres=5000)
        await record(recipient, "drop", "GRN-2", litres=4500, rejected=500)
        view = await account(b)
        assert "650,000.00" in str(view)
        assert view["snapshot"] == (await account(s))["snapshot"]
        await write(b, "reconciliation/export", stale, status=409)
        h = headers(view["version"])
        signed = dict(**selection(view), action="confirm", reference="BUYER-1")
        for _ in range(2):
            await write(b, "reconciliation/events", signed, h=h)
        await record(s, "difference", "FIN-1")
        assert (await account(b))["status"] == "Difference flagged"
        await record(s, "confirm", "FIN-2")
        assert (await account(b))["status"] == "Both confirmed"
        export = await write(s, "reconciliation/export", selection(view))
        assert hashlib.sha256(export["statement"].encode()).hexdigest() == view["snapshot"]
        assert len(json.loads(export["decisions"])) == 3
        await event(b, await current(b), "challenge", kobo=65000000, evidence="DEMO-MISSING")
        view = await account(b)
        assert view["status"] == "Awaiting both parties" and "escalate by" in str(view)
        assert view["totals"]["collectible"] == 1235000000


@pytest.mark.parametrize("refund", [True, False])
async def test_adjust(client, refund):
    async with client() as b, client() as s, client() as ops:
        data = await setup(b, s)
        await login(ops, 8)
        await write(s, "invoices", data, status=201)
        await event(b, await current(b), "verify")
        if refund:
            match = await pay(b, s, data["amount_kobo"], "DEMO-PAYMENT")
            await write(s, "allocations", match, (await current(s))["version"])
        await event(b, await current(b), "challenge", kobo=5000, evidence="DEMO-CHECK")
        await remedy(b, s, ops, 5000)
        target = data["reference"] if refund else (await current(b))["credit_note"]
        kind = "refund" if refund else "reverse"
        await record(s, kind, "PROP-1", 409, target=target, amount=5001)
        await record(s, kind, "PROP-1", target=target, amount=5000)
        await record(s, "approve", "BAD", 403, target="PROP-1")
        await record(b, "approve", "OK-1", target="PROP-1")
        await record(b, "approve", "OK-2", 403, target="PROP-1")
        totals = (await account(s))["totals"]
        assert totals["returned" if refund else "credits"] == (5000 if refund else 0)
        assert not totals["excess"]


async def test_award_pack(client):
    async with client() as b, client() as s, client() as fin:
        _, _, job = await award(b, s)
        await login(fin, 14)
        await write(s, job + "/confirm", stock, 1)
        view = await account(b)
        assert view["snapshot"] == (await account(fin))["snapshot"]
        pack = await write(fin, "reconciliation/export", selection(view))
        assert "Approval recorded" in pack["statement"]
        assert "previous_total" not in pack["statement"] and "monthly_kobo" not in pack["statement"]


async def test_scope_expiry(client):
    async with client() as c:
        current = await login(c, 3)
        site = current["sites"][0]
        assert all(site[k] for k in ("asset", "region", "centre"))
        client.connection.execute(
            text("""WITH expired AS
            (DELETE FROM site_grants WHERE site_id=:s AND role='approver' RETURNING *)
            INSERT INTO site_grants(organisation_id,member_id,site_id,role,created_by,delegated_until)
            SELECT organisation_id,member_id,site_id,role,created_by,now()-interval '1 day' FROM expired"""),
            dict(s=site["id"]),
        )
        for url in ("me", "procurement", "reconciliation", "ask"):
            assert (await c.get(url)).status_code in (401, 403)


async def test_split_order(client):
    async with client() as b, client() as s:
        await award(b, s)
        buyer = client.connection.scalar(text("SELECT buyer FROM procurement_requests LIMIT 1"))
        data = dict(
            offer=dict(total_kobo=40000000),
            controls=dict(monthly_kobo=100000000, ceiling_kobo=50000000),
        )
        with pytest.raises(HTTPException, match="shared monthly limit"):
            reserve(client.connection, dict(buyer=buyer), data, now)
        data["offer"]["total_kobo"] = 10000000
        reserve(client.connection, dict(buyer=buyer), data, now)


async def test_trial_expiry_and_opening(client, monkeypatch):
    """Trial fees and rollover cannot paywall reconciliation or alter diesel balances."""
    async with client() as b, client() as s, client() as ops:
        data = await setup(b, s)
        await login(ops, 8)
        await write(s, "invoices", data, status=201)
        await event(b, await current(b), "verify")
        original = await account(b)
        for c in (b, s):
            await write(c, "reconciliation/export", selection(original))
            await write(c, "subscriptions",
                        dict(plan="Enterprise", month="2027-01", confirmed=True),
                        status=201 if c is b else 403)
            assert (await account(c))["snapshot"] == original["snapshot"]
        match = await pay(b, s, 50000, "DEMO-ROLLED")
        await write(s, "allocations", match, (await current(s))["version"])
        for c in (b, s):
            before = await account(c)
            assert not (await finance_desk(c))["subscriptions_kobo"]
            if c is s:
                await write(c, "subscriptions/downgrade", dict(month="2027-01", confirmed=True), 1, 403)
                await write(c, "reconciliation/export", selection(before))
                continue
            cmd = dict(month="2027-01", confirmed=True)
            await write(c, "subscriptions/downgrade", cmd, 0, 412)
            h = headers(1)
            for _ in range(2):
                await write(c, "subscriptions/downgrade", cmd, h=h)
            await write(c, "subscriptions/downgrade", cmd, 1, 412)
            report = await finance_desk(c)
            assert report["trial_ended"] and not report["subscriptions_kobo"]
            await write(c, "reconciliation/export", selection(before))
        assert client.connection.scalar(text("SELECT count(*) FROM buyer_plan_events")) == 2
        monkeypatch.setattr("app.procurement.clock", lambda: now.replace(month=2))
        after = await account(b)
        assert after["totals"]["opening"] == data["amount_kobo"] - 50000
        assert after["totals"]["allocated"] == after["totals"]["billed"] == 0
        for c in (b, s):
            await write(c, "reconciliation/export", selection(after))
        await event(b, await current(b), "challenge", kobo=9000, evidence="DEMO-CHECK")
        await remedy(b, s, ops, 9000)
        after = await account(s)
        assert after["totals"]["credits"] == 9000
        assert after["totals"]["outstanding"] == after["totals"]["opening"] - 9000
        await write(
            b,
            "subscriptions",
            dict(plan="Business", month="2027-02", confirmed=True),
            status=201,
        )
        for c in (b, s):
            assert (await account(c))["snapshot"] == after["snapshot"]
            await write(c, "reconciliation/export", selection(after))


@pytest.mark.parametrize("decision", ["existing", "marketplace"])
async def test_origin_decision(client, decision):
    from app.relationships import record_origin

    async with client() as b, client() as s, client() as ops:
        a = await login(b, 1)
        await login(s, 5)
        await login(ops, 8)
        await write(b, "invitations", dict(**SUPPLIER, sites=[a["sites"][0]["id"]]), status=201)
        row = await link(s)
        pair = client.connection.execute(
            text("SELECT buyer,supplier FROM relationships WHERE id=:id"), dict(id=row["id"])
        ).one()
        record_origin(client.connection, *pair, "marketplace")
        await write(
            s,
            f"invitations/{row['id']}/respond",
            dict(**YES, proof=row["proof"], choice="accept", sites=[]),
            row["version"],
        )
        assert "human review" in (await link(b))["source"]
        assert (await b.get("origin-reviews")).status_code == 404
        (case,) = (await ops.get("origin-reviews")).json()
        assert case["first_source"] == "marketplace" and not {
            "buyer",
            "supplier",
            "amount",
        }.intersection(case)
        path = "origin-reviews/" + case["id"]
        body = dict(
            confirmed=True,
            evidence="DEMO-PROOF",
            decision=decision,
            rationale="prior agreement verified"
            if decision == "existing"
            else "first introduction verified",
        )
        await write(s, path, body, 1, 404)
        await write(ops, path, body, 0, 412)
        h = headers(1)
        for _ in range(2):
            await write(ops, path, body, h=h)
        await write(ops, path, body, 1, 412)
        assert not record_origin(client.connection, *pair, "existing")
        assert (await link(b))["source"] == decision
        assert not (await ops.get("origin-reviews")).json()
        assert (
            client.connection.scalar(
                text("SELECT source FROM pair_origins WHERE referral=:id"), dict(id=case["id"])
            )
            == "marketplace"
        )
        assert not client.connection.scalar(text("SELECT sum(kobo) FROM match_entries"))


@pytest.mark.parametrize("reject", [0, 30])
async def test_platform_drops(client, reject):
    async with client() as b, client() as s, client() as f, client() as r:
        _, _, job = await award(b, s)
        await login(f, 14)
        await plan_for(r, 16)
        await write(s, job + "/confirm", stock, 1)
        await write(
            b,
            job + "/payment-reports",
            dict(reference="DEMO-DROPS1", payee=(await jobs(b))[0]["payee"], amount_kobo=76600000),
            2,
        )
        await write(f, job + "/receipts", dict(decision="received"), 3)
        await write(s, job + "/assignments", dict(team="Crew A"), 4)
        await write(s, job + "/milestones", departure, 5)
        path = job.replace("bookings", "deliveries") + "/responses"
        ticket = dict(action="ticket", ticket="METER-FIRST", reported_l=300)
        await write(s, job + "/milestones", ticket, 6)
        response = dict(
            accepted_l=300, issue="none", confirmed=True, final=False, evidence="DEMO-FIRST"
        )
        await write(s, path, response, 7, 409)
        await write(r, path, dict(response, accepted_l=299), 7, 409)
        h = headers(7)
        for _ in range(2):
            await write(r, path, response, h=h)
        partial = (await jobs(r))[0]
        assert (
            partial["status"] == "in_transit"
            and len(partial["drops"]) == 1
            and partial["total_kobo"] is None
        )
        await write(s, job + "/milestones", ticket, 8, 409)
        await write(s, job + "/milestones", dict(ticket, ticket="METER-SECOND"), 8)
        await write(r, path, dict(response, final=True), 9, 409)
        await write(
            r, path, dict(response, final=True, evidence="DEMO-SECOND", accepted_l=301), 9, 409
        )
        await write(
            r,
            path,
            dict(
                response,
                final=True,
                evidence="DEMO-SECOND",
                accepted_l=300 - reject,
                rejected_l=reject,
            ),
            9,
        )
        result = (await jobs(b))[0]
        assert result["status"] == ("disputed" if reject else "delivered")
        assert result["short_l"] == reject and result["details"]["accepted_l"] == 600 - reject
        assert [x["rejected_l"] for x in result["drops"]] == [0, reject]
        report = await write(b, "reconciliation/export", selection(await account(b)))
        proof = json.loads(report["statement"])["lines"][0]["delivery"]
        counts = [x for x in proof if "drop" in x["data"]]
        assert len(counts) == 2 and all(x["member"] and x["occurred_at"] for x in counts)
        assert (await current(b))["balance"]["disputed"] == 127000 * reject


async def test_independent_asset_grants(client):
    from test_assistant import ask

    async with client() as b, client() as s, client() as staff:
        data = await setup(b, s)
        await write(s, "invoices", data, status=201)
        await event(b, await current(b), "verify")
        view = await account(b)
        me = (await b.get("me")).json()
        main = next(x for x in me["sites"] if x["id"] == data["site"])
        peer = next(
            x for x in me["sites"] if x["location_id"] == main["id"] and x["id"] != main["id"]
        )
        assert peer["asset"] != main["asset"] and peer["centre"] != main["centre"]
        path, _ = await ask(b, "Explain my invoice")
        await write(b, f"sites/{peer['id']}/select", {}, me["version"])
        assert (await b.get(path)).status_code == 404
        assert not (await finance_desk(b))["items"]
        await write(b, "reconciliation/export", selection(view), status=404)
        user = next(t for t in me["team"] if t["mobile"] == "00000000017")
        url = f"members/{user['id']}/access"
        await write(b, url, dict(role="approver", site_ids=[peer["id"]]), user["version"])
        profile = await login(staff, 17)
        assert profile["sites"] == [dict(peer, role="approver")]
        await write(staff, f"sites/{main['id']}/select", {}, profile["version"], 404)
        await write(staff, "reconciliation/export", selection(view), status=404)
        assert not (await staff.get("ask")).json()["recent"]
        await write(b, url, dict(role="approver", site_ids=[main["id"]]), user["version"] + 1)
        assert (await staff.get("ask")).status_code == 401
        await login(staff, 17)
        await write(staff, "reconciliation/export", selection(view))


async def test_background_grant_scope(client, monkeypatch):
    from datetime import timedelta

    async with client() as b, client() as s:
        await award(b, s)
        info = (await b.get("me")).json()
        sibling = next(x for x in info["sites"] if x["centre"] == "Laundry")
        path = f"sites/{sibling['id']}/select"
        await write(b, path, {}, info["version"])
        monkeypatch.setattr("app.procurement.clock", lambda: now + timedelta(minutes=7))
        resp = await b.get("bookings")
        assert resp.headers["cache-control"] == "no-store" and not resp.json()
        assert (
            client.connection.scalar(text("SELECT status FROM bookings LIMIT 1"))
            == "awaiting_supplier"
        )
        await write(b, f"sites/{info['site_id']}/select", {}, info["version"] + 1)
        assert (await jobs(b))[0]["status"] == "expired"
