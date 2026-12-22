from datetime import datetime, timedelta, timezone

import pytest
from fastapi import HTTPException
from sqlalchemy import text
from test_access import headers, login
from test_assistant import ask
from test_procurement import plan_for
from test_relationships import write

from app import enterprise, procurement
from app.domain.close import HEADER, parse, summary

pytest_plugins = ("test_access",)
pytestmark = pytest.mark.anyio
MONTH = "2026-11"
URL = "enterprise/" + MONTH
LATER = "enterprise/2026-12"
LINE = "PALM,NET30,PO-101,2026-11-02,1000,120000,0,0,GR-01,800,INV-88,1000,120000,0,0,2026-11-22,PAY-19,96000000,CN-08,24000000"
DATA = HEADER + "\n" + LINE
NOW = datetime(2027, 1, 14, 11, tzinfo=timezone.utc)


def decision(action, **kw):
    return dict(action=action, term=2, confirmed=True, reference="DOC-01", **kw)


async def read(c, url=URL):
    r = await c.get(url)
    assert r.status_code == 200, r.text
    return r.json()


async def setup(b, r, monkeypatch):
    monkeypatch.setattr(procurement, "clock", lambda: NOW)
    site = (await plan_for(b))["site"]
    assert (await b.get(URL)).status_code == 403
    user = next(t for t in (await read(b, "me"))["team"] if t["mobile"] == "00000000017")
    await write(
        b, f"members/{user['id']}/access", dict(role="approver", site_ids=[site]), user["version"]
    )
    await write(
        b, "subscriptions", dict(plan="Enterprise", month="2027-01", confirmed=True), status=201
    )
    await plan_for(r, 17)
    assert (await r.get(URL)).status_code == 403
    await write(
        b,
        "subscriptions/enable",
        dict(member=user["id"], site=site, month="2027-01", confirmed=True),
        1,
    )
    assert (await read(b))["phase"] == "new"
    return site


async def open_month(b, r, url=URL):
    await write(
        b,
        url,
        decision("prepare", budget=120000000, terms="NET30", frozen="2026-10-01", baseline=130000),
    )
    cmd = decision("approve", digest=(await read(r, url))["digest"])
    await write(b, url, cmd, 1, 403)
    await write(r, url, cmd, 1)


async def do_import(b):
    preview = await write(b, URL + "/preview", dict(data=DATA, term=2))
    assert preview["totals"]["proposed"] == 24000000
    assert preview["totals"]["recognised"] == 0 and not preview["totals"]["compared"]
    h = headers(2)
    cmd = decision("import", data=DATA, digest=preview["digest"])
    await write(b, URL, dict(cmd, data=DATA.replace("PALM", "NORTH")), 2, 409)
    for _ in range(2):
        await write(b, URL, cmd, h=h)
    await write(b, URL, cmd, 3, 409)
    await write(b, URL + "/preview", dict(data=DATA.replace("PALM", "NORTH"), term=2), status=409)
    assert len((await read(b))["totals"]["matches"]) == 1


async def test_month_close(client, monkeypatch):
    async with client() as b, client() as r, client() as supplier, client() as outsider:
        site = await setup(b, r, monkeypatch)
        await login(supplier, 7)
        await login(outsider, 1)
        await open_month(b, r)
        await do_import(b)
        await write(b, URL, decision("submit", costs=[20000000, 0, 5000000]), 3)
        cmd = decision("sign", digest=(await read(r))["digest"])
        await write(b, URL, cmd, 4, 403)
        await write(r, URL, dict(cmd, digest="0" * 64), 4, 409)
        await write(r, URL, cmd, 4)
        result = await read(b)
        assert result["phase"] == "closed" and result["totals"]["net"] == -1000000
        assert result["totals"]["outstanding"] == 0 and result["totals"]["recognised"] == 24000000
        await write(b, URL, decision("submit"), 5, 409)
        evidence = URL + "/evidence"
        original = await read(b, evidence)
        assert original[0]["site"] == site
        for other in (supplier, outsider):
            assert (await other.get(evidence)).status_code in (403, 404)
        _, reply = await ask(b, "Explain close " + MONTH)
        assert "240,000" in reply["answer"] and reply["citations"][0]["version"] == 5
        await open_month(b, r, LATER)
        rev = decision("reverse", source="2026-11/PALM/INV-88", amount=4000000)
        await write(b, LATER, rev, 2)
        await write(b, LATER, dict(rev, amount=21000000, reference="REV-02"), 3, 409)
        await write(b, LATER, decision("submit"), 3)
        await write(r, LATER, decision("sign", digest=(await read(r, LATER))["digest"]), 4)
        later = (await read(b, LATER))["totals"]
        assert later["recognised"] == -4000000 and later["net"] is None
        monkeypatch.setattr(procurement, "clock", lambda: NOW + timedelta(days=30))
        def forbid_regeneration(_):
            pytest.fail("An archive must use the signed result")

        monkeypatch.setattr(enterprise, "summary", forbid_regeneration)
        archive = await read(b)
        assert archive["phase"] == "archive" and archive["totals"] == original[0]["totals"]
        assert await read(b, evidence) == original
        await write(b, URL, decision("reopen"), 5, 403)
        assert (
            client.connection.scalar(
                text("SELECT count(*) FROM enterprise_sources WHERE site=:s"), dict(s=site)
            )
            == 6
        )


async def test_pending_dispute_and_reopen(client, monkeypatch):
    async with client() as b, client() as r:
        await setup(b, r, monkeypatch)
        await open_month(b, r)
        raw = DATA.replace("CN-08,24000000", "-,0")
        preview = await write(b, URL + "/preview", dict(data=raw, term=2))
        assert preview["totals"]["disputed"] == 24000000 and preview["totals"]["overdue"] == 0
        await write(b, URL, decision("import", data=raw, digest=preview["digest"]), 2)
        await write(b, URL, decision("submit"), 3, 409)
        await write(b, URL, decision("submit", owner="DESK-01", due="2026-12-04"), 3)
        await write(r, URL, decision("sign", digest=(await read(r))["digest"]), 4)
        await write(b, URL, decision("reopen"), 5)
        approve = decision("authorise", digest=(await read(r))["digest"])
        await write(b, URL, approve, 6, 403)
        await write(r, URL, approve, 6)
        assert (await read(b))["phase"] == "open"
        assert (await read(b, URL + "/evidence"))[0]["totals"]["recognised"] == 0


async def test_invalid_files_and_baseline():
    for bad in ["=CMD", "+PALM", "@PALM", "not a reference", "PALM,USD"]:
        with pytest.raises(HTTPException):
            parse(DATA.replace("PALM", bad), MONTH)
    rows = parse(DATA.replace(",", "\t"), MONTH)
    rows[0].update(accepted_l=1000, paid_kobo=120000000, credit="-", credit_kobo=0)
    s = enterprise.empty(MONTH)
    s.update(rows=rows, baseline=dict(date="2026-10-01", terms="NET30", rate=110000))
    assert summary(s).proposed == -10000000
    s["baseline"]["terms"] = "OTHER"
    assert summary(s).compared == 0

async def test_no_stale_or_late_monthly_write(client, monkeypatch):
    async with client() as b, client() as r:
        await setup(b, r, monkeypatch)
        await open_month(b, r)
        preview = await write(b, URL + "/preview", dict(data=DATA, term=2))
        cmd = decision("import", data=DATA, digest=preview["digest"])
        await write(b, URL, cmd, 1, 412)
        await write(b, URL, dict(cmd, term=1), 2, 403)
        original = enterprise.transition

        def slow(*args):
            original(*args)
            monkeypatch.setattr(procurement, "clock", lambda: NOW + timedelta(days=30))

        monkeypatch.setattr(enterprise, "transition", slow)
        await write(b, URL, cmd, 2, 403)
        assert client.connection.scalar(text("SELECT count(*) FROM enterprise_sources")) == 0
        assert (await b.get(URL)).status_code == 403
