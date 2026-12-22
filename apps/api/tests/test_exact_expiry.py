"""PRD v0.23. Time is controlled on the server, never by a browser or webhook."""

from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest
from sqlalchemy import text
from test_access import headers, login
from test_assistant import ask, fetch
from test_procurement import plan_for
from test_relationships import write

from app import commercial as c
from app import procurement as p
from app import subscriptions as sub

pytest_plugins = ("test_access",)
pytestmark = pytest.mark.anyio
END = datetime(2027, 1, 31, 14, tzinfo=timezone.utc)
TICK = timedelta(microseconds=1)
URL = "subscriptions/simulate"


@pytest.fixture
def clock(monkeypatch):
    instant = [END - timedelta(days=14)]
    monkeypatch.setattr(p, "clock", lambda: instant[0])
    return instant


def event(action, **fields):
    return dict(action=action, confirmed=True, **fields)


async def desk(client):
    return await fetch(client, "subscriptions")


@pytest.mark.parametrize(
    "action,plan,days",
    [
        ("trial", "business", 14),
        ("trial", "enterprise", 30),
        ("paid", "business", 30),
        ("pilot", "enterprise_plus", 19),
    ],
)
async def test_exact_service_interval(client, clock, action, plan, days):
    start = END - timedelta(days=days)
    clock[0] = start
    async with client() as b:
        await plan_for(b)
        request = event(action, starts=start.isoformat(), ends=END.isoformat(), plan=plan)
        await write(b, URL, request)
        read = "reports/buyer/1/reports"
        before = await desk(b)
        assert before["entitled"] and "15:00:00 WAT" in before["message"]
        assert not before["reminders"]
        assert datetime.fromisoformat(before["end"]) == END
        for d in (14, 7):
            clock[0] = END - timedelta(days=d)
            status = await desk(b)
            assert len(status["reminders"]) == int(d < days)
            assert (await desk(b))["reminders"] == status["reminders"]
        clock[0] = END - TICK
        assert (await b.get(read)).status_code == 200
        for time in (END, END + TICK):
            clock[0] = time
            assert (await b.get(read)).status_code == 403
            assert (await desk(b))["state"] == "free"
            assert (await b.get("finance/2027-01")).status_code == 200
        if action == "trial":
            await write(b, URL, event("trial", plan=plan, starts=END.isoformat()), 1, 409)
        assert not (await desk(b))["reminders"]


async def test_late_transfer_confirm_once_and_admin_scope(client, clock):
    async with client() as b, client() as staff, client() as supplier, client() as outside:
        await plan_for(b)
        await plan_for(staff, 17)
        await login(supplier, 7)
        await login(outside, 1)
        initial = event("trial", plan="business", starts=clock[0].isoformat())
        await write(staff, URL, initial, status=403)
        await write(supplier, URL, initial, status=403)
        assert (await supplier.get("subscriptions")).status_code == 403
        await write(b, URL, initial)
        await write(staff, URL, event("request"), 1)
        assert "upgrade requested" in (await desk(b))["activity"][0]
        transfer = dict(plan="enterprise", channel="transfer", starts=END.isoformat())
        await write(b, URL, event("paid", **transfer), 2, 409)
        await write(b, URL, event("pending", **transfer), 2)
        pending = (await desk(b))["history"][0]
        assert not (await desk(staff))["history"]
        clock[0] = END
        assert "awaiting confirmation" in (await desk(b))["message"]
        proof = event("confirm", target=pending["id"])
        await write(outside, URL, proof, 0, 409)
        await write(staff, URL, proof, 3, 403)
        assert (await b.get("reports/buyer/1/reports")).status_code == 403
        clock[0] += timedelta(minutes=20)
        h = headers(3)
        for _ in range(2):
            await write(b, URL, proof, h=h)
        assert (await desk(b))["version"] == 4
        assert "receipt" in (await desk(b))["history"][0]["document"]
        await write(b, URL, proof, 4, 409)
        assert (await b.get("reports/buyer/4/advanced_ai")).status_code == 200
        clock[0] -= TICK
        assert (await desk(b))["state"] == "free"


async def test_renewal_and_stale_expiry(client, clock):
    async with client() as b:
        await plan_for(b)
        await write(b, URL, event("trial", plan="business", starts=clock[0].isoformat()))
        await write(b, URL, event("paid", plan="enterprise", starts=END.isoformat()), 1)
        clock[0] = END - timedelta(days=7)
        assert not (await desk(b))["reminders"]
        clock[0] = END
        assert (await desk(b))["plan"] == "Enterprise"
        assert (await b.get("reports/buyer/1/reports")).status_code == 403
        assert (await b.get("reports/buyer/2/reports")).status_code == 200
        await write(b, URL, event("cancel"), 2)
        assert (await desk(b))["entitled"]
        clock[0] = END + timedelta(days=30)
        assert (await desk(b))["state"] == "free"


async def test_report_preservation_scope_job_and_assistant(client, clock):
    clock[0] = END - timedelta(days=30)
    async with client() as b, client() as other, client() as staff:
        await plan_for(b)
        await login(other, 1)
        await plan_for(staff, 16)
        await write(b, URL, event("trial", plan="enterprise", starts=clock[0].isoformat()))
        path, answer = await ask(b, "Run advanced analysis")
        assert "Site exception review" in answer["answer"]
        _, answer = await ask(b, "When does my subscription end?")
        assert "WAT" in answer["answer"] and "Request pricing" in answer["answer"]
        assert not any(k in answer["answer"] for k in ("75,000", "250,000", "750,000"))
        saved = event("report", target="1")
        key = headers(1)
        await write(b, URL, saved, h=key)
        await write(b, URL, event("schedule", target="1"), 2)
        result = await desk(b)
        ref = "subscriptions/reports/" + next(iter(result["reports"]))
        assert (await other.get(ref)).status_code == 404
        assert (await staff.get(ref)).status_code == 403
        assert (await b.get(ref)).status_code == 200
        clock[0] = END
        assert "requires active access" in (await fetch(b, path))["turns"][-1]["result"]["answer"]
        await write(b, URL, event("release", target=result["jobs"][0]), 3, 403)
        await write(b, URL, saved, 3, 403)
        await write(b, URL, saved, h=key, status=403)
        assert len((await desk(b))["reports"]) == 1
        assert (await b.get(ref)).status_code == 200
        assert (await b.get("reports/buyer/1/file_exchange")).status_code == 403


async def test_final_check_rolls_back(client, clock, monkeypatch):
    async with client() as b:
        await plan_for(b)
        await write(b, URL, event("trial", plan="business", starts=clock[0].isoformat()))

        def slow(*_):
            clock[0] = END
            return {"cases": 0}

        monkeypatch.setattr(sub, "build_report", slow)
        await write(b, URL, event("report", target="1"), 1, 403)
        assert not (await desk(b))["reports"]
        assert client.connection.scalar(text("SELECT count(*) FROM software_reports")) == 0


async def test_notice_and_value():
    r = dict(
        id=uuid4(),
        status="paid",
        plan="business",
        site_limit=3,
        seat_limit=10,
        started=END - timedelta(days=30),
        confirmed_at=END - timedelta(days=30),
        expires=END,
        cancellation=False,
    )
    other = dict(r, id=uuid4(), started=END, expires=END + timedelta(days=30))
    assert not c.resolve([r, dict(r, id=uuid4())], END - TICK)
    assert not c.resolve([dict(r, confirmed_at=None)], END - TICK)
    assert not c.resolve(
        [dict(r, plan="enterprise_plus", contract_ref="DEMO", seat_limit=None)], END - TICK
    )
    assert not sub.notice([r], r, 7, END - timedelta(days=7), False)
    assert not sub.notice([r], r, 7, END - timedelta(days=6))
    assert "confirmed through" in sub.notice([r, other], r, 0, END)
    assert "now on Free" in sub.notice([r], r, 0, END)
    credit = dict(credit_note="CN-01", kobo=24000000, approved=True)
    assert sub.value_summary([dict(credit, approved=False), dict(kobo=24000000)]) == 0
    assert sub.value_summary([credit, credit]) == 24000000
    assert sub.value_summary([credit, credit, dict(reversal="CN-01")]) == 0
