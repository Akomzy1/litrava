"""Cross-site drafts use the existing sealed monthly ledger, never the order book."""

from typing import Literal

from fastapi import Request
from pydantic import BaseModel, Field

from app import enterprise as close
from app import portfolio
from app.domain.allocation import portions
from app.domain.close import REF, fingerprint, identities, period, require, summary
from app.identity import Input, Receipt, actor, audit, command
from app.relationships import run


class AllocationSite(Input):
    site: str = Field(pattern=r"^[0-9a-f-]{36}$")
    weight: int = Field(gt=0, le=1000000)
    ordered: int = Field(0, ge=0, le=1000000)
    accepted: int = Field(0, ge=0, le=1000000)
    billed: int = Field(0, ge=0, le=1000000)
    receipt: str = Field("", pattern="^(" + REF + ")?$")


class AllocationBatch(Input):
    term: int = Field(gt=0)
    reference: str = Field(pattern="^" + REF + "$")
    drops: list[AllocationSite] = Field(min_length=2, max_length=5)
    source: str = Field("", max_length=650)
    costs: list[int] | None = Field(None, min_length=3, max_length=3)


class ConfirmAllocation(AllocationBatch):
    digest: str = Field(pattern="^[a-f0-9]{64}$")
    confirmed: Literal[True]


class AllocationDesk(BaseModel):
    term: int
    expires: str
    sites: dict[str, str]


class AllocationShare(BaseModel):
    name: str
    costs: list[int] | None
    receipt: str
    accepted: int
    billed: int
    paid: int
    credit: int
    disputed: int
    collectible: int


class AllocationReview(BaseModel):
    shares: list[AllocationShare]
    digest: str
    version: int
    expires: str


def available(conn, a, month):
    period(month)
    portfolio.approver(conn, a)
    term = portfolio.current(conn, a)
    sites = {}
    for g in portfolio.permitted(conn, a, term):
        local = dict(a, site_id=g.id)
        close.paid(conn, local, term["version"])
        items = close.history(conn, local, month, conn.info["evidence_key"])
        s = close.latest(items, month)
        if s["phase"] == "open" and s["maker"] == close.scope(conn, local):
            sites[str(g.id)] = (local, g.name + " · " + g.centre, items)
    return term, sites


def check(conn, a, month, body, save=False):
    term, sites = available(conn, a, month)
    require(body.term == term["version"], "Review current subscription.", 403)
    drops = sorted(body.drops, key=lambda d: d.site)
    require(
        len({d.site for d in drops}) == len(drops) and all(d.site in sites for d in drops),
        "Use different authorised open sites prepared by you.",
        403,
    )
    rows, costs = portions(body.source, drops, body.costs, month)
    refs = {"allocation/" + body.reference}
    shares = []
    seals = []
    changes = []
    for drop, row, cost in zip(drops, rows, costs, strict=True):
        local, name, items = sites[drop.site]
        seals.append(items[-1]["seal"])
        state = close.latest(items, month)
        if row:
            refs.update(identities(row))
            state["rows"].append(row)
        if cost is not None:
            require("shared" not in state, "A shared cost schedule already exists at this site.")
            state["shared"] = dict(reference=body.reference, costs=cost, weight=drop.weight)
            state["costs"] = cost
        totals = summary(state)
        require(totals.reserved <= state["budget"], "Review the approved site budgets.")
        m = totals.matches[-1] if row else None
        shares.append(
            AllocationShare(
                name=name,
                costs=cost,
                receipt=drop.receipt,
                accepted=drop.accepted,
                billed=m.billed if m else 0,
                paid=row["paid_kobo"] if row else 0,
                credit=row["credit_kobo"] if row else 0,
                disputed=m.disputed if m else 0,
                collectible=m.collectible if m else 0,
            )
        )
        changes.append((local, items, state))
    require(
        not run(
            conn,
            "SELECT 1 FROM enterprise_sources WHERE organisation=:org AND source=ANY(:keys) LIMIT 1",
            org=a["org"],
            keys=sorted(refs),
        ).first(),
        "Duplicate allocation or source document.",
    )
    digest = fingerprint(
        [
            month,
            body.model_dump(exclude={"confirmed", "digest"}),
            seals,
            [x.model_dump() for x in shares],
        ]
    )
    if save:
        require(body.digest == digest, "Allocation changed. Preview the current version.")
        for i, (local, items, state) in enumerate(changes):
            close.append_revision(
                conn,
                local,
                items,
                month,
                state,
                "allocate",
                body.reference,
                sorted(refs) if i == 0 else [],
                conn.info["evidence_key"],
            )
    return AllocationReview(
        shares=shares,
        version=sum(len(items) for _, items, _ in changes),
        digest=digest,
        expires=term["expires"].isoformat(),
    )


def install(api, engine):
    @api.get("/allocations/{month}")
    def allocation_sites(month: str, request: Request) -> AllocationDesk:
        with engine.begin() as conn:
            a = actor(conn, request)
            term, sites = available(conn, a, month)
            audit(conn, a["member"], "allocation.sites", a["site_id"])
            close.paid(conn, a, term["version"])
            return AllocationDesk(
                term=term["version"],
                expires=term["expires"].isoformat(),
                sites={k: v[1] for k, v in sites.items()},
            )

    @api.post("/allocations/{month}/preview")
    def preview_allocation(month: str, request: Request, body: AllocationBatch) -> AllocationReview:
        with engine.begin() as conn:
            a = actor(conn, request)
            result = check(conn, a, month, body)
            audit(conn, a["member"], "allocation.preview", a["site_id"])
            close.paid(conn, a, body.term)
            return result

    @api.post("/allocations/{month}")
    def record_allocation(month: str, request: Request, body: ConfirmAllocation) -> Receipt:
        with engine.begin() as conn:
            a = actor(conn, request)
            portfolio.approver(conn, a)
            close.paid(conn, a, body.term)
            # Replay is checked before revalidating an already consumed source.
            period(month)
            version = sum(
                len(close.history(conn, dict(a, site_id=g.id), month, conn.info["evidence_key"]))
                for g in portfolio.permitted(conn, a, portfolio.current(conn, a))
                if str(g.id) in {d.site for d in body.drops}
            )
            result = command(
                conn,
                request,
                a,
                "allocate." + month,
                a["site_id"],
                version,
                body,
                lambda: check(conn, a, month, body, True),
            )
            close.paid(conn, a, body.term)
            return result
