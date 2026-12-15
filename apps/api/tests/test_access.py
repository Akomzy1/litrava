"""Exercise the real non-owner role. Each HTTP test rolls back its private transaction."""

from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from itertools import product
from uuid import uuid4

import pytest
from alembic import command
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text

from app.config import settings
from app.db import database, migrations
from app.domain.eligibility import SCOPE, reviewed
from app.main import create_app
from app.seed import seed


@pytest.fixture(scope="module")
def isolated():
    cfg = settings(test=True)
    migration = migrations()
    migration.attributes["test"] = True
    command.upgrade(migration, "head")
    seed(database(cfg, owner=True))
    return cfg


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
def client(isolated, monkeypatch):
    db = database(isolated)
    with db.connect() as conn:
        conn.begin()
        # Same isolated transaction allowance as browser_server on slow local disks.
        conn.execute(text("SET LOCAL statement_timeout='12s'"))

        @contextmanager
        def transaction():
            with conn.begin_nested():
                yield conn

        monkeypatch.setattr(db, "begin", transaction)
        monkeypatch.setattr("app.main.database", lambda _: db)
        app = create_app(isolated)

        def browser():
            return AsyncClient(
                transport=ASGITransport(app=app),
                base_url="https://127.0.0.1/api/v1/",
                headers={"X-Litrava": "workspace"},
            )

        browser.connection = conn
        yield browser
        conn.rollback()
    db.dispose()


def headers(version=1):
    return {"idempotency-key": str(uuid4()), "if-match": str(version)}


async def proof(c):
    inbox = await c.get("auth/inbox")
    assert inbox.status_code == 200
    return await c.post("auth/verify", json=inbox.json())


async def start(c, n):
    return await c.post("auth/challenges", json={"mobile": f"{n:011d}"})


async def login(c, n):
    assert (await start(c, n)).status_code == 201
    result = await proof(c)
    if n == 8:
        assert result.json() == {"stage": "operations"}
        assert (await c.get("policy/records")).status_code == 401
        result = await proof(c)
    assert result.json() == {"stage": "signed_in"}
    assert all(
        k in result.headers["set-cookie"].lower() for k in ("secure", "httponly", "samesite=strict")
    )
    return (await c.get("me")).json()


@pytest.mark.anyio
async def test_single_use_browser_binding_throttle_and_logout(client):
    async with client() as c, client() as other:
        assert (
            await c.post("auth/challenges", json={"mobile": "00000000001", "role": "admin"})
        ).status_code == 422
        assert (
            await c.post(
                "auth/challenges",
                json={"mobile": "00000000001"},
                headers={"Origin": "http://untrusted.invalid"},
            )
        ).status_code == 403
        await start(c, 1)
        assert (await other.get("auth/inbox")).status_code == 401
        otp = (await c.get("auth/inbox")).json()
        captured = c.cookies["le_challenge"]
        assert (await c.post("auth/verify", json=otp)).status_code == 200
        replay = {"Cookie": "le_challenge=" + captured}
        assert (await other.post("auth/verify", json=otp, headers=replay)).status_code == 401
        token = c.cookies["le_session"]
        assert (await c.post("logout", json={})).status_code == 200
        assert (await other.get("me", headers={"cookie": "le_session=" + token})).status_code == 401
        await start(c, 1)
        wrong = "000000" if (await c.get("auth/inbox")).json()["code"] != "000000" else "000001"
        for _ in range(5):
            assert (await c.post("auth/verify", json={"code": wrong})).status_code == 403
        assert (await c.get("auth/inbox")).status_code == 401
        for _ in range(10):
            assert (await start(c, 1)).status_code == 201
        assert (await start(c, 1)).status_code == 429


@pytest.mark.anyio
async def test_scoped_sites_invite_switch_and_revocation(client):
    async with client() as c, client() as home, client() as staff:
        admin = await login(c, 1)
        loc = (await login(home, 4))["sites"][0]
        assert len(admin["sites"]) == 2 and admin["role"] == "admin"
        a, b = admin["sites"]
        key = headers()

        async def switch(browser, site, h):
            return await browser.post(f"sites/{site['id']}/select", json={}, headers=h)

        assert (await switch(c, loc, key)).status_code == 404
        assert (await switch(c, b, key)).status_code == 200
        assert (await switch(c, b, key)).json()["version"] == 2
        assert (await switch(c, a, key)).status_code == 409
        assert (await switch(c, a, headers())).status_code == 412
        assert (await c.get("me")).json()["site_id"] == b["id"]
        url = "commands/" + key["idempotency-key"]
        assert (await c.get(url)).status_code == 200
        assert (await home.get(url)).status_code == 404
        guest = admin["team"][-1]
        url = f"members/{guest['id']}/access"
        assert (await start(staff, 10)).status_code == 403
        invite = {"role": "approver", "site_ids": [a["id"]]}
        assert (await home.post(url, json=invite, headers=headers())).status_code == 403
        assert (await c.post(url, json=invite, headers=headers())).status_code == 200
        profile = await login(staff, 10)
        assert len(profile["sites"]) == 1 and profile["sites"][0]["role"] == "approver"
        assert (await switch(staff, b, headers())).status_code == 404
        assert (await switch(staff, a, key)).status_code == 200
        assert (
            await c.post(url, json={"role": "remove", "site_ids": []}, headers=headers(2))
        ).status_code == 200
        assert (await switch(staff, a, key)).status_code == 401
        assert (await staff.get("me")).status_code == 401
        assert (await start(staff, 10)).status_code == 403
        assert (await c.post(url, json=invite, headers=headers(3))).status_code == 200
        assert (await staff.get("sites")).status_code == 401


@pytest.mark.anyio
async def test_mfa_register_eligibility_and_immutable_decisions(client):
    async with client() as ops, client() as quay, client() as arch, client() as finance:
        await login(ops, 8)
        supplier = (await login(quay, 5))["suppliers"][0]
        expired = (await login(arch, 6))["suppliers"][0]
        await login(finance, 7)
        url = "suppliers/" + supplier["id"]
        assert (await arch.get(url)).status_code == 404
        assert (await finance.get(url)).json()["credentials"] == []
        assert (await quay.get("policy/records")).status_code == 403
        records = (await ops.get("policy/records")).json()
        assert len(records) == 4 and not any(r["live"] for r in records)
        assert {r["activity"] for r in records if r["rehearsal_passed"]} == {"reporting", "orders"}
        areas = (await quay.get(url)).json()["areas"]
        assert len(areas) > 1
        lane = url + "/eligibility/" + areas[0]["zone_id"]
        assert (await quay.get(lane)).status_code == 200
        assert (await finance.get(lane)).status_code == 403
        url = "suppliers/" + expired["id"]
        profile = (await ops.get(url)).json()
        lane = url + "/eligibility/" + profile["areas"][0]["zone_id"]
        denied = await arch.get(lane)
        assert denied.status_code == 403 and "expired" in denied.json()["detail"]
        insurance = next(r for r in profile["credentials"] if r["subject"] == "insurance")
        assert insurance["status"] == "expired"
        document = f"credentials/{insurance['id']}/evidence"
        assert (await quay.get(document)).status_code == 404
        assert (await finance.get(document)).status_code == 403
        assert (await ops.get(document)).json()["reference"] == insurance["number_ref"]
        assert (await arch.get(document)).headers["cache-control"] == "no-store"
        review = f"credentials/{insurance['id']}/reviews"
        body = dict(
            evidence=insurance["number_ref"],
            decision="verified",
            reason="Issuer confirmed",
            days=30,
        )
        h = headers()
        assert (await arch.post(review, json=body, headers=h)).status_code == 403
        assert (await ops.post(review, json=body, headers=h)).status_code == 200
        assert (await ops.post(review, json=body, headers=h)).status_code == 200
        assert (await ops.post(review, json=body, headers=headers())).status_code == 412
        assert (await arch.get(lane)).status_code == 200
        body.update(decision="suspended", reason="Recheck required")
        assert (await ops.post(review, json=body, headers=headers(2))).status_code == 200
        assert (await arch.get(lane)).status_code == 403
        updated = (await ops.get(url)).json()["credentials"]
        assert len(next(r for r in updated if r["id"] == insurance["id"])["history"]) == 3


def test_clearance_matrix():
    now = datetime.now(UTC)
    later = now + timedelta(days=30)
    scope = dict.fromkeys(SCOPE, "demo")
    record = dict(
        **scope,
        authority="demo",
        evidence="fixture",
        conditions="demo",
        decided_at=now,
        review_at=later,
        permit_until=later,
    )
    assert not reviewed(None, scope, now)
    for outcome, founder, counsel, permit in product(
        ("pending", "denied", "expired", "suspended", "application", "permit", "outside_scope"),
        (True, False),
        (True, False),
        (True, False),
    ):
        r = dict(record, outcome=outcome, founder=founder, counsel=counsel, permit_ref=permit)
        assert reviewed(r, scope, now) == (
            founder and counsel and (outcome == "outside_scope" or (outcome == "permit" and permit))
        )
        assert not reviewed(r, scope, later)
        for field in SCOPE:
            assert not reviewed(r, {**scope, field: "other"}, now)
        for field in ("review_at", "authority", "conditions", "evidence", "decided_at"):
            assert not reviewed({**r, field: None}, scope, now)


@pytest.mark.anyio
async def test_idle_timeout_and_session_rotation(client):
    async with client() as c, client() as other:
        await login(c, 2)
        original = c.cookies["le_session"]
        await login(c, 2)
        assert c.cookies["le_session"] != original
        assert (
            await other.get("me", headers={"cookie": "le_session=" + original})
        ).status_code == 401
        client.connection.execute(
            text("UPDATE sessions SET last_action=now()-interval '16 minutes'")
        )
        assert (await c.get("sites")).status_code == 401


def test_zone_credential_boundaries():
    from app.domain.eligibility import CHECKS, block_reason

    now = datetime.now(UTC)
    later = now + timedelta(days=1)
    area = dict(
        zone_id="example",
        suspended=False,
        enabled=True,
        product="AGO",
        activity="supply",
        valid_from=now,
        valid_to=later,
    )
    valid = [
        dict(
            subject=k,
            zone_id="example" if k == "permit" else None,
            product="AGO",
            activity="supply",
            decision="verified",
            evidence="synthetic",
            reviewed_at=now,
            valid_to=later,
        )
        for k in (*CHECKS, "permit")
    ]
    assert not block_reason(area, valid, now)
    for key, value in (
        ("enabled", False),
        ("suspended", True),
        ("zone_id", "elsewhere"),
        ("valid_to", now),
    ):
        assert block_reason({**area, key: value}, valid, now)
    for i in range(len(valid)):
        assert block_reason(area, valid[:i] + valid[i + 1 :], now)
        for k, v in (
            ("decision", "suspended"),
            ("evidence", ""),
            ("product", "other"),
            ("valid_to", now),
        ):
            assert block_reason(area, valid[:i] + [{**valid[i], k: v}] + valid[i + 1 :], now)
