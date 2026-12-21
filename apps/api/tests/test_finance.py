"""Exercise private invoices, evidence and reporting under the real restricted database role."""

import json
from datetime import timedelta
from pathlib import Path

import pytest
from test_access import headers, login
from test_bookings import award, departure, jobs, stock
from test_procurement import now, plan_for
from test_relationships import write

from app.domain.finance import balance, fee, reminder_due

pytestmark = pytest.mark.anyio
pytest_plugins = ("test_access",)
fixtures = Path(__file__).resolve().parents[3] / "fixtures"
ledger = json.loads((fixtures / "ledger.json").read_text())
policy = json.loads((fixtures / "policy.json").read_text())
month = "2027-01"


@pytest.fixture(autouse=True)
def clock(monkeypatch):
    monkeypatch.setattr("app.procurement.clock", lambda: now)


async def desk(c):
    res = await c.get("finance/" + month)
    assert res.status_code == 200, res.text
    return res.json()


async def current(c):
    return (await desk(c))["items"][0]


async def event(c, r, kind, status=200, h=None, **kwargs):
    return await write(
        c,
        "cases/" + r["id"] + "/events",
        dict(action=kind, confirmed=True, **kwargs),
        r["version"],
        status,
        h,
    )


async def setup(b, s):
    plan = await plan_for(b)
    await login(s, 7)
    assert plan["site"] in (await desk(s))["sites"]
    return dict(
        site=plan["site"],
        reference="DEMO-199",
        amount_kobo=ledger["original_kobo"],
        issued="2027-01-07",
        due="2027-01-14",
        document="DEMO-ORIGINAL",
        confirmed=True,
    )


async def pay(b, s, amount, ref):
    r = await current(b)
    body = dict(invoice=r["id"], reference=ref, kobo=amount)
    await write(b, "payment-reports", body, r["version"], 201)
    t = next(x for x in (await desk(s))["receipts"] if x["reference"] == ref)
    match = dict(invoice=r["id"], transfer=t["id"], kobo=amount)
    await write(s, "allocations", match, r["version"] + 1, 409)
    h = headers(1)
    ack = dict(transfer=t["id"], confirmed=True)
    await write(s, "receipts", ack, 1, h=h)
    await write(s, "receipts", ack, 1, h=h)
    return match


async def remedy(b, s, ops, kobo):
    proposal = dict(remedy="credit note", evidence="DEMO-PROPOSAL", kobo=kobo)
    await event(ops, await current(ops), "propose", **proposal)
    await event(b, await current(b), "accept")
    await event(ops, await current(ops), "close", 409, evidence="DEMO-AGREED")
    await event(s, await current(s), "accept")
    before = await current(ops)
    h = headers(before["version"])
    for _ in range(2):
        await event(ops, before, "close", h=h, evidence="DEMO-AGREED")
    assert (await current(b))["credit_note"].startswith("CN-")


async def test_invoice_fixture(client):
    async with client() as b, client() as s, client() as ops:
        data = await setup(b, s)
        await login(ops, 8)
        await write(s, "invoices", data, status=201)
        await write(s, "invoices", data, status=409)
        r = await current(b)
        assert not r["verified"] and not r["notices"]
        await event(s, r, "verify", 409)
        await event(b, r, "verify")
        assert len((await current(b))["notices"]) == 1
        assert len((await current(b))["notices"]) == 1
        scorecard = await desk(ops)
        assert not scorecard["items"] and not scorecard["receipts"]
        assert scorecard["monthly"]["billed_kobo"] == data["amount_kobo"]
        for e in ledger["events"]:
            r = await current(b)
            if e["kind"] == "reported":
                match = await pay(b, s, e["kobo"], "DEMO-FIRST1")
                await write(
                    b,
                    "payment-reports",
                    dict(invoice=r["id"], reference="DEMO-FIRST1", kobo=100),
                    r["version"] + 2,
                    409,
                )
                key = headers((await current(s))["version"])
            elif e["kind"] == "confirmed":
                if e["id"] == "t2":
                    match = await pay(b, s, e["kobo"], "DEMO-SECOND")
                    key = headers((await current(s))["version"])
                await write(s, "allocations", match, h=key)
                await write(s, "allocations", match, (await current(s))["version"], 409)
            elif e["kind"] == "disputed":
                await event(b, r, "challenge", kobo=e["kobo"], evidence="DEMO-SHORT")
                assert "report" in (await current(b))["actions"]
            else:
                await remedy(b, s, ops, e["kobo"])
            row = await current(b)
            assert row["balance"]["outstanding"] == e["outstanding"]
            assert row["balance"]["collectible"] == e["collectible"]
        assert not row["notices"] and row["fee_kobo"] == 0
        assert sum(" · close" in line for line in row["events"]) == 1
        assert (await desk(b))["monthly"]["imported_kobo"] == 90000000


async def test_scope_history_and_calendar(client):
    async with (
        client() as b,
        client() as s,
        client() as signer,
        client() as outsider,
        client() as dis,
    ):
        data = await setup(b, s)
        await login(signer, 5)
        await login(outsider, 4)
        await login(dis, 11)
        await write(
            signer,
            "history",
            dict(
                name="Harbour Hotel Demo",
                mobile="00000000013",
                reference=data["reference"],
                due_on=data["due"],
                amount_kobo=data["amount_kobo"],
                confirmed=True,
            ),
            status=201,
        )
        row = next(
            r
            for r in (await signer.get("relationships")).json()["links"]
            if r["state"] == "connected"
        )
        prior = (await signer.get("relationships")).json()["items"][0]
        await write(
            signer,
            f"links/{row['id']}/share",
            dict(items=[prior["id"]], confirmed=True),
            row["version"],
        )
        await write(s, "invoices", data, status=409)
        await write(s, "invoices", dict(data, history=prior["id"]), status=409)
        await write(
            b, f"history/{prior['id']}/respond", dict(confirmed=True, response="confirmed"), 2
        )
        await write(s, "invoices", dict(data, history=prior["id"]), status=201)
        await event(b, await current(b), "verify")
        assert "report" not in (await current(b))["actions"]
        assert not (await current(b))["notices"]
        r = await current(b)
        link = "files/" + r["files"][0]
        assert (await b.get(link)).json()["checksum"]
        assert not (await desk(outsider))["items"]
        assert (await outsider.get(link)).status_code == 404
        assert (await dis.get("finance/" + month)).status_code == 403
        export = dict(month=month, site=data["site"], confirmed=True)
        await write(outsider, "exports", export, status=404)
        await write(dis, "exports", export, status=403)
        csv = (await write(b, "exports", export))["csv"]
        assert (
            "imported" in csv
            and "Harbour" not in csv
            and "DEMO" not in csv
            and data["site"] not in csv
        )
        reminder = dict(site=r["site"], litres=600, next_date="2027-01-15")
        await write(b, "refills", reminder)
        await write(b, "refills", dict(reminder, litres=700), 1)
        assert (await desk(b))["refill_litres"] == 700
        await write(b, "refills", dict(reminder, next_date=None), 2)
        assert not (await desk(b))["refill_date"]
        trial = dict(plan="Business", month=month, confirmed=True)
        await write(b, "subscriptions", trial, status=201)
        await write(b, "subscriptions", trial, status=409)
        assert (await desk(b))["plan_name"] == "business" and not (await desk(b))["fees_kobo"]


async def test_two_bills_and_reversal(client):
    async with client() as b, client() as s:
        data = await setup(b, s)
        for ref in ["DEMO-ONE", "DEMO-TWO"]:
            await write(s, "invoices", dict(data, reference=ref, document=ref), status=201)
        for r in (await desk(b))["items"]:
            await event(b, r, "verify")
        match = await pay(b, s, 150000000, "DEMO-UNUSED")
        rows = (await desk(s))["items"]
        for r, kobo in zip(rows, [100000000, 50000000], strict=True):
            await write(s, "allocations", dict(match, invoice=r["id"], kobo=kobo), r["version"])
        info = await desk(s)
        assert not info["receipts"][0]["remaining"]
        r = info["items"][1]
        rev = dict(match, invoice=r["id"], kobo=50000000, reverses=next(iter(r["applications"])))
        await write(s, "allocations", rev, r["version"])
        await write(s, "allocations", rev, r["version"] + 1, 409)
        from test_controls import account, selection

        assert (await desk(s))["receipts"][0]["remaining"] == 0

        async def decide(actor, action, ref, status=200):
            view = await account(actor)
            line = next(item for item in view["rows"] if item["id"] == r["id"])
            token = next(
                x.split("proposal ")[1].rstrip(".") for x in line["detail"] if "proposal REV-" in x
            )
            body = selection(view)
            body.update(invoice=r["id"], action=action, target=token, reference=ref)
            h = headers(view["version"])
            await write(actor, "reconciliation/events", body, status=status, h=h)
            if status == 200:
                await write(actor, "reconciliation/events", body, h=h)

        await decide(s, "approve", "SELF-REVIEW", 403)
        await decide(b, "decline", "DECLINE-1")
        assert (await desk(s))["receipts"][0]["remaining"] == 0
        refreshed = next(item for item in (await desk(s))["items"] if item["id"] == r["id"])
        await write(s, "allocations", rev, refreshed["version"])
        await decide(b, "approve", "ACCEPT-2")
        assert (await desk(s))["receipts"][0]["remaining"] == 50000000
        refreshed = next(item for item in (await desk(s))["items"] if item["id"] == r["id"])
        await write(s, "allocations", rev, refreshed["version"], 409)


async def test_short_delivery_and_quality(client):
    async with client() as b, client() as s, client() as f, client() as r, client() as ops:
        _, _, job = await award(b, s)
        await login(f, 14)
        await login(ops, 8)
        await plan_for(r, 16)
        await write(s, job + "/confirm", stock, 1)
        alias = (await jobs(b))[0]["payee"]
        await write(
            b,
            job + "/payment-reports",
            dict(reference="DEMO-HOTEL5", payee=alias, amount_kobo=76600000),
            2,
        )
        await write(f, job + "/receipts", dict(decision="received"), 3)
        await write(s, job + "/assignments", dict(team="Crew A"), 4)
        await write(s, job + "/milestones", departure, 5)
        await write(
            s, job + "/milestones", dict(action="ticket", ticket="METER-1111", reported_l=570), 6
        )
        await write(
            r,
            job.replace("bookings", "deliveries") + "/responses",
            dict(accepted_l=570, issue="quantity", evidence="DEMO-SHORT", confirmed=True),
            7,
        )
        summary = (await desk(b))["monthly"]
        assert (
            summary["accepted_l"] == 570 and summary["cases"] == 1 and not summary["settled_kobo"]
        )
        assert (await current(b))["balance"]["disputed"] == 3810000
        await remedy(b, f, ops, 3810000)
        row = await current(b)
        assert row["balance"]["refund"] == 3810000 and not row["fee_kobo"]
        assert (await desk(b))["monthly"]["settled_kobo"] == 72790000
        await event(b, row, "quality", kobo=100000, source="DEMO-BATCH", evidence="DEMO-PHOTO")
        assert not (await jobs(b))[0]["fee_frozen"]
        assert not client.connection.scalar(__import__("sqlalchemy").text("SELECT count(*) FROM match_entries"))
        await event(
            ops, await current(ops), "propose", 409, remedy="no adjustment", evidence="DEMO-PHOTO"
        )
        await event(
            ops, await current(ops), "independent", evidence="DEMO-LAB", source="DEMO-BATCH"
        )
        await event(ops, await current(ops), "propose", remedy="no adjustment", evidence="DEMO-LAB")
        await event(f, await current(f), "reject", evidence="DEMO-CHECK")
        assert (await current(ops))["stage"] == "escalated"


async def test_fee_and_ageing_fixtures():
    for record in policy:
        args = {k: v for k, v in record.items() if k not in ("case", "expected_fee_kobo")}
        assert fee(**args, award_rate=1000, disclosed=True) == record["expected_fee_kobo"]
        assert not fee(**args, award_rate=0, disclosed=True)
        assert not fee(**args, award_rate=1000, disclosed=False)
    day = now.date()
    for days, expected in [(0, "current"), (7, "1–7"), (8, "8–30"), (31, "31–60"), (61, "61+")]:
        assert balance(100, 0, 0, 10, day - timedelta(days=days), day).bucket == expected
    for n in range(-5, 5):
        assert reminder_due(day + timedelta(days=n), day, None) == (n in [-3, 0, 1])
