from types import SimpleNamespace
from uuid import uuid4

import pytest
from fastapi import HTTPException
from sqlalchemy import text
from test_access import login
from test_procurement import now, plan_for
from test_relationships import write

from app import commercial as plans

pytest_plugins = ("test_access",)


@pytest.mark.anyio
async def test_buyer_policy(client, monkeypatch):
    monkeypatch.setattr("app.procurement.clock", lambda: now)
    async with client() as b, client() as supplier, client() as other:
        site = (await plan_for(b))["site"]
        await login(supplier, 7)
        await login(other, 1)
        body = dict(month="2027-01", confirmed=True)
        start = dict(body, plan="Business")
        report = "reports/buyer/1/"
        await write(b, "subscriptions", dict(start, kobo=1), status=422)
        await write(b, "subscriptions", dict(start, plan="Enterprise Plus"), status=403)
        await write(supplier, "subscriptions", start, status=403)
        await write(b, "subscriptions", start, status=201)
        for client_ in (other, supplier):
            for feature in ("file_exchange", "reports", "limited_ai"):
                assert (await client_.get(report + feature)).status_code == 403
        for feature in ("advanced_ai", "internal_audit", "advanced_flags", "unknown"):
            assert (await b.get(report + feature)).status_code == 403
        assert (await b.get(report + "reports")).status_code == 200
        grant = dict(body, member=str(uuid4()), site=site)
        await write(b, "subscriptions/enable", grant, 1, 403)
        member = client.connection.scalar(text("""
            SELECT m.id FROM memberships m JOIN permitted_grants g ON g.member_id=m.id
              WHERE g.site_id=:site AND m.role='staff' AND NOT m.invited AND m.revoked_at IS NULL LIMIT 1
        """), dict(site=site))
        grant["member"] = str(member)
        await write(b, "subscriptions/enable", grant, 1)
        await write(b, "subscriptions/enable", grant, 1, 412)
        assert (await b.get(report + "reports")).status_code == 403
        assert (await b.get("reports/buyer/2/file_exchange")).status_code == 200
        monkeypatch.setattr("app.procurement.clock", lambda: now.replace(month=2))
        assert (await b.get("reports/buyer/2/file_exchange")).status_code == 403
        assert (await b.get("finance/2027-01")).status_code == 200
        assert not plans.review_legacy(client.connection)["legacy_writer"]
        assert not any((await supplier.get("reports/fee-trial")).json().values())


@pytest.mark.parametrize("name,sites,seats", [("business",3,10),("enterprise",15,50)])
def test_limit(name, sites, seats):
    assert (plans.PLANS[name]["sites"], plans.PLANS[name]["users"]) == (sites, seats)
    row = dict(people=list(range(seats)), sites=list(range(sites)), seat_limit=seats, site_limit=sites)
    for u, s in ((seats, 1), (1, sites)):
        with pytest.raises(HTTPException):
            plans.extend(row, SimpleNamespace(user_id=u, location_id=s))
    assert plans.extend(row, SimpleNamespace(user_id=1, location_id=1)) == (row["people"],row["sites"])
    assert plans.current(None, {"kind":"supplier", "org":"same"}, None) is None
    for status in ("cancelled","draft","suspended"):
        assert not plans.rights({"status":status}, now)
    assert all(plans.supplier_charge(mode=m, approved=True, litres=600, award_rate=1000)==0
               for m in ("private","marketplace","hybrid","import","repeat","retry"))

@pytest.mark.anyio
async def test_stale_browser_scope(client):
    async with client() as b:
        account = await login(b, 1)
        site = next(x["id"] for x in account["sites"] if x["id"] != account["site_id"])
        from test_access import headers

        h = dict(headers(account["version"]), **{"X-Workspace-Scope":account["draft_scope"]})
        await write(b, f"sites/{site}/select", {}, h=h)
        assert (await b.get("me")).json()["draft_scope"] != account["draft_scope"]
        await write(b, f"sites/{site}/select", {}, h=h, status=409)

def test_stale_fee_clearance():
    from datetime import timedelta

    from app.domain.eligibility import SCOPE, reviewed

    scope = dict.fromkeys(SCOPE, "example")
    scope["activity"] = "fees"
    decision = dict(scope, founder=True, counsel=True, evidence="DEMO", authority="DEMO",
                    conditions="DEMO", decided_at=now, review_at=now+timedelta(days=1),
                    outcome="outside_scope")
    assert not reviewed(decision, scope, now)


@pytest.mark.anyio
async def test_dual_workspace(isolated, monkeypatch):
    # A synthetic person holds two independent memberships in this rollback only.
    from contextlib import contextmanager

    from httpx import ASGITransport, AsyncClient
    from test_access import proof

    from app.db import database
    from app.main import create_app

    db = database(isolated, owner=True)
    monkeypatch.setattr("app.procurement.clock", lambda: now)
    with db.connect() as conn:
        conn.begin()
        conn.execute(text("""
            INSERT INTO memberships(id,user_id,organisation_id,role,created_by)
            SELECT gen_random_uuid(),u.id,m.organisation_id,'finance','dual-test'
            FROM users u, memberships m JOIN users s ON s.id=m.user_id
            WHERE u.mobile='00000000013' AND s.mobile='00000000007'
        """))

        @contextmanager
        def transaction():
            with conn.begin_nested():
                yield conn

        monkeypatch.setattr(db, "begin", transaction)
        monkeypatch.setattr("app.main.database", lambda _: db)
        async with AsyncClient(transport=ASGITransport(app=create_app(isolated)),
                               base_url="https://127.0.0.1/api/v1/",
                               headers={"X-Litrava": "workspace"}) as c:
            contact = {"mobile":"00000000013"}
            assert (await c.post("auth/challenges",json=contact)).status_code == 409
            for kind in ("buyer","supplier"):
                assert (await c.post("auth/challenges",json=dict(contact,workspace=kind))).status_code == 201
                assert (await proof(c)).status_code == 200
                account = (await c.get("me")).json()
                assert account["kind"] == kind
                trial = dict(plan="Business", month="2027-01", confirmed=True)
                await write(c, "subscriptions", trial, status=201 if kind=="buyer" else 403)
                if kind == "buyer":
                    monkeypatch.setattr("app.procurement.clock", lambda: now.replace(month=2))
                    assert (await c.get("subscriptions")).json()["state"] == "free"
                    assert (await c.get("reports/buyer/1/reports")).status_code == 403
                report = (await c.get("finance/2027-01")).json()
                assert not report["fees_kobo"] and not report["subscriptions_kobo"]
                if kind == "supplier":
                    assert report["plan_name"] == "basic"
                    assert (await c.get("reports/buyer/1/reports")).status_code == 403
        conn.rollback()
    db.dispose()
