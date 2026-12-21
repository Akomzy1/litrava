"""End-to-end checks through FastAPI with the restricted application database role."""

import json
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from test_access import headers, login
from test_relationships import write

pytest_plugins = ("test_access",)
pytestmark = pytest.mark.anyio
fixtures = Path(__file__).resolve().parents[3] / "fixtures"
hotel = json.loads((fixtures / "hotel.json").read_text())
coverage = json.loads((fixtures / "coverage.json").read_text())
now = datetime.fromisoformat(hotel["now"])


@pytest.fixture(autouse=True)
def freeze(monkeypatch):
    monkeypatch.setattr("app.procurement.clock", lambda: now)


async def desk(c):
    r = await c.get("procurement")
    assert r.status_code == 200, r.text
    return r.json()


async def plan_for(b, n=13, name="Harbour Hotel", **changes):
    a = await login(b, n)
    site = next(s["id"] for s in a["sites"] if s["name"] == name)
    if site != a["site_id"]:
        await write(b, f"sites/{site}/select", {}, a["version"])
    return dict(
        dict(
            site=site,
            litres=600,
            mode="hybrid",
            payment="prepaid",
            access="standard",
            frequency="once",
            preference="none",
            budget_kobo=None,
            budget_unit=None,
            earliest="2027-01-14T11:00:00Z",
            deadline=hotel["request"]["deadline"],
            replies_by="2027-01-14T08:25:00Z",
            benchmark=True,
            recipient="Facilities desk",
        ),
        **changes,
    )


async def draft(b, plan):
    await write(b, "requests", plan, status=201)
    return next(
        r["id"] for r in (await desk(b))["requests"] if not r["comparison"] and r["plan"] == plan
    )


async def reviewed(b, plan):
    result = await write(b, "shortlists", plan)
    return dict(
        plan=plan,
        review=result["review"],
        recipients=[x["supplier"] for x in result["options"]],
        confirmed=True,
    )


def quote(i, **changes):
    o = hotel["offers"][i]
    return dict(
        dict(
            stock=True,
            tax_included=True,
            unit_kobo=o["price_kobo"],
            delivery_kobo=o["delivery_kobo"],
            additional_kobo=0,
            arrival=o["eta"],
            expires=o["expires"],
        ),
        **changes,
    )


async def test_hotel_private_versions_and_expiry(client, monkeypatch):
    async with (
        client() as b,
        client() as a,
        client() as tide,
        client() as yard,
        client() as outsider,
    ):
        plan = await plan_for(b)
        identifier = await draft(b, plan)
        url = f"requests/{identifier}"
        selection = await reviewed(b, plan)
        assert len(selection["recipients"]) == 3, await write(b, "shortlists", plan)
        await write(b, url + "/rounds", selection, 1, 201)
        assert (await b.get(url + "/comparison")).json()["best"] is None
        for i, (seller, n) in enumerate([(a, 5), (tide, 11), (yard, 12)]):
            await login(seller, n)
            row = (await desk(seller))["inbox"][0]
            assert not row["offer"] and "Harbour" not in str(row) and plan["site"] not in str(row)
            endpoint = f"rounds/{row['round_id']}/quotes"
            await write(seller, endpoint, quote(i, stock=False), status=422)
            await write(seller, endpoint, quote(i, delivery_kobo=1), status=409)
            h = headers(0)
            await write(seller, endpoint, quote(i), status=201, h=h)
            await write(seller, endpoint, quote(i), status=201, h=h)
            await write(seller, endpoint, quote(i), status=412)
            assert (await seller.get(url + "/comparison")).status_code == 404
        await login(outsider, 6)
        assert not (await desk(outsider))["inbox"]
        await write(outsider, endpoint, quote(1), status=404)
        assert "127000" not in str(await desk(a))
        result = (await b.get(url + "/comparison")).json()
        offers = result["offers"]
        expected = hotel["expected"]
        assert [o["total_kobo"] for o in offers] == [expected["totals_kobo"][k] for k in "BAC"]
        assert (
            result["best"] == offers[0]["id"] and result["saving_kobo"] == expected["saving_kobo"]
        )
        assert "window" in offers[2]["reason"]
        preview = dict(offer=result["best"], revision=1, request_version=2)
        summary = await write(b, url + "/preview", preview)
        assert (
            summary["origin"] == "marketplace"
            and not summary["live"]
            and not summary["matching_fee_kobo"]
        )
        await write(b, url + "/preview", dict(preview, offer=offers[2]["id"]), status=409)
        await write(tide, endpoint, quote(1, additional_kobo=25), 1, 201)
        await write(b, url + "/preview", preview, status=409)
        updated = (await b.get(url + "/comparison")).json()["offers"][0]
        assert updated["revision"] == 2 and updated["total_kobo"] == 76600025
        monkeypatch.setattr("app.procurement.clock", lambda: now + timedelta(minutes=30))
        await write(tide, endpoint, quote(1), 2, 409)
        result = (await b.get(url + "/comparison")).json()
        assert (
            not result["best"]
            and not result["saving_kobo"]
            and all("expired" in o["reason"] for o in result["offers"])
        )
        await write(b, url + "/preview", dict(preview, offer=updated["id"], revision=2), status=409)


async def test_exclusive_and_private_retry(client):
    async with client() as b, client() as a, client() as other:
        plan = await plan_for(b, name="Restricted Annex")
        assert not (await reviewed(b, plan))["recipients"]
        assert not (await reviewed(b, dict(plan, mode="marketplace")))["recipients"]
        plan["mode"] = "private"
        url = "requests/" + await draft(b, plan) + "/rounds"
        body = await reviewed(b, plan)
        assert len(body["recipients"]) == 1
        await write(b, url, dict(body, plan=dict(plan, litres=700)), 1, 409)
        await write(b, url, body, 1, 201)
        await login(a, 5)
        await login(other, 11)
        row = (await desk(a))["inbox"][0]
        assert not (await desk(other))["inbox"]
        await write(a, f"rounds/{row['round_id']}/decline", {"confirmed": True})
        assert (await desk(b))["requests"][0]["comparison"]["declined"]
        await write(b, url, body, 2, 201)
        assert (await desk(a))["inbox"][0]["round_id"] != row["round_id"]
        await write(a, f"rounds/{row['round_id']}/quotes", quote(0), 1, 404)


@pytest.mark.parametrize(
    ("n", "site", "fees"),
    [
        (4, "Cedar Home", [500000, 1200000]),
        (1, "Yaba Annex", [600000]),
        (13, "Border House", []),
        (13, "West Lodge", []),
        (13, "Epe Lodge", []),
    ],
)
async def test_coverage(client, n, site, fees):
    async with client() as b:
        plan = await plan_for(b, n, site, mode="marketplace")
        out = await write(b, "shortlists", plan)
        assert sorted(o["delivery_kobo"] for o in out["options"]) == fees, out
        if not fees:
            assert out["messages"]
            if site == "Border House":
                assert "clarification" in str(out)
            if site == "Epe Lodge":
                assert "paused" in str(out)
            await draft(b, plan)
        else:
            for changes in [
                dict(litres=299),
                dict(litres=1600),
                dict(payment="credit"),
                dict(deadline="2027-01-14T18:00:00Z"),
                dict(budget_unit="month", budget_kobo=50000),
            ]:
                assert not (await reviewed(b, dict(plan, **changes)))["recipients"]
        await write(b, "shortlists", dict(plan, replies_by=hotel["now"]), status=422)
        await write(b, "shortlists", dict(plan, litres=1.5), status=422)


async def test_budget_preference_cancel_and_thin_supply(client, monkeypatch):
    async with client() as b, client() as a, client() as tide:
        plan = await plan_for(b, budget_kobo=77000000, budget_unit="delivery")
        selection = await reviewed(b, plan)
        d = await desk(b)
        url = "requests/" + await draft(b, plan)
        await write(
            b, "preferences", dict(site=plan["site"], supplier=None), d["preference_version"]
        )
        await write(b, url + "/rounds", selection, 1, 409)
        await write(
            b,
            "preferences",
            dict(site=plan["site"], supplier=d["preferred"]),
            d["preference_version"] + 1,
        )
        await write(b, url + "/rounds", await reviewed(b, plan), 1, 201)
        for i, (supplier, n) in enumerate([(a, 5), (tide, 11)]):
            await login(supplier, n)
            row = (await desk(supplier))["inbox"][0]
            await write(supplier, f"rounds/{row['round_id']}/quotes", quote(i), status=201)
        result = (await b.get(url + "/comparison")).json()
        assert (
            not result["thin"]
            and not result["saving_kobo"]
            and "budget" in result["offers"][1]["reason"]
        )
        monkeypatch.setattr("app.procurement.clock", lambda: now + timedelta(minutes=15))
        result = (await b.get(url + "/comparison")).json()
        assert result["thin"]
        from app.domain.procurement import Offer, rank

        one, two = [Offer(**o) for o in result["offers"]]
        two = two.model_copy(
            update=dict(reason=None, total_kobo=one.total_kobo, otif=99, resolved=10)
        )
        one = one.model_copy(update=dict(otif=85, resolved=10))
        assert rank([one, two])[0] == two
        assert rank([two, one.model_copy(update=dict(resolved=9))])[0].id == one.id
        await write(b, url + "/cancel", {"confirmed": True}, 2)
        assert (await b.get(url + "/comparison")).status_code == 409
        assert not (await desk(a))["inbox"]


async def test_coverage_fixture(client, monkeypatch):
    for case in coverage["cases"]:
        n, name = {
            "Lekki Phase 1": (13, "Harbour Hotel"),
            "Ikeja": (4, "Cedar Home"),
            "Yaba": (1, "Yaba Annex"),
            "Badagry": (13, "West Lodge"),
            "Epe": (13, "Epe Lodge"),
        }[case["site"]]
        async with client() as b:
            plan = await plan_for(
                b,
                n,
                name,
                mode="marketplace",
                litres=case["litres"],
                earliest="2027-01-14T10:00:00Z",
                deadline=f"2027-01-14T{case['deadline']:02}:00:00+01:00",
            )
            candidates = (await write(b, "shortlists", plan))["options"]
            if not candidates:
                assert not case["count"]
                continue
            url = "requests/" + await draft(b, plan)
            await write(b, url + "/rounds", await reviewed(b, plan), 1, 201)
            for c in candidates:
                o = next(
                    row
                    for row in coverage["sites"][case["site"]]["offers"]
                    if row["delivery_kobo"] == c["delivery_kobo"]
                )
                i = "ABC".index(o["seller"])
                async with client() as s:
                    await login(s, [5, 11, 12][i])
                    row = next(r for r in (await desk(s))["inbox"] if r["version"] == 0)
                    await write(
                        s,
                        f"rounds/{row['round_id']}/quotes",
                        quote(
                            i,
                            delivery_kobo=o["delivery_kobo"],
                            unit_kobo=o["unit_kobo"],
                            arrival=f"2027-01-14T{o['hour_wat']:02}:00:00+01:00",
                        ),
                        status=201,
                    )
            result = (await b.get(url + "/comparison")).json()
            if result["sealed"]:
                assert not result["offers"] and name == "Yaba Annex"
                async with client() as reviewer:
                    await plan_for(reviewer, 3, name)
                    opening = dict(confirmed=True, independent=True, exception="Fixture scope")
                    await write(b, url + "/opening", opening, 2, 403)
                    await write(reviewer, url + "/opening", opening, 2, 409)
                    with monkeypatch.context() as ctx:
                        ctx.setattr(
                            "app.procurement.clock",
                            lambda: datetime.fromisoformat(plan["replies_by"]),
                        )
                        await write(
                            reviewer, url + "/opening", dict(opening, independent=False), 2, 403
                        )
                        if len(candidates) < 2:
                            await write(
                                reviewer, url + "/opening", dict(opening, exception=""), 2, 409
                            )
                        await write(reviewer, url + "/opening", opening, 2)
                        result = (await b.get(url + "/comparison")).json()
                        assert not result["sealed"]
            eligible = [o for o in result["offers"] if not o["reason"]]
            assert len(eligible) == case["count"]
            assert (eligible[0]["total_kobo"] if eligible else None) == case["total_kobo"]


async def test_review_limits_and_explicit_mode_change(client):
    async with client() as b, client() as a, client() as tide, client() as private:
        plan = await plan_for(b, mode="private")
        await write(b, "shortlists", dict(plan, budget_kobo=5000000), status=422)
        future = dict(plan, earliest="2027-09-01T11:00:00Z", deadline="2027-09-01T14:00:00Z")
        assert not (await reviewed(b, future))["recipients"]
        url = "requests/" + await draft(b, plan)
        private_list = await reviewed(b, plan)
        await write(b, url + "/rounds", private_list, 1, 201)
        await login(a, 5)
        await login(tide, 11)
        await login(private, 9)
        assert (await private.get("procurement")).status_code == 403
        assert (await private.get(url + "/comparison")).status_code == 404
        assert not (await desk(tide))["inbox"]
        old = (await desk(a))["inbox"][0]
        hybrid = dict(plan, mode="hybrid")
        await write(b, url + "/rounds", dict(private_list, plan=hybrid), 2, 409)
        choice = await reviewed(b, hybrid)
        assert not (await desk(tide))["inbox"]
        await write(b, url + "/rounds", choice, 2, 201)
        assert len((await desk(tide))["inbox"]) == 1
        await write(a, f"rounds/{old['round_id']}/quotes", quote(0), status=404)
