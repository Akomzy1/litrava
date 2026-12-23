"""Simulation-only buyer measurements, case history and authorised board views."""

import json
from datetime import timedelta, timezone
from typing import Literal

from fastapi import Request
from pydantic import BaseModel, Field

from app import commercial, enterprise, journal, portfolio, procurement, subscriptions
from app.domain.close import period, require
from app.domain.procurement import WAT
from app.domain.usage import Movement, Plant, Swipe, UsageResult, UsageReview, plant, swipe
from app.identity import Input, Receipt, actor, audit, command
from app.relationships import run


class OperatingCommand(Input):
    confirmed: Literal[True]
    term: int = Field(gt=0)
    entry: Plant | Swipe | Movement | UsageReview = Field(discriminator="kind")


class OperatingItem(BaseModel):
    revision: int
    reference: str
    kind: str
    owner: str
    at: str
    source: dict[str, str]
    result: UsageResult
    state: str
    steps: list[str]
    decisions: list[str]


class OperatingDesk(BaseModel):
    month: str
    expires: str
    term: int
    revision: int
    destinations: dict[str, str]
    items: list[OperatingItem]


class OperatingSite(BaseModel):
    name: str
    month: str
    centre: str
    version: int
    sources: list[str]
    close_version: int | None
    invoiced: int | None
    issued: int | None
    variance: int | None
    card_kobo: int | None
    open_cases: int
    quality: list[str]


class OperatingBoard(BaseModel):
    expires: str
    months: list[str]
    records: list[OperatingSite]
    totals: list[dict[str, int | None]]


def seal(conn, a, month, revision, member, time, payload, previous):
    return journal.stamp(
        conn.info["evidence_key"],
        dict(
            purpose="usage/v1",
            organisation=str(a["org"]),
            site=str(a["site_id"]),
            month=month,
            revision=revision,
            member=str(member),
            time=time.astimezone(timezone.utc).isoformat(),
            payload=payload,
            previous=previous,
        ),
    )


def events(conn, a, month):
    rows = run(
        conn,
        """SELECT * FROM operating_evidence WHERE organisation=:org AND site=:site AND period=:month ORDER BY revision""",
        org=a["org"],
        site=a["site_id"],
        month=period(month),
    ).all()
    previous = ""
    for n, r in enumerate(rows, 1):
        require(
            r.revision == n
            and r.reference == r.payload["source"]["reference"]
            and r.seal == seal(conn, a, month, n, r.member, r.recorded, r.payload, previous),
            "Check operating evidence integrity.",
        )
        previous = r.seal
    return rows


def previous(month):
    start = period(month)
    return (start - timedelta(days=1)).strftime("%Y-%m") if month != "2000-01" else None


def add(conn, a, month, rows, source, result):
    n = len(rows) + 1
    now = procurement.clock()
    payload = dict(source=source, result=result.model_dump())
    stamp = seal(conn, a, month, n, a["member"], now, payload, rows[-1].seal if rows else "")
    run(
        conn,
        """INSERT INTO operating_evidence VALUES(:org,:site,:month,:n,:ref,:member,:now,CAST(:payload AS jsonb),:stamp)""",
        org=a["org"],
        site=a["site_id"],
        month=period(month),
        n=n,
        ref=source["reference"],
        member=a["member"],
        now=now,
        payload=json.dumps(payload),
        stamp=stamp,
    )


def sources(rows, kind):
    return [r.payload["source"] for r in rows if r.payload["source"]["kind"] == kind]


def cases(a, rows):
    result = {}
    opened = {}
    for r in rows:
        x = r.payload["source"]
        when = subscriptions.stamp(r.recorded)
        if x["kind"] == "review":
            item = result[x["target"]]
            item.state = {"resolve": "resolved", "escalate": "escalated", "appeal": "appealed"}[
                x["step"]
            ]
            item.owner = x["owner"]
            elapsed = max(0, int((r.recorded - opened[x["target"]]).total_seconds() // 60))
            item.decisions.append(
                f"{when} · {x['step']} · {x['reason']} · {r.reference} · {item.owner} · {elapsed} min from opening"
            )
            continue
        opened[r.reference] = r.recorded
        reading = UsageResult.model_validate(r.payload["result"])
        result[r.reference] = OperatingItem(
            reference=r.reference,
            revision=r.revision,
            kind=x["kind"],
            owner=x["owner"],
            at=when,
            source={
                k: str(v) if v is not None else "Unknown"
                for k, v in x.items()
                if k not in ("reference", "owner", "kind")
            },
            result=reading,
            state="open" if reading.flags else "recorded",
            decisions=[],
            steps=[],
        )
    for r in rows:
        if r.reference not in result:
            continue
        item = result[r.reference]
        if item.state == "resolved":
            item.steps = ["appeal"]
        elif item.state != "recorded":
            if item.state != "escalated":
                item.steps.append("escalate")
            if r.member != a["member"]:
                item.steps.append("resolve")
    return result


def allowed(conn, a, term):
    return {str(g.id): g for g in portfolio.permitted(conn, a, term) if g.id != a["site_id"]}


def require_unique(conn, a, x):
    codes = [x.reference]
    if isinstance(x, Movement):
        codes.extend([x.dispatch, x.acceptance])
    if isinstance(x, Swipe):
        codes.extend(v for v in (x.receipt, x.proof) if v)
    require(len(set(codes)) == len(codes), "Provide distinct evidence references.")
    found = run(
        conn,
        """SELECT 1 FROM operating_evidence e WHERE organisation=:org AND
            (reference=ANY(:codes) OR payload->'source'->>'dispatch'=ANY(:codes)
            OR payload->'source'->>'acceptance'=ANY(:codes)
            OR payload->'source'->>'receipt'=ANY(:codes) OR payload->'source'->>'proof'=ANY(:codes)) LIMIT 1""",
        org=a["org"],
        codes=codes,
    ).first()
    require(not found, "Evidence unavailable or previously recorded. Review the reference.")


def record(conn, a, term, month, rows, x):
    require_unique(conn, a, x)
    source = x.model_dump()
    result = UsageResult(metrics={}, flags=[], notes=[])
    if isinstance(x, Plant):
        require(
            not any(
                s["tank"] == x.tank or s["generator"] == x.generator for s in sources(rows, "plant")
            ),
            "Use a single monthly balance for each tank and generator.",
        )
        movements = [s for s in sources(rows, "transfer") if s["tank"] == x.tank]
        prior = None
        if previous(month):
            prior = next(
                (
                    s["closing"]
                    for s in sources(events(conn, a, previous(month)), "plant")
                    if s["tank"] == x.tank and s["dip_verified"]
                ),
                None,
            )
        result = plant(x, month, movements, prior)
    elif isinstance(x, Swipe):
        result = swipe(x, month, sources(rows, "card"))
    elif isinstance(x, Movement):
        dest = allowed(conn, a, term).get(x.destination)
        require(dest, "Choose a different enabled destination you manage.", 403)
        other = dict(a, site_id=dest.id)
        enterprise.paid(conn, other, term["version"])
        peer = events(conn, other, month)
        require(
            all(
                not any(s["tank"] == tank for s in sources(items, "plant"))
                for items, tank in ((rows, x.tank), (peer, x.receiving))
            ),
            "Record paired transfers before closing either tank.",
        )
        source = x.model_dump(exclude={"destination", "receiving"})
        source["direction"] = "out"
        add(conn, other, month, peer, dict(source, tank=x.receiving, direction="in"), result)
        audit(conn, a["member"], "usage.transfer.in", dest.id)
    else:
        item = cases(a, rows).get(x.target)
        require(
            item and x.step in item.steps,
            "Check case status. Resolution requires a different reviewer.",
            403,
        )
    add(conn, a, month, rows, source, result)


def desk(conn, a, month):
    term = portfolio.current(conn, a)
    rows = events(conn, a, month)
    targets = {k: f"{g.name} · {g.centre}" for k, g in allowed(conn, a, term).items()}
    result = OperatingDesk(
        month=month,
        term=term["version"],
        expires=term["expires"].isoformat(),
        revision=len(rows),
        destinations=targets,
        items=list(cases(a, rows).values()),
    )
    audit(conn, a["member"], "usage.read", a["site_id"])
    enterprise.paid(conn, a, term["version"])
    return result


def site_view(conn, a, month, g):
    rows = events(conn, a, month)
    items = list(cases(a, rows).values())
    plants = sources(rows, "plant")
    cards = sources(rows, "card")
    tanks = {x["tank"] for x in plants}
    complete = bool(plants) and all(x["tank"] in tanks for x in sources(rows, "transfer"))
    quality = []

    def total(numbers):
        return sum(numbers) if complete and None not in numbers else None

    variance = total([item.result.metrics["variance"] for item in items if item.kind == "plant"])
    used = total([x["issues"] for x in plants])
    if any(i.result.flags for i in items if i.kind == "plant"):
        quality.append("Plant exceptions recorded. Check the source decisions.")
    if variance is None:
        quality.append("Incomplete tank evidence")
    if not cards:
        quality.append("No card records")
    elif any(i.result.flags for i in items if i.kind == "card"):
        quality.append("Card spend includes flagged entries")
    ledger = enterprise.history(conn, a, month, conn.info["evidence_key"])
    close = enterprise.latest(ledger, month)
    signed = close["phase"] == "closed"
    if not signed:
        quality.append("No signed invoice total")
    return OperatingSite(
        name=g.name,
        centre=g.centre,
        month=month,
        version=len(rows),
        sources=[r.reference for r in rows],
        close_version=len(ledger) if signed else None,
        invoiced=close["recognition"]["billed"] if signed else None,
        issued=used,
        variance=variance,
        card_kobo=sum(c["spend"] for c in cards) if cards else None,
        open_cases=sum(i.state in ("open", "appealed", "escalated") for i in items),
        quality=quality,
    )


def board(conn, a, month):
    term = portfolio.current(conn, a)
    require(
        "board_pack" in commercial.rights(term, procurement.clock()), "Board pack unavailable.", 403
    )
    months = [month] + ([previous(month)] if previous(month) else [])
    records = []
    totals = []
    for m in months:
        group = []
        for g in portfolio.permitted(conn, a, term):
            local = dict(a, site_id=g.id)
            enterprise.paid(conn, local, term["version"])
            group.append(site_view(conn, local, m, g))
        records.extend(group)
        result = {}
        for key in ("invoiced", "issued", "variance", "card_kobo", "open_cases"):
            values = [getattr(row, key) for row in group]
            value = sum(values) if values and None not in values else None
            require(value is None or abs(value) <= 2**53 - 1, "Review individual sites.")
            result[key] = value
        totals.append(result)
    audit(conn, a["member"], "usage.board", a["site_id"])
    enterprise.paid(conn, a, term["version"])
    return OperatingBoard(
        months=months, records=records, totals=totals, expires=term["expires"].isoformat()
    )


def install(api, engine):
    @api.get("/usage/{month}")
    def operating_desk(month: str, request: Request) -> OperatingDesk:
        with engine.begin() as conn:
            return desk(conn, actor(conn, request), month)

    @api.get("/usage/{month}/board")
    def operating_board(month: str, request: Request) -> OperatingBoard:
        with engine.begin() as conn:
            return board(conn, actor(conn, request), month)

    @api.post("/usage/{month}")
    def operating_record(month: str, request: Request, body: OperatingCommand) -> Receipt:
        with engine.begin() as conn:
            a = actor(conn, request)
            enterprise.scope(conn, a)
            term = enterprise.paid(conn, a, body.term)
            require(
                month < procurement.clock().astimezone(WAT).strftime("%Y-%m"),
                "Record a completed month in Lagos.",
            )
            rows = events(conn, a, month)
            result = command(
                conn,
                request,
                a,
                "usage." + body.entry.kind + "." + month,
                a["site_id"],
                len(rows),
                body,
                lambda: record(conn, a, term, month, rows, body.entry),
            )
            enterprise.paid(conn, a, body.term)
            return result
