"""Market-scoped simulation desk. No buyer identities, offer details or site coordinates."""

import hashlib
import hmac
import json
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from typing import Literal
from uuid import UUID, uuid4

from fastapi import HTTPException, Request
from pydantic import BaseModel, Field, model_validator

from app import journal, oversight
from app.identity import Input, Receipt, actor, audit, command, require
from app.register import assess
from app.relationships import run


class ZoneDecision(Input):
    action: Literal["activate", "suspend", "create"]
    evidence: str = Field(pattern=r"^DEMO-[A-Z0-9-]{3,32}$")
    reason: Literal["Boundary checked", "Coverage reviewed", "Safety review", "Evidence expired"]
    confirmed: Literal[True]
    name: str | None = Field(None, pattern=r"^[A-Za-z][A-Za-z -]{2,39}$")
    bounds: list[float] | None = Field(None, min_length=4, max_length=4)

    @model_validator(mode="after")
    def shape(self):
        if self.action == "create":
            if not self.name or self.name.strip() != self.name or not self.bounds:
                raise ValueError("Name and boundary required")
            w, s, e, n = self.bounds
            if not (-180 <= w < e <= 180 and -90 <= s < n <= 90):
                raise ValueError("Boundary out of range")
        elif self.name is not None or self.bounds is not None:
            raise ValueError("Activation cannot edit a boundary")
        return self


class Entry(BaseModel):
    zone_id: UUID
    revision: int
    member: UUID
    action: str
    recorded_at: datetime
    request_id: UUID
    evidence: str
    reason: str
    previous: str
    role: Literal["reviewer", "zone_reviewer"]
    source: Literal["operations"] = "operations"
    scope: Literal["AGO/supply/simulation"] = "AGO/supply/simulation"
    footprint: str


class Signed(Entry):
    seal: str


class ZoneHistory(BaseModel):
    events: list[Signed]
    follow_up: list[oversight.DeskTicket]
    mode: Literal["simulation"] = "simulation"


class ReviewedZone(BaseModel):
    id: UUID
    market: str
    name: str
    lga: str
    bounds: list[float]
    enabled: bool
    version: int
    suppliers: int
    capacity_l: int
    can_activate: bool
    can_create: bool
    last: Signed | None


class Gap(BaseModel):
    zone_id: UUID
    segment: str
    outcome: str
    searches: int


class Overview(BaseModel):
    zones: list[ReviewedZone]
    gaps: list[Gap]
    queues: dict[str, int]
    tickets: list[oversight.DeskTicket]
    metrics: dict[str, str]
    as_of: datetime
    days: int
    due: int
    on_time: int
    mode: Literal["simulation"] = "simulation"


def sign(entry, secret):
    body = json.dumps(
        entry.model_dump(mode="json", exclude={"seal"}), sort_keys=True, separators=(",", ":")
    )
    return hmac.new(
        secret.encode(), ("zone-history/v1/" + body).encode(), hashlib.sha256
    ).hexdigest()


SCOPE = """ FROM service_zones z JOIN markets m ON m.code=z.market AND m.preview
 JOIN simulation_zones e ON e.zone_id=z.id JOIN ops_markets g ON g.market=m.code
 WHERE g.member=:member AND z.preview """
# Store the canonical shape in the signed input rather than rely on a mutable name.
FOOTPRINT = """concat_ws('|',z.name,z.market,z.lga,z.neighbourhood,z.ops_parent,
    ST_AsEWKT(z.boundary),z.version)"""


def history(conn, a, secret):
    rows = run(
        conn,
        "SELECT h.*,"
        + FOOTPRINT
        + " AS footprint FROM zone_history h JOIN service_zones z ON z.id=h.zone_id JOIN ops_markets g ON g.market=z.market JOIN markets m ON m.code=g.market WHERE g.member=:member AND m.preview AND z.preview ORDER BY h.zone_id,h.revision",
        member=a["member"],
    )
    by_zone = defaultdict(list)
    for r in rows.mappings():
        item = Signed(**r)
        events = by_zone[item.zone_id]
        previous = events[-1].seal if events else ""
        if (
            item.revision != len(events) + 1
            or item.previous != previous
            or not hmac.compare_digest(sign(item, secret), item.seal)
        ):
            raise HTTPException(
                409, "Zone history failed verification. Pause changes and investigate."
            )
        events.append(item)
    return by_zone


def zones(conn, a):
    return (
        run(
            conn,
            """SELECT z.id,z.market,z.name,z.lga,z.ops_parent,e.enabled,
        ARRAY[ST_XMin(z.boundary),ST_YMin(z.boundary),ST_XMax(z.boundary),ST_YMax(z.boundary)] AS bounds,
        """
            + FOOTPRINT
            + " AS footprint "
            + SCOPE
            + " ORDER BY z.name",
            member=a["member"],
        )
        .mappings()
        .all()
    )


def validate(zone, events):
    if (zone["ops_parent"] and not events) or (
        events and zone["enabled"] != (events[-1].action == "activate")
    ):
        raise HTTPException(409, "Zone state differs from the signed record.")


def access(conn, request, write=False):
    a = actor(conn, request)
    if a["kind"] != "operations" or a["role"] != "zone_reviewer":
        require(a, "operations", "reviewer")
    if not run(conn, "SELECT 1 FROM ops_markets WHERE member=:member", member=a["member"]).first():
        raise HTTPException(403, "No market assigned.")
    # Keep decisions and shortlist checks serial with respect to one another.
    run(
        conn,
        "SELECT pg_advisory_xact_lock(281501)"
        if write
        else "SELECT pg_advisory_xact_lock_shared(281501)",
    )
    return a


def revise(conn, a, request, zone, body, events, secret):
    identifier = zone["id"]
    if body.action == "create":
        if zone["ops_parent"] or not zone["enabled"]:
            raise HTTPException(409, "Choose an enabled reference area.")
        identifier = uuid4()
        w, s, e, n = body.bounds
        result = run(
            conn,
            """WITH shape AS (SELECT ST_MakeEnvelope(:w,:s,:e,:n,4326) AS box)
          INSERT INTO service_zones(id,name,market,lga,neighbourhood,ops_parent,created_by,boundary,sample_point,preview)
          SELECT :id,:name,z.market,z.lga,:name,z.id,:actor,box,ST_Centroid(box),true
          FROM service_zones z CROSS JOIN shape WHERE z.id=:parent AND ST_Covers(z.boundary,box)
          AND NOT ST_Equals(z.boundary,box) AND NOT EXISTS
            (SELECT 1 FROM service_zones x WHERE x.market=z.market AND lower(x.name)=lower(:name))
          ON CONFLICT DO NOTHING RETURNING id""",
            id=identifier,
            parent=zone["id"],
            name=body.name,
            actor=str(a["member"]),
            w=w,
            s=s,
            e=e,
            n=n,
        ).scalar()
        if not result:
            raise HTTPException(
                409, "Use a unique name and a smaller boundary inside the reference area."
            )
        run(conn, "INSERT INTO simulation_zones(zone_id,enabled) VALUES (:id,false)", id=identifier)
        zone = next(z for z in zones(conn, a) if z["id"] == identifier)
        events = []
    else:
        enabled = body.action == "activate"
        if enabled == zone["enabled"]:
            raise HTTPException(409, "That status is already in effect.")
        if enabled and events and events[-1].member == a["member"]:
            raise HTTPException(403, "A different reviewer must activate this zone.")
        run(
            conn,
            "UPDATE simulation_zones SET enabled=:enabled WHERE zone_id=:id",
            enabled=enabled,
            id=identifier,
        )
    entry = Entry(
        zone_id=identifier,
        revision=len(events) + 1,
        member=a["member"],
        role=a["role"],
        action=body.action,
        recorded_at=datetime.now(timezone.utc),
        request_id=request.state.request_id,
        evidence=body.evidence,
        reason=body.reason,
        previous=events[-1].seal if events else "",
        footprint=zone["footprint"],
    )
    run(
        conn,
        """INSERT INTO zone_history(zone_id,revision,member,role,action,recorded_at,request_id,evidence,reason,previous,seal)
        VALUES(:zone_id,:revision,:member,:role,:action,:recorded_at,:request_id,:evidence,:reason,:previous,:seal)""",
        **entry.model_dump(),
        seal=sign(entry, secret),
    )


def capacity(conn):
    lanes = run(
        conn,
        """SELECT DISTINCT w.supplier,w.zone_id,w.revision
        FROM service_windows w JOIN supplier_profiles p ON p.organisation_id=w.supplier
        JOIN demo_suppliers d ON d.code=p.supplier JOIN discovery_profiles f ON f.supplier=w.supplier
        WHERE f.opt_in AND d.eligible AND d.verified AND d.payment='prepaid'""",
    ).all()
    counts = defaultdict(int)
    litres = defaultdict(int)
    for supplier in {r.supplier for r in lanes}:
        for area in assess(conn, supplier):
            if not area.reason and (supplier, area.zone_id, area.revision) in lanes:
                counts[area.zone_id] += 1
                litres[area.zone_id] += area.capacity_l
    return counts, litres


def indicators(conn, ids, now, days):
    report = run(
        conn,
        """SELECT
        count(*) FILTER (WHERE (b.status='awaiting_supplier' AND b.confirm_by<=:now)
         OR (b.status='booked' AND CAST(b.details->>'dispatch_by' AS timestamptz)<=:now)
         OR (b.status IN ('in_transit','awaiting_receipt') AND deadline<=:now)) AS late,
        count(*) FILTER (WHERE deadline BETWEEN :start AND :now) AS due,
        count(*) FILTER (WHERE deadline BETWEEN :start AND :now AND b.status='delivered'
          AND CAST(b.details->>'accepted_at' AS timestamptz)<=deadline
          AND b.details->>'accepted_l'=b.snapshot->'plan'->>'litres') AS fulfilled,
        count(*) FILTER (WHERE b.status='disputed' AND NOT EXISTS (
          SELECT 1 FROM bills f WHERE f.job=b.id AND f.data->'case'->>'stage'='closed')) AS disputed
        FROM bookings b JOIN procurement_requests p ON p.id=b.request_id JOIN sites s ON s.id=p.site
        CROSS JOIN LATERAL (SELECT CAST(b.snapshot->'plan'->>'deadline' AS timestamptz) AS deadline) d
        WHERE s.zone_id=ANY(:ids)""",
        ids=ids,
        now=now,
        start=now - timedelta(days=days),
    ).one()
    return report.due, report.fulfilled


def operations(api, engine, secret):
    @api.get("/operations")
    def desk(request: Request, days: Literal["7", "30", "90"] = "30") -> Overview:
        with engine.begin() as conn:
            a = access(conn, request)
            now = run(conn, "SELECT clock_timestamp()").scalar()
            records = history(conn, a, secret)
            counts, litres = capacity(conn)
            items = []
            for z in zones(conn, a):
                events = records[z["id"]]
                validate(z, events)
                last = events[-1] if events else None
                items.append(
                    ReviewedZone(
                        **z,
                        version=len(events),
                        last=last,
                        can_create=not z["ops_parent"] and z["enabled"],
                        can_activate=not z["enabled"] and (not last or last.member != a["member"]),
                        suppliers=counts[z["id"]],
                        capacity_l=litres[z["id"]],
                    )
                )
            ids = [z.id for z in items]
            gaps = run(
                conn,
                """SELECT zone_id,segment,outcome,count(*) AS searches
                FROM coverage_samples WHERE zone_id=ANY(:ids)
                AND day BETWEEN CAST(:now AT TIME ZONE 'Africa/Lagos' AS date)-:span
                AND CAST(:now AT TIME ZONE 'Africa/Lagos' AS date)
                GROUP BY zone_id,segment,outcome HAVING count(DISTINCT cohort)>=3
                ORDER BY zone_id,segment,outcome""",
                ids=ids,
                now=now,
                span=int(days) - 1,
            ).mappings()
            due, met = indicators(conn, ids, now, int(days))
            current = list(oversight.tickets(conn, ids, now, a).values())
            queues = {
                k: 0
                for k in (
                    "Expired credentials",
                    "Missed milestones",
                    "Delivery disputes",
                    "Open requests",
                    "Overdue bills",
                    "Payment or volume anomaly",
                    "Eligibility review",
                    "Pending alert",
                )
            }
            for ticket in current:
                if ticket.source_open:
                    queues[ticket.category] += 1
            general = a["role"] == "reviewer"
            return Overview(
                zones=items,
                as_of=now,
                days=int(days),
                gaps=[Gap(**x) for x in gaps],
                queues=queues,
                tickets=current if general else [],
                metrics=oversight.score(conn, ids, now, int(days)) if general else {},
                due=due,
                on_time=met,
            )

    @api.get("/operations/audit")
    def export(request: Request) -> ZoneHistory:
        with engine.begin() as conn:
            a = access(conn, request)
            records = history(conn, a, secret)
            areas = zones(conn, a)
            for z in areas:
                validate(z, records[z["id"]])
            journal.verify(conn, secret)
            visible = []
            if a["role"] == "reviewer":
                visible = list(
                    oversight.tickets(
                        conn,
                        [z["id"] for z in areas],
                        run(conn, "SELECT clock_timestamp()").scalar(),
                        a,
                    ).values()
                )
            audit(conn, a["member"], "operations.audit.read")
            return ZoneHistory(
                follow_up=visible, events=[e for events in records.values() for e in events]
            )

    @api.post("/operations/tickets/{identifier}")
    def update_ticket(request: Request, identifier: UUID, body: oversight.FollowUp) -> Receipt:
        with engine.begin() as conn:
            a = access(conn, request, True)
            require(a, "operations", "reviewer")
            ids = [z["id"] for z in zones(conn, a)]
            current = oversight.tickets(
                conn, ids, run(conn, "SELECT clock_timestamp()").scalar(), a
            )
            ticket = current.get(identifier)
            if not ticket:
                raise HTTPException(404, "Issue outside your review scope.")
            return command(
                conn,
                request,
                a,
                "desk." + body.step,
                identifier,
                len(ticket.history),
                body,
                lambda: oversight.follow(conn, request, a, ticket, body),
            )

    @api.post("/operations/zones/{identifier}")
    def decide(request: Request, identifier: UUID, body: ZoneDecision) -> Receipt:
        with engine.begin() as conn:
            a = access(conn, request, True)
            zone = next((z for z in zones(conn, a) if z["id"] == identifier), None)
            if not zone:
                raise HTTPException(404, "Area outside your review scope.")
            events = history(conn, a, secret)[identifier]
            validate(zone, events)
            return command(
                conn,
                request,
                a,
                "zone." + body.action,
                identifier,
                len(events),
                body,
                lambda: revise(conn, a, request, zone, body, events, secret),
            )
