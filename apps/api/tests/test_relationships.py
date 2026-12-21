from datetime import date, datetime, timedelta

import pytest
from test_access import headers, login

from app.domain.terms import Terms, Trial, restriction, trial_reason

SUPPLIER = dict(name="Palm Quay Demo", mobile="00000000005", confirmed=True)
BUYER = dict(name="Lagoon House Demo", mobile="00000000001", confirmed=True)
YES = dict(confirmed=True)
pytest_plugins = ("test_access",)
pytestmark = pytest.mark.anyio


async def write(c, path, obj, version=0, status=200, h=None):
    r = await c.post(path, json=obj, headers=h or headers(version))
    assert r.status_code == status, (path, r.status_code, r.text)
    return r.json()


async def board(c):
    r = await c.get("relationships")
    assert r.status_code == 200
    return r.json()


async def link(c):
    return (await board(c))["links"][0]


async def connect(b, s):
    a = await login(b, 1)
    await login(s, 5)
    ids = [v["id"] for v in a["sites"]]
    await write(b, "invitations", dict(**SUPPLIER, sites=ids), status=201)
    row = await link(s)
    response = dict(**YES, proof=row["proof"], choice="accept", sites=[])
    await write(s, f"invitations/{row['id']}/respond", response, 1)
    connected = await link(b)
    assert connected["state"] == "connected" and len(connected["sites"]) == 2
    return row["id"], ids[0]


def terms(site, **changes):
    return dict(
        dict(
            confirmed=True,
            site=site,
            basis="existing",
            start="2020-01-01",
            end="2099-01-01",
            indefinite=False,
            renewal="manual",
            notice_days=30,
            pricing="fresh quote",
            unit_kobo=0,
            delivery_kobo=1800000,
            minimum_l=300,
            payment="prepaid",
            credit_limit_kobo=0,
            exclusive=False,
            exception="none",
            performance="supplier delivery",
            remedy="refund",
            dispute="direct review",
            original="",
        ),
        **changes,
    )


async def sign(c, status=200):
    r = await link(c)
    d = r["documents"][0]
    await write(
        c,
        f"agreements/{d['id']}/acceptances",
        dict(**YES, fingerprint=d["fingerprint"]),
        r["version"],
        status,
    )


async def test_invitation_lifecycle(client, monkeypatch):
    async with client() as b, client() as s, client() as outsider, client() as worker:
        a = await login(b, 1)
        await login(s, 5)
        await login(outsider, 4)
        await login(worker, 2)
        assert (await worker.get("relationships")).status_code == 403
        invite = dict(**SUPPLIER, sites=[a["sites"][0]["id"]])
        await write(worker, "invitations", invite, status=403)
        await write(b, "invitations", dict(invite, mobile="00000000006"), status=422)
        await write(b, "invitations", dict(invite, confirmed=False), status=422)
        h = headers(0)
        await write(b, "invitations", invite, status=201, h=h)
        await write(b, "invitations", invite, status=201, h=h)
        await write(b, "invitations", invite, status=409)
        assert len((await board(b))["links"]) == 1 and not (await link(b))["proof"]
        issued = await link(s)
        url = f"invitations/{issued['id']}/"
        payload = dict(**YES, choice="accept", sites=[], proof=issued["proof"])
        await write(outsider, url + "respond", payload, 1, 404)
        await write(b, url + "respond", payload, 1, 403)
        await write(b, url + "resend", YES, 1)
        await write(s, url + "respond", payload, 2, 403)
        new = await link(s)
        assert new["proof"] != issued["proof"]
        await write(b, url + "revoke", YES, 2)
        await write(s, url + "respond", dict(payload, proof=new["proof"]), 3, 409)
        await write(b, "invitations", invite, status=201)
        item = next(v for v in (await board(s))["links"] if v["proof"])
        cutoff = datetime.fromisoformat(item["expires_at"])
        monkeypatch.setattr(
            "app.relationships.instant", lambda _: cutoff - timedelta(microseconds=1)
        )
        assert any(v["proof"] for v in (await board(s))["links"])
        monkeypatch.setattr("app.relationships.instant", lambda _: cutoff)
        assert not any(v["proof"] for v in (await board(s))["links"])
        await write(
            s, f"invitations/{item['id']}/respond", dict(payload, proof=item["proof"]), 1, 409
        )


async def test_terms_amendment_and_privacy(client):
    async with client() as b, client() as s, client() as other:
        pair, site = await connect(b, s)
        await login(other, 4)
        proposal = f"agreements/{pair}/versions"
        check = f"links/{pair}/check-terms"
        trial = dict(site=site, mode="private", litres=600)
        assert (await board(other))["links"] == []
        await write(other, proposal, terms(site), 2, 404)
        await write(b, proposal, terms(site, basis="attachment", original="<html>"), 2, 422)
        await write(b, proposal, terms(site, exclusive=True), 2, 201)
        await sign(b)
        await sign(b, 409)
        await write(b, check, trial, status=403)
        await sign(s)
        assert (await link(b))["documents"][0]["status"] == "active"
        assert (await write(b, check, trial))["matching_fee_kobo"] == 0
        for mode in ["marketplace", "backup"]:
            assert (
                "Exclusivity"
                in (await write(b, check, dict(trial, mode=mode), status=403))["detail"]
            )
        await write(b, check, dict(trial, litres=200), status=403)
        await write(s, proposal, terms(site, payment="net30"), 5, 201)
        await sign(s)
        docs = (await link(b))["documents"]
        assert [d["status"] for d in docs] == ["pending", "active"]
        await write(b, check, dict(trial, mode="marketplace"), status=403)
        await write(
            b,
            f"agreements/{docs[0]['id']}/acceptances",
            dict(**YES, fingerprint=docs[1]["fingerprint"]),
            7,
            409,
        )
        await sign(b)
        assert "Net 30" in (await write(b, check, trial, status=403))["detail"]
        assert (await link(b))["documents"][0]["status"] == "records only"
        await write(b, proposal, terms(site), 8, 201)
        await sign(b)
        stale = (await link(b))["documents"][0]
        await write(s, proposal, terms(site, minimum_l=2000), 10, 201)
        await write(
            s,
            f"agreements/{stale['id']}/acceptances",
            dict(**YES, fingerprint=stale["fingerprint"]),
            11,
            409,
        )
        await sign(s)
        assert "Net 30" in (await write(b, check, trial, status=403))["detail"]
        await sign(b)
        assert "2,000" in (await write(b, check, dict(trial, litres=1500), status=403))["detail"]
        doc = (await link(b))["documents"][0]
        await write(s, f"agreements/{doc['id']}/hold", YES, 13)
        assert (await link(b))["documents"][0]["status"] == "suspended"
        await write(b, check, dict(trial, litres=2000), status=403)
        await write(s, f"links/{pair}/disconnect", YES, 14)
        assert len((await link(b))["documents"]) == 4
        assert len((await write(b, f"links/{pair}/export", YES, 15))["documents"]) == 4
        await write(other, f"links/{pair}/export", YES, 15, 404)
        await write(b, proposal, terms(site), 15, 409)


async def test_customer_consent_and_selected_history(client):
    async with client() as b, client() as s, client() as outside:
        account = await login(b, 1)
        await login(s, 5)
        await login(outside, 4)
        for n in range(3):
            await write(
                s,
                "history",
                dict(**BUYER, reference=f"DEMO-{n}", amount_kobo=12000, due_on="2026-12-30"),
                status=201,
            )
        await write(s, "invitations", dict(**BUYER, sites=[]), status=201)
        r = await link(b)
        path = f"invitations/{r['id']}/respond"
        assert not r["sites"] and not (await board(b))["items"]
        response = dict(**YES, choice="accept", proof=r["proof"], sites=[account["sites"][0]["id"]])
        await write(b, path, response, 1)
        await write(b, path, response, 2, 409)
        assert not (await board(b))["items"]
        assert (await link(s))["supplier_review"]
        await write(b, f"links/{r['id']}/recheck", YES, 2, 403)
        await write(s, f"links/{r['id']}/recheck", YES, 2)
        selected = [i["id"] for i in (await board(s))["items"]][:2]
        path = f"links/{r['id']}/share"
        await write(s, path, dict(**YES, items=selected), 3)
        items = (await board(b))["items"]
        assert len(items) == 2 and all(not i["response"] for i in items)
        assert (await board(outside))["items"] == []
        await write(b, f"links/{r['id']}/disconnect", YES, 4)
        await write(s, path, dict(**YES, items=selected), 5, 409)
        for item, choice in zip(items, ["confirmed", "disputed"], strict=True):
            url = f"history/{item['id']}/respond"
            await write(outside, url, dict(**YES, response=choice), 2, 404)
            await write(b, url, dict(**YES, response=choice), 2)
        assert {x["response"] for x in (await board(s))["items"]} == {None, "confirmed", "disputed"}


async def test_decline_and_failed_verification(client):
    async with client() as b, client() as s:
        buyer = await login(b, 1)
        await login(s, 6)
        await write(s, "invitations", dict(**BUYER, sites=[]), status=403)
        for choice in ["decline", "accept"]:
            await write(
                b,
                "invitations",
                dict(
                    name="Arch Road Demo",
                    mobile="00000000006",
                    confirmed=True,
                    sites=[buyer["sites"][1]["id"]],
                ),
                status=201,
            )
            r = next(x for x in (await board(s))["links"] if x["proof"])
            await write(
                s,
                f"invitations/{r['id']}/respond",
                dict(**YES, choice=choice, proof=r["proof"], sites=[]),
                1,
            )
            assert ("declined" if choice == "decline" else "checking") in {
                x["state"] for x in (await board(b))["links"]
            }
            await write(b, f"agreements/{r['id']}/versions", terms(buyer["sites"][1]["id"]), 2, 409)


async def test_mandatory_clauses():
    site = "00000000-0000-0000-0000-000000000001"
    today = date(2026, 12, 15)
    for change in [
        dict(performance="platform supply"),
        dict(performance="verification waiver"),
        dict(pricing="reference formula"),
        dict(end="2026-12-15"),
        dict(end="2026-12-15", indefinite=True),
        dict(
            basis="attachment",
            original="DEMO AGO / Existing terms / Payment is due 30 days after delivery. Prepayment is not permitted.",
        ),
    ]:
        assert restriction(Terms(**terms(site, **change)), today)
    trial = Trial(site=site, mode="marketplace", litres=1500)
    assert not trial_reason(Terms(**terms(site)), today, trial)


async def test_original_attachment_and_future_amendment(client):
    from app.config import ROOT

    async with client() as b, client() as s:
        pair, site = await connect(b, s)
        original = (ROOT / "fixtures/m2/net-30.txt").read_text(encoding="utf8")
        proposal = f"agreements/{pair}/versions"
        check = f"links/{pair}/check-terms"
        trial = dict(site=site, mode="private", litres=600)
        await write(
            b, proposal, terms(site, basis="attachment", original=original, payment="net30"), 2, 201
        )
        await sign(s)
        await sign(b)
        await write(b, proposal, terms(site, start="2098-01-01"), 5, 201)
        await sign(s)
        await sign(b)
        assert "Net 30" in (await write(b, check, trial, status=403))["detail"]
        history = await write(s, f"links/{pair}/export", YES, 8)
        assert history["documents"][1]["terms"]["original"] == original
        assert history["documents"][0]["reason"].startswith("Effective date")
        assert len(history["documents"][1]["signatures"]) == 2
        await write(b, proposal, terms(site, basis="standard", exclusive=True), 8, 422)
        await write(
            b, proposal, terms(site, basis="attachment", original=original + " extra"), 8, 422
        )


async def test_disconnection_preserves_exclusive_obligation(client):
    async with client() as b, client() as s:
        pair, site = await connect(b, s)
        await write(b, f"agreements/{pair}/versions", terms(site, exclusive=True), 2, 201)
        await sign(s)
        await sign(b)
        await write(b, f"links/{pair}/disconnect", YES, 5)
        await write(b, "invitations", dict(**SUPPLIER, sites=[site]), status=201)
        invitation = next(v for v in (await board(s))["links"] if v["proof"])
        new = invitation["id"]
        await write(
            s,
            f"invitations/{new}/respond",
            dict(**YES, choice="accept", proof=invitation["proof"], sites=[]),
            1,
        )
        trial = dict(site=site, mode="marketplace", litres=600)
        result = await write(b, f"links/{new}/check-terms", trial, status=403)
        assert "Overlapping" in result["detail"]
