from datetime import datetime, timedelta, timezone

import pytest
from test_access import headers, login
from test_enterprise import NOW, decision, read, setup
from test_exact_expiry import event
from test_operations import second
from test_procurement import plan_for
from test_relationships import write

from app import procurement
from app.domain.allocation import apportion

pytest_plugins = ("test_access",)
pytestmark = pytest.mark.anyio


async def select(c, site):
    me = await read(c, "me")
    if site != me["site_id"]:
        await write(c, f"sites/{site}/select", {}, me["version"])


async def pair(b, r, monkeypatch):
    site = await setup(b, r, monkeypatch)
    me = await read(b, "me")
    other = next(s["id"] for s in me["sites"] if s["name"] == "Laundry tank")
    approver = next(m for m in me["team"] if m["mobile"].endswith("17"))
    await write(
        b,
        f"members/{approver['id']}/access",
        dict(role="approver", site_ids=[site, other]),
        approver["version"],
    )
    await plan_for(r, 17)
    return site, other


async def budgets(b, r, sites, month):
    url = "enterprise/" + month
    for site in sites:
        await select(b, site)
        await select(r, site)
        await write(
            b,
            url,
            decision(
                "prepare", budget=120000000, terms="NET30", frozen="2026-08-01", baseline=130000
            ),
        )
        approve = decision("approve", digest=(await read(r, url))["digest"])
        await write(b, url, approve, 1, 403)
        await write(r, url, approve, 1)


def example(sites, month):
    n = month[-2:]
    paid = "96000000" if n != "11" else "120000000"
    qty = 1000 if n == "11" else 800
    credit = "CN-09,24000000" if n == "09" else "-,0"
    return dict(
        term=2,
        reference="BATCH-" + n,
        costs=[10000001, 0, 1000000],
        source=f"PALM,NET30,PO-{n},{month}-02,1000,120000,0,0,MULTI,{qty},INV-{n},1000,120000,0,0,{month}-28,PAY-{n},{paid},{credit}",
        drops=[
            dict(
                site=site,
                weight=i + 1,
                ordered=500,
                accepted=qty // 2,
                billed=500,
                receipt=f"GR-{n}-{i}",
            )
            for i, site in enumerate(sites)
        ],
    )


async def test_ninety_day_close_and_offboarding(client, monkeypatch):
    async with client() as b, client() as r, client() as outsider, client() as supplier:
        sites = await pair(b, r, monkeypatch)
        await login(outsider, 1)
        await login(supplier, 5)
        assert (datetime(2026, 11, 30) - datetime(2026, 9, 2)).days + 1 == 90
        results = []
        for month in ("2026-09", "2026-10", "2026-11"):
            await budgets(b, r, sites, month)
            url = "enterprise/" + month
            route = "allocations/" + month
            body = example(sites, month)
            assert set((await read(b, route))["sites"]) == set(sites)
            preview = await write(b, route + "/preview", body)
            assert sum(sum(s["costs"]) for s in preview["shares"]) == 11000001
            assert preview["version"] == 4
            cmd = dict(**body, confirmed=True, digest=preview["digest"])
            await write(r, route, cmd, 4, 403)
            await write(b, route, dict(cmd, costs=[0, 0, 0]), 4, 409)
            key = headers(4)
            for _ in range(2):
                await write(b, route, cmd, h=key)
            await write(b, route, cmd, 4, 412)
            await write(b, route + "/preview", body, status=409)
            for site in sites:
                await select(b, site)
                await select(r, site)
                view = await read(b, url)
                assert len(view["totals"]["matches"]) == 1 and view["revision"] == 3
                assert "Shared costs" in view["details"]
                await write(b, url, decision("submit", costs=[0, 0, 0]), 3, 409)
                if month == "2026-10":
                    await write(b, url, decision("submit"), 3, 409)
                await write(b, url, decision("submit", owner="CASE-01", due="2026-12-05"), 3)
                sign = decision("sign", digest=(await read(r, url))["digest"])
                await write(b, url, sign, 4, 403)
                await write(r, url, sign, 4)
            out = await read(b, "portfolio/summary/" + month)
            assert out["complete"] and out["totals"]["billed"] == 120000000
            assert out["totals"]["costs"] == 11000001
            results.append(out["totals"])
            for user in (outsider, supplier):
                for path in (route, url + "/evidence", "portfolio/summary/" + month):
                    assert (await user.get(path)).status_code in (403, 404)
        assert [x["recognised"] for x in results] == [24000000, 0, 10000000]
        assert sum(x["net"] for x in results) == 999997
        for t in results:
            assert t["billed"] == t["paid"] + t["credited"] + t["outstanding"]
            assert t["outstanding"] == t["disputed"] + t["collectible"]
        assert sum(x["paid"] for x in results) == 312000000
        assert sum(x["credited"] for x in results) == 24000000
        assert results[1]["outstanding"] == results[1]["disputed"] == 24000000
        assert results[1]["collectible"] == results[1]["overdue"] == 0
        pack = await read(r, url + "/evidence")
        end = NOW + timedelta(days=30)
        monkeypatch.setattr(procurement, "clock", lambda: end)
        assert (await read(b, "subscriptions"))["state"] == "free"
        assert (await read(r, url))["phase"] == "archive"
        assert await read(r, url + "/evidence") == pack
        for path in (route, "portfolio/summary/" + month, "portfolio/invitations"):
            assert (await b.get(path)).status_code == 403
        await write(b, route, cmd, h=key, status=403)
        await write(b, url, decision("reopen"), 5, 403)
        me = await read(b, "me")
        rev = next(t for t in me["team"] if t["mobile"].endswith("17"))
        await write(
            b, f"members/{rev['id']}/access", dict(role="remove", site_ids=[]), rev["version"]
        )
        assert (await r.get(url + "/evidence")).status_code == 401
        assert await read(b, url + "/evidence") == pack


async def test_costs_only_and_rejected_batches(client, monkeypatch):
    assert apportion(5, [1, 1, 1]) == [2, 2, 1]
    async with client() as b, client() as r:
        sites = await pair(b, r, monkeypatch)
        month = "2026-09"
        await budgets(b, r, sites, month)
        route = "allocations/" + month
        p = route + "/preview"
        body = example(sites, month)
        a, z = body["drops"]
        await write(b, p, dict(body, drops=[a, dict(z, ordered=499)]), status=409)
        await write(b, p, dict(body, drops=[a, dict(z, site=sites[0])]), status=403)
        await write(b, p, dict(body, drops=[a, dict(z, receipt=a["receipt"])]), status=422)
        await write(
            b, p, dict(body, source=body["source"].replace("96000000", "97000000")), status=409
        )
        costs = dict(body, source="", drops=[dict(site=s, weight=1) for s in sites])
        prev = await write(b, p, costs)
        await write(b, route, dict(costs, digest=prev["digest"], confirmed=True), 4)
        await write(b, p, dict(costs, reference="FRESH"), status=409)
        order = dict(body, costs=None, reference="NEW")
        prev = await write(b, p, order)
        await write(b, route, dict(order, digest=prev["digest"], confirmed=True), 6)
        await write(b, p, dict(order, reference="UNIQUE"), status=409)
        assert (await read(b, "enterprise/" + month))["revision"] == 4


async def test_software_report_boundaries(client, monkeypatch):
    path = "operations/commercial"
    sub = "subscriptions/simulate"
    now = datetime(2027, 2, 1, 12, tzinfo=timezone.utc)
    monkeypatch.setattr(procurement, "clock", lambda: now)
    async with client() as b, client() as ops, client() as zone:
        await plan_for(b)
        await login(ops, 8)
        await second(zone)
        rates = dict(enterprise=10000000)
        for c in (b, zone):
            await write(c, path, rates, status=403)
        await write(ops, path, dict(enterprise=-1), status=422)
        await write(b, sub, event("trial", plan="enterprise", starts=now.isoformat()))
        trial = await write(ops, path, rates)
        assert trial["scenario"] == trial["booked_mrr"] == 0
        end = now + timedelta(days=30)
        await write(b, sub, event("paid", plan="enterprise", starts=end.isoformat()), 1)
        assert (await write(ops, path, rates))["scenario"] == 0
        now = end
        active = await write(ops, path, rates)
        assert active["scenario"] == 10000000 and active["booked_mrr"] == 0
        assert "Harbour" not in str(active)
        now += timedelta(days=1)
        await write(
            b,
            sub,
            event("paid", plan="enterprise", starts=(end + timedelta(days=30)).isoformat()),
            2,
        )
        now = end + timedelta(days=30)
        report = await write(ops, path, rates)
        assert report["plans"][1]["renewed"] == 1 and report["churn_percent"] == 0
        await write(b, sub, event("cancel"), 3)
        assert (await write(ops, path, rates))["plans"][1]["cancelling"] == 1
        now += timedelta(days=30)
        ended = await write(ops, path, rates)
        assert ended["plans"][1]["churned"] == 1 and ended["churn_percent"] == 50
        assert ended["scenario"] == ended["booked_mrr"] == 0
