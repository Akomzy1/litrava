"""Redacted, market-scoped follow-up. Never edits underlying jobs or balances."""

from datetime import datetime, timedelta
from typing import Literal
from uuid import UUID, uuid5

from fastapi import HTTPException
from pydantic import BaseModel, Field

from app import finance
from app.domain.procurement import WAT, Plan, reason
from app.identity import Input
from app.relationships import run


class FollowUp(Input):
    step: Literal["claim", "escalate", "close", "reopen", "retry"]
    proof: str = Field(pattern=r"^DEMO-[A-Z0-9-]{3,32}$")
    confirmed: Literal[True]


class Activity(BaseModel):
    step: str
    proof: str
    at_time: datetime
    next_update: datetime | None
    owner: UUID
    request_id: UUID
    revision: int


class DeskTicket(BaseModel):
    id: UUID
    zone: UUID
    category: str
    opened: datetime
    source_open: bool = True
    history: list[Activity] = []
    actions: list[str] = []
    late: bool = False


def candidates(conn, ids, now):
    out = {}

    def add(kind, key, area, when):
        ref = uuid5(key, "simulation/" + kind + "/" + str(area))
        out[ref] = DeskTicket(id=ref, zone=area, category=kind, opened=when)

    for row in run(
        conn,
        """SELECT c.id,r.valid_to,min(a.zone_id::text)::uuid AS zone
        FROM credentials c JOIN reviews r ON (r.credential_id,r.version)=(c.id,c.version)
        JOIN service_areas a ON a.organisation_id=c.organisation_id
        WHERE c.product='AGO' AND c.activity='supply' AND r.valid_to<=:now AND a.zone_id=ANY(:ids)
        AND (c.zone_id IS NULL OR a.zone_id=c.zone_id) GROUP BY c.id,r.valid_to""",
        ids=ids,
        now=now,
    ):
        add("Expired credentials", row.id, row.zone, row.valid_to)
    for row in run(
        conn,
        """SELECT r.id,r.opened_at,s.zone_id FROM procurement_requests p
        JOIN procurement_rounds r ON r.request_id=p.id AND r.revision=p.version
        JOIN sites s ON s.id=p.site WHERE s.zone_id=ANY(:ids)
        AND NOT EXISTS(SELECT 1 FROM bookings b WHERE b.round_id=r.id)""",
        ids=ids,
    ):
        add("Open requests", row.id, row.zone_id, row.opened_at)
    for row in run(
        conn,
        """SELECT b.id,b.status,b.approved_at,s.zone_id,
        CASE WHEN b.status IN ('expired','awaiting_supplier') THEN b.confirm_by
          WHEN b.status='booked' THEN CAST(b.details->>'dispatch_by' AS timestamptz)
          WHEN b.status IN ('in_transit','awaiting_receipt') THEN CAST(b.snapshot->'plan'->>'deadline' AS timestamptz)
        END AS due, b.payment, EXISTS(
          SELECT 1 FROM booking_events e WHERE e.job=b.id AND e.data ? 'drop'
          AND e.data->'drop'->>'accepted_l' <> e.data->'drop'->>'reported_l'
        ) AS mismatch,
        EXISTS(SELECT 1 FROM booking_alerts n WHERE n.job=b.id AND n.event LIKE 'Eligibility changed%') AS hold
        FROM bookings b JOIN procurement_requests p ON p.id=b.request_id
        JOIN sites s ON s.id=p.site WHERE s.zone_id=ANY(:ids)""",
        ids=ids,
    ):
        if row.due and row.due <= now:
            add("Missed milestones", row.id, row.zone_id, row.due)
        if row.status == "disputed":
            add("Delivery disputes", row.id, row.zone_id, row.approved_at)
        if row.payment == "contested" or row.mismatch:
            add("Payment or volume anomaly", row.id, row.zone_id, row.approved_at)
        if row.hold and row.status in ("awaiting_supplier", "booked"):
            add("Eligibility review", row.id, row.zone_id, row.approved_at)
        # Optional simulated secondary channel. The in-app receipt always survives.
        add("Pending alert", row.id, row.zone_id, row.approved_at)
    for bill in run(
        conn,
        finance.SQL + "s.zone_id=ANY(:ids) AND b.verified AND b.due<:today",
        ids=ids,
        today=finance.today(),
    ).mappings():
        if finance.totals(conn, bill).collectible > 0:
            zone = run(
                conn, "SELECT zone_id FROM sites WHERE id=:site", site=bill["site"]
            ).scalar_one()
            add(
                "Overdue bills",
                bill["id"],
                zone,
                datetime.combine(bill["due"] + timedelta(days=1), datetime.min.time(), WAT),
            )
    return out


def tickets(conn, ids, now, a):
    out = candidates(conn, ids, now)
    for row in run(
        conn,
        """SELECT * FROM case_steps WHERE zone=ANY(:ids)
        ORDER BY ticket,revision""",
        ids=ids,
    ).mappings():
        key = row["ticket"]
        if key not in out:
            out[key] = DeskTicket(
                id=key,
                zone=row["zone"],
                category=row["category"],
                opened=row["opened"],
                source_open=False,
            )
        out[key].history.append(Activity(**row))
    for t in out.values():
        last = t.history[-1] if t.history else None
        if t.category == "Pending alert":
            t.actions = [] if last else ["retry"]
            t.source_open = not last
        elif not last:
            t.actions = ["claim"]
        elif last.step == "close":
            t.actions = ["reopen"]
        elif last.owner == a["member"]:
            t.actions = ["escalate", "close"]
        due = last.next_update if last else t.opened + timedelta(hours=24)
        t.late = bool(due and now > due)
    return out


def follow(conn, request, a, ticket, body):
    if body.step not in ticket.actions:
        raise HTTPException(409, "Review the current assignment and available actions.")
    now = run(conn, "SELECT clock_timestamp()").scalar_one()
    due = (
        None
        if body.step in ("retry", "close")
        else now + timedelta(hours=2 if body.step == "escalate" else 24)
    )
    run(
        conn,
        """INSERT INTO case_steps(ticket,revision,zone,category,owner,step,proof,at_time,next_update,request_id,opened)
        VALUES(:id,:v,:zone,:category,:owner,:step,:proof,:now,:due,:ref,:opened)""",
        id=ticket.id,
        v=len(ticket.history) + 1,
        zone=ticket.zone,
        category=ticket.category,
        owner=a["member"],
        step=body.step,
        proof=body.proof,
        now=now,
        due=due,
        ref=request.state.request_id,
        opened=ticket.opened,
    )


def score(conn, ids, now, days):
    start = now - timedelta(days=days)
    rounds = run(
        conn,
        """SELECT r.id,r.opened_at,r.plan FROM procurement_rounds r
        JOIN procurement_requests p ON p.id=r.request_id JOIN sites s ON s.id=p.site
        WHERE s.zone_id=ANY(:ids) AND r.opened_at BETWEEN :start AND :mature
        AND r.plan->>'mode' IN ('marketplace','hybrid')""",
        ids=ids,
        start=start,
        mature=now - timedelta(minutes=15),
    ).all()
    competitive = 0
    gaps = []
    for rid, opened, raw in rounds:
        plan = Plan.model_validate(raw)
        sellers = {}
        for q in run(
            conn,
            """SELECT * FROM private_offers WHERE round_id=:id AND submitted_at<=:cutoff
          ORDER BY submitted_at,revision""",
            id=rid,
            cutoff=opened + timedelta(minutes=15),
        ):
            amount = q.unit_kobo * plan.litres + q.delivery_kobo + q.additional_kobo
            if q.stock and not reason(plan, q.arrival, q.expires, amount, q.submitted_at):
                sellers[q.supplier] = amount
        competitive += len(sellers) >= 2
        # Only seller-submitted delivered costs. No prices or individual bids leave this function.
        if len(sellers) >= 2:
            gaps.append(max(sellers.values()) - min(sellers.values()))
    mature = run(
        conn,
        """WITH dates AS (SELECT d.site,max(d.next_date) AS due FROM refill_dates d
        JOIN sites s ON s.id=d.site WHERE s.zone_id=ANY(:ids) GROUP BY d.site)
        SELECT count(*),count(*) FILTER (WHERE EXISTS(SELECT 1 FROM bookings b
            JOIN procurement_requests p ON p.id=b.request_id WHERE p.site=d.site AND
            (b.approved_at AT TIME ZONE 'Africa/Lagos')::date BETWEEN d.due AND d.due+14))
        FROM dates d WHERE d.due+14 BETWEEN CAST(:start AS date) AND CAST(:end AS date)-1""",
        ids=ids,
        start=start.astimezone(WAT).date(),
        end=now.astimezone(WAT).date(),
    ).one()
    usage = run(
        conn,
        """WITH weekly AS (SELECT b.supplier,
        count(DISTINCT floor(extract(epoch FROM (:end-e.recorded))/604800)) AS weeks
        FROM bills b JOIN sites s ON s.id=b.site LEFT JOIN finance_events e ON e.bill=b.id
        AND e.party='finance' AND e.recorded>:start AND e.recorded<:end
        WHERE s.zone_id=ANY(:ids) AND b.origin IN ('direct','imported') AND b.issued<CAST(:end AS date)
        GROUP BY b.supplier)
        SELECT count(*),count(*) FILTER(WHERE weeks>=3) FROM weekly""",
        ids=ids,
        start=now - timedelta(days=28),
        end=now,
    ).one()

    def ratio(n, d):
        return f"{n} / {d}" if d else "Insufficient data"

    return {
        "Two eligible offers in 15 min": ratio(competitive, len(rounds)),
        "Repeat sites within 14 days": ratio(mature[1], mature[0]),
        "Supplier ledger use · 3 of 4 weeks": ratio(usage[1], usage[0]),
        "Comparable offer sets": ratio(len(gaps), len(rounds)),
        "Signed savings": "No signed baseline",
        "Paid adoption": "No live billing",
        "Contribution": "No verified cost ledger",
    }
