import base64
from collections import Counter
from datetime import timedelta
from io import BytesIO
from zipfile import ZipFile

import pytest
from fastapi import HTTPException
from sqlalchemy import text
from test_access import headers, login
from test_enterprise import DATA, MONTH, NOW, URL, decision, open_month, read, setup
from test_procurement import plan_for
from test_relationships import write

from app import procurement
from app.config import ROOT
from app.domain.workbook import convert

pytest_plugins = ("test_access",)
pytestmark = pytest.mark.anyio
FILE = ROOT / "apps/web/public/diesel-history.xlsx"
ROOM = "portfolio/room"
GRANTS = "portfolio/grants/" + MONTH
SUMMARY = "portfolio/summary/" + MONTH
INVITES = "portfolio/invitations"


def encoded(data):
    return base64.b64encode(data).decode()


async def test_xlsx_rejections():
    assert convert(encoded(FILE.read_bytes()), MONTH) == DATA
    for bad in ("invalid", encoded(b"x"), encoded(b"zero" * 50000)):
        with pytest.raises(HTTPException):
            convert(bad, MONTH)
    for tag in (b"<f>1+2</f>", b"<externalReference/>"):
        buf = BytesIO()
        with ZipFile(FILE) as src, ZipFile(buf, "w") as dest:
            for path in src.namelist():
                dest.writestr(path, src.read(path).replace(b"<is>", tag + b"<is>"))
        with pytest.raises(HTTPException):
            convert(encoded(buf.getvalue()), MONTH)


async def finish(b, r, data, term=2, costs=None):
    def cmd(action, **args):
        return dict(decision(action, **args), term=term)

    preview = await write(b, URL + "/preview", dict(data=data, term=term))
    await write(b, URL, cmd("import", data=data, digest=preview["digest"]), 2)
    await write(b, URL, cmd("submit", costs=costs), 3)
    await write(r, URL, cmd("sign", digest=(await read(r))["digest"]), 4)


async def test_two_site_consolidation_and_workbook(client, monkeypatch):
    async with client() as b, client() as r, client() as other:
        site = await setup(b, r, monkeypatch)
        await open_month(b, r)
        file = dict(content=encoded(FILE.read_bytes()), term=2, month=MONTH)
        await login(other, 1)
        await write(other, "portfolio/workbook", file, status=403)
        excel = await write(b, "portfolio/workbook", file)
        assert excel["data"] == DATA
        assert excel["preview"]["totals"]["proposed"] == 24000000
        assert not (await read(b))["totals"]["matches"]
        await finish(b, r, DATA, costs=[20000000, 5000000, 0])
        assert (await read(r, SUMMARY))["totals"]["net"] == -1000000
        # The second cost centre shares a physical location, but has a distinct grant.
        partial = await read(b, SUMMARY)
        assert not partial["complete"] and partial["totals"]["net"] is None
        assert (await other.get(SUMMARY)).status_code == 403
        me = await read(b, "me")
        peer = next(s["id"] for s in me["sites"] if s["name"] == "Laundry tank")
        reviewer = next(m for m in me["team"] if m["mobile"].endswith("17"))
        await write(
            b,
            f"members/{reviewer['id']}/access",
            dict(role="approver", site_ids=[peer]),
            reviewer["version"],
        )
        assert (await r.get(SUMMARY)).status_code == 401
        await plan_for(r, 17, "Laundry tank")
        await write(b, f"sites/{peer}/select", {}, me["version"])
        await open_month(b, r)
        await write(b, "portfolio/workbook", file, status=409)
        await finish(b, r, DATA.replace("PALM", "WEST"), costs=[1000000, 0, 0])
        consolidated = await read(b, SUMMARY)
        assert consolidated["complete"] and len(consolidated["sites"]) == 2
        assert consolidated["totals"]["net"] == 22000000
        assert consolidated["totals"]["paid"] == 192000000
        limited = await read(r, SUMMARY)
        assert limited["totals"]["net"] == 23000000
        assert [s["name"] for s in limited["sites"]] == ["Laundry tank"]
        assert site not in str(limited)
        monkeypatch.setattr(procurement, "clock", lambda: NOW + timedelta(days=30))
        assert (await b.get(SUMMARY)).status_code == 403


async def test_room(client, monkeypatch):
    async with client() as b, client() as r, client() as v, client() as other:
        site = await setup(b, r, monkeypatch)
        await open_month(b, r)
        await finish(b, r, DATA)
        await login(other, 1)
        await plan_for(v, 16)
        assert (await v.get(ROOM)).status_code == 403
        user = next(m for m in (await read(b, "me"))["team"] if m["mobile"].endswith("16"))
        await write(
            b,
            "subscriptions/enable",
            dict(member=user["id"], site=site, month="2027-01", confirmed=True),
            2,
        )
        panel = await read(b, GRANTS)
        assert panel["documents"] == ["PALM/INV-88"] and user["id"] in panel["viewers"]
        grant = dict(
            confirmed=True,
            term=3,
            document=panel["documents"][0],
            member=user["id"],
            revision=5,
            hours=2,
        )
        await write(r, GRANTS, grant, status=403)
        await write(b, GRANTS, dict(grant, document="OTHER/INV-88"), status=409)
        await write(b, GRANTS, grant)
        item = (await read(v, ROOM))[0]
        link = ROOM + "/" + item["identifier"]
        doc = await read(v, link)
        assert doc["figures"]["billed"] == 120000000 and "costs" not in doc and "net" not in doc
        assert (await v.get(URL + "/evidence")).status_code == 403
        assert (await v.post(link, json={})).status_code == 405
        assert (await other.get(link)).status_code == 403
        await write(b, "portfolio/grants/" + item["identifier"] + "/revoke", dict(confirmed=True))
        assert (await v.get(link)).status_code == 404
        await write(b, GRANTS, grant, 1)
        ref = (await read(v, ROOM))[0]["identifier"]
        monkeypatch.setattr(procurement, "clock", lambda: NOW + timedelta(hours=2))
        assert await read(v, ROOM) == []
        assert (await v.get(ROOM + "/" + ref)).status_code == 404
        await write(b, GRANTS, grant, 2)
        await write(
            b, f"members/{user['id']}/access", dict(role="remove", site_ids=[]), user["version"]
        )
        assert (await v.get(ROOM)).status_code == 401


async def test_screen_and_confirm(client, monkeypatch):
    async with client() as b, client() as r, client() as seller:
        await setup(b, r, monkeypatch)
        await login(seller, 7)
        desk = await read(b, INVITES)
        assert (await r.get(INVITES)).status_code == 403
        assert (await seller.get(INVITES)).status_code == 403
        source = dict(contacts=desk["example"], term=2)
        check = await write(b, INVITES + "/preview", source)
        assert Counter(x["outcome"] for x in check["rows"]) == {
            "Eligible": 180,
            "Invalid": 5,
            "Suppressed": 4,
            "Connected": 3,
            "Duplicate": 8,
        }
        query = text("SELECT count(*) FROM private_invite_messages")
        assert client.connection.scalar(query) == 0
        cmd = dict(**source, digest=check["digest"], selected=list(range(1, 181)), confirmed=True)
        await write(b, INVITES, dict(cmd, selected=[1, 1]), status=409)
        await write(b, INVITES, dict(cmd, selected=[200]), status=409)
        await write(b, INVITES, dict(cmd, contacts=list(reversed(source["contacts"]))), status=409)
        h = headers(0)
        for _ in range(2):
            await write(b, INVITES, cmd, h=h)
        assert client.connection.scalar(query) == 180
        assert (
            sum(x["outcome"] == "Queued locally" for x in (await read(b, INVITES))["outcomes"])
            == 180
        )
        again = await write(b, INVITES + "/preview", source)
        assert sum(x["outcome"] == "Already invited" for x in again["rows"]) == 180
        await write(b, INVITES, cmd, 1, 409)
        assert client.connection.scalar(query) == 180
        assert not (await read(b, "finance/2027-01"))["fees_kobo"]
