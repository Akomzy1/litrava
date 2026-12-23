from datetime import timedelta

import pytest
from test_acceptance import select
from test_access import headers, login
from test_assistant import ask
from test_enterprise import DATA, MONTH, NOW, open_month, read, setup
from test_portfolio import finish
from test_relationships import write

from app import procurement
from app.domain.usage import Plant, Swipe, plant, swipe

pytest_plugins = ("test_access",)
pytestmark = pytest.mark.anyio
URL = "usage/" + MONTH
BOARD = URL + "/board"
TANK = dict(
    kind="plant",
    reference="DIP-01",
    owner="OPS-01",
    tank="TANK-A",
    generator="GEN-A",
    opening=1000,
    received=600,
    issues=300,
    closing=1280,
    tolerance=5,
    reserve=500,
    lead=2,
    fuel=300,
    hours=10,
    output=1200,
    rate=120000,
    limit=25,
    meter=1001,
    service=1000,
    dip_verified=True,
    allocation_verified=True,
    output_verified=True,
    meter_reset=False,
)
CARD = dict(
    kind="card",
    reference="SW-01",
    owner="FLEET-01",
    token="DEMO-AB-1234",
    vehicle="CAR-A",
    driver="DR-01",
    shift="DAY",
    station="ST-A",
    when="2026-11-03T10:00",
    quantity=50,
    capacity=60,
    spend=6000000,
    ceiling=7500000,
    start=45200,
    end=45650,
    receipt="RC-01",
    proof="LOG-01",
    full_interval=True,
    exception="none",
)


def cmd(x):
    return dict(entry=x, term=2, confirmed=True)


async def test_uncertainty():
    def p(**kw):
        return plant(Plant(**dict(TANK, **kw)), MONTH, [])

    value = p()
    assert value.metrics["variance"] == 20 and len(value.flags) == 3
    assert value.metrics["litres_hour"] == 30 and value.metrics["kobo_kwh"] == 30000
    assert value.metrics["service_hours"] == -1 and value.metrics["review_days"] is None
    for kw in [
        dict(hours=0),
        dict(hours=None),
        dict(meter_reset=True),
        dict(allocation_verified=False),
    ]:
        assert p(**kw).metrics["litres_hour"] is None and p(**kw).metrics["kobo_kwh"] is None
    assert p(output=0).metrics["kobo_kwh"] is None
    assert p(output_verified=False).metrics["kobo_kwh"] is None
    assert p(closing=None).metrics["variance"] is None
    assert p(dip_verified=False).metrics["cover_days"] is None
    assert p(closing=1300).metrics["review_days"] == 78
    for kw in [
        dict(end=45000),
        dict(start=None),
        dict(proof=None),
        dict(receipt=None),
        dict(exception="cash"),
        dict(exception="reset"),
        dict(full_interval=False),
        dict(quantity=65),
    ]:
        s = swipe(Swipe(**dict(CARD, **kw)), MONTH, [])
        assert s.flags and s.metrics["km_litre"] is None and s.metrics["kobo_km"] is None
    normal = swipe(Swipe(**CARD), MONTH, [])
    assert normal.metrics["distance_km"] == 450 and normal.metrics["km_litre"] == 9
    assert normal.metrics["litres_100km"] == 11.11 and normal.metrics["kobo_km"] == 13333.33


async def test_measurement_case_and_access(client, monkeypatch):
    async with client() as b, client() as r, client() as outsider, client() as supplier:
        await setup(b, r, monkeypatch)
        await login(outsider, 1)
        await login(supplier, 5)
        for user in (supplier, outsider):
            for path in (URL, BOARD):
                assert (await user.get(path)).status_code == 403
            await write(user, URL, cmd(TANK), status=403)
        await write(b, URL, cmd(dict(TANK, fuel=400)), status=422)
        await write(b, URL, cmd(dict(TANK, hours=900)), status=422)
        await write(b, URL, cmd(dict(TANK, opening=-2)), status=422)
        await write(b, "usage/2027-01", cmd(TANK), status=409)
        await write(b, URL, dict(cmd(TANK), term=1), status=403)
        h = headers(0)
        for _ in range(2):
            await write(b, URL, cmd(TANK), h=h)
        data = await read(b, URL)
        item = data["items"][0]
        assert data["revision"] == 1 and item["result"]["metrics"]["variance"] == 20
        assert item["state"] == "open" and "resolve" not in item["steps"]
        await write(b, URL, cmd(TANK), 0, 412)
        await write(b, URL, cmd(TANK), 1, 409)
        await write(b, URL, cmd(dict(TANK, reference="DIP-02")), 1, 409)
        _, answer = await ask(b, "Explain usage " + MONTH)
        assert "20 L" in answer["answer"] and answer["citations"][0]["version"] == 1
        response = dict(
            kind="review",
            target="DIP-01",
            reference="REV-01",
            owner="FIN-01",
            step="resolve",
            reason="timing",
        )
        await write(b, URL, cmd(response), 1, 403)
        await write(r, URL, cmd(response), 1)
        await write(b, URL, cmd(dict(response, reference="APP-01", step="appeal")), 2)
        await write(r, URL, cmd(dict(response, reference="ESC-01", step="escalate")), 3)
        item = (await read(r, URL))["items"][0]
        assert len(item["decisions"]) == 3 and item["state"] == "escalated"
        assert item["result"]["metrics"]["variance"] == 20
        monkeypatch.setattr(procurement, "clock", lambda: NOW + timedelta(days=30))
        for path in URL, BOARD:
            assert (await b.get(path)).status_code == 403
        await write(b, URL, cmd(TANK), h=h, status=403)


async def test_transfers_board_and_cards(client, monkeypatch):
    async with client() as b, client() as r:
        site = await setup(b, r, monkeypatch)
        await open_month(b, r)
        await finish(b, r, DATA)
        dest = next(iter((await read(b, URL))["destinations"]))
        transfer = dict(
            kind="transfer",
            reference="TR-01",
            owner="LOG-01",
            tank="TANK-A",
            receiving="TANK-B",
            destination=dest,
            amount=100,
            dispatch="OUT-01",
            acceptance="IN-01",
        )
        await write(r, URL, cmd(transfer), status=403)
        await write(b, URL, cmd(dict(transfer, destination=site)), status=403)
        await write(b, URL, cmd(transfer))
        await write(b, URL, cmd(dict(TANK, closing=1200)), 1)
        await write(
            b,
            URL,
            cmd(dict(transfer, reference="TR-02", dispatch="OUT-02", acceptance="IN-02")),
            2,
            409,
        )
        await write(b, URL, cmd(dict(CARD, token="4111111111111111")), 2, 422)
        await write(b, URL, cmd(CARD), 2)
        await write(b, URL, cmd(dict(CARD, reference="SW-02")), 3, 409)
        await write(b, URL, cmd(dict(CARD, reference="SW-02", receipt=None, proof=None)), 3)
        card = (await read(b, URL))["items"][-1]
        assert card["state"] == "open" and any("Nearby" in f for f in card["result"]["flags"])
        first = await read(r, BOARD)
        assert first["totals"][0]["invoiced"] == 120000000
        assert first["totals"][0]["card_kobo"] == 12000000
        assert first["totals"][0]["issued"] == 300 and "Laundry" not in str(first)
        assert first["totals"][1]["issued"] is None and first["totals"][1]["invoiced"] is None
        assert len(first["records"]) == 2 and first["records"][0]["sources"] == [
            "TR-01",
            "DIP-01",
            "SW-01",
            "SW-02",
        ]
        await select(b, dest)
        mirror = (await read(b, URL))["items"]
        assert len(mirror) == 1 and mirror[0]["source"]["direction"] == "in"
        assert (await read(b, BOARD))["totals"][0]["issued"] is None
        await write(b, URL, cmd(dict(TANK, tank="TANK-B", reference="DIP-02", closing=1400)), 1)
        all_sites = await read(b, BOARD)
        assert len(all_sites["records"]) == 4
        totals = all_sites["totals"][0]
        assert totals["issued"] == 600 and totals["variance"] == 0
        assert totals["card_kobo"] is None and totals["invoiced"] is None
        assert (await read(r, BOARD)) == first
