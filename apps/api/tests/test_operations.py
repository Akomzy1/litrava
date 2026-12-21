from uuid import uuid4

import pytest
from sqlalchemy import text
from test_access import headers, login, proof, start
from test_procurement import draft, now, plan_for, reviewed
from test_relationships import write

pytest_plugins = ("test_access",)
pytestmark = pytest.mark.anyio


async def area(c, name="Lekki"):
    r = await c.get("operations")
    assert r.status_code == 200, r.text
    return next(z for z in r.json()["zones"] if z["name"] == name)


async def second(c):
    assert (await start(c, 18)).status_code == 201
    assert (await proof(c)).json()["stage"] == "operations"
    assert (await c.get("operations")).status_code == 401
    assert (await proof(c)).json()["stage"] == "signed_in"
    assert (await c.get("me")).json()["suppliers"] == []
    for route in ("policy/records", "bookings", "finance/2027-01", "ask"):
        assert (await c.get(route)).status_code == 403, route


hold = dict(action="suspend", confirmed=True, evidence="DEMO-CHECK", reason="Safety review")
enable = dict(hold, action="activate", reason="Coverage reviewed")


async def test_mfa_scope_pause_resume_and_no_stale_offers(client, monkeypatch):
    monkeypatch.setattr("app.procurement.clock", lambda: now)
    async with client() as ops, client() as b, client() as supervisor, client() as supplier:
        await login(ops, 8)
        await second(supervisor)
        await login(supplier, 5)
        plan = await plan_for(b)
        before = await reviewed(b, plan)
        assert len(before["recipients"]) == 3
        saved = await draft(b, plan)
        z = await area(ops)
        assert z["enabled"] and z["suppliers"] == 3 and z["capacity_l"] > 0
        path = "operations/zones/" + z["id"]
        for c in (b, supplier):
            assert (await c.get("operations")).status_code == 403
            assert (await c.get("operations/audit")).status_code == 403
            await write(c, path, hold, status=403)
        await write(ops, "operations/zones/" + str(uuid4()), hold, status=404)
        await write(ops, path, dict(hold, product="LPG"), status=422)
        h = headers(0)
        first = await ops.post(path, json=hold, headers=h)
        assert first.status_code == 200, first.text
        assert await write(ops, path, hold, h=h) == first.json()
        await write(ops, path, enable, h=h, status=409)
        paused = await area(ops)
        assert not paused["enabled"] and not paused["suppliers"]
        assert paused["last"]["request_id"] == first.headers["x-request-id"]
        for _ in range(2):
            assert not (await write(b, "shortlists", plan))["options"]
        assert (
            client.connection.scalar(
                text("SELECT count(*) FROM coverage_samples WHERE zone_id=:z"), dict(z=z["id"])
            )
            == 1
        )
        assert (await ops.get("operations")).json()["gaps"] == []
        await write(supervisor, path, enable, status=412)
        await write(ops, path, enable, 1, status=403)
        await write(supervisor, path, enable, 1)
        after = await reviewed(b, plan)
        assert after["review"] != before["review"] and after["recipients"] == before["recipients"]
        await write(b, "requests/" + saved + "/rounds", before, 1, status=409)
        history = (await ops.get("operations/audit")).json()["events"]
        assert len(history) == 2 and history[1]["previous"] == history[0]["seal"]
        assert not client.connection.scalar(
            text("SELECT has_table_privilege('zone_history','UPDATE')")
        )
        monkeypatch.setattr("app.operations.sign", lambda *args: "changed")
        assert (await ops.get("operations/audit")).status_code == 409
        await write(ops, path, hold, 2, status=409)


async def test_new_boundary_and_suppression(client):
    async with client() as c, client() as other:
        await login(c, 8)
        await second(other)
        z = await area(c)
        path = "operations/zones/" + z["id"]
        create = dict(
            hold,
            action="create",
            reason="Boundary checked",
            name="Demo South",
            bounds=[3.46, 6.445, 3.47, 6.45],
        )
        await write(c, path, dict(create, bounds=[0, 0, 1, 1]), status=409)
        await write(c, path, dict(create, bounds=[3, 6, 3, 6]), status=422)
        h = headers(0)
        await write(c, path, create, h=h)
        await write(c, path, create, h=h)
        await write(c, path, create, status=409)
        child = await area(c, create["name"])
        assert not child["enabled"] and child["version"] == 1 and not child["can_activate"]
        p = "operations/zones/" + child["id"]
        await write(c, p, enable, 1, status=403)
        await write(other, p, enable, 1)
        current = await area(c, create["name"])
        assert current["enabled"] and current["suppliers"] == 0
        for i in range(3):
            client.connection.execute(
                text("""INSERT INTO coverage_samples VALUES
            (:token,:cohort,:zone,(now() AT TIME ZONE 'Africa/Lagos')::date,'buyer','Volume')"""),
                dict(token=str(uuid4()), cohort=str(uuid4()), zone=z["id"]),
            )
            report = (await c.get("operations")).json()
            assert report["gaps"] == (
                []
                if i < 2
                else [dict(zone_id=z["id"], segment="buyer", outcome="Volume", searches=3)]
            )
        assert report["queues"]["Expired credentials"] >= 1
        assert report["due"] == report["on_time"] == 0
