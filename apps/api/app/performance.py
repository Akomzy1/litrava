"""Aggregate simulation activity for the full MFA operations reviewer."""

from datetime import timedelta

from fastapi import Request
from pydantic import BaseModel, Field

from app import commercial, procurement, subscriptions
from app.domain.close import require
from app.identity import Input, actor, audit
from app.relationships import run


class RateScenario(Input):
    business: int = Field(0, ge=0, le=10**12)
    enterprise: int = Field(0, ge=0, le=10**12)
    enterprise_plus: int = Field(0, ge=0, le=10**12)


class PlanPerformance(BaseModel):
    name: str
    active: int = 0
    trials: int = 0
    pending: int = 0
    cancelling: int = 0
    expiring: int = 0
    ended: int = 0
    renewed: int = 0
    churned: int = 0
    scenario: int = 0


class CommercialReport(BaseModel):
    as_of: str
    plans: list[PlanPerformance]
    scenario: int
    booked_mrr: int
    churn_percent: float | None


def performance(rows, now, rates):
    # Cohort = paid terms ending in the rolling 90 days. A scheduled successor
    # only prevents lapse if independently confirmed by the exact boundary.
    plans = {k: PlanPerformance(name=commercial.LABELS[k]) for k in rates}
    paid = [
        r
        for r in rows
        if r["plan"] in plans
        and r["status"] == "paid"
        and r["confirmed_at"]
        and commercial.rights(r, max(r["confirmed_at"], r["started"]))
    ]
    starts = {
        (r["organisation"], r["started"])
        for r in paid
        if r["confirmed_at"] <= min(r["started"], now)
    }
    for r in rows:
        if r["plan"] not in plans:
            continue
        p = plans[r["plan"]]
        if r["status"] == "pending" and r["expires"] > now:
            p.pending += 1
        if r["status"] in ("trial", "pilot") and commercial.rights(r, now):
            p.trials += 1
    for r in paid:
        p = plans[r["plan"]]
        end = r["expires"]
        renewed = (r["organisation"], end) in starts
        if commercial.rights(r, now):
            p.active += 1
            p.scenario += rates[r["plan"]]
            p.cancelling += int(r["cancellation"])
            p.expiring += int(end <= now + timedelta(days=30) and not renewed)
        if now - timedelta(days=90) < end <= now:
            p.ended += 1
            p.renewed += int(renewed)
            p.churned += int(not renewed)
    amount = sum(p.scenario for p in plans.values())
    require(amount <= 2**53 - 1, "Use smaller scenario rates.")
    count = sum(p.ended for p in plans.values())
    lost = sum(p.churned for p in plans.values())
    return CommercialReport(
        as_of=subscriptions.stamp(now),
        plans=list(plans.values()),
        scenario=amount,
        booked_mrr=0,
        churn_percent=round(lost * 100 / count, 2) if count else None,
    )


def install(api, engine):
    @api.post("/operations/commercial")
    def commercial_activity(request: Request, body: RateScenario) -> CommercialReport:
        with engine.begin() as conn:
            a = actor(conn, request)
            require(
                a["kind"] == "operations" and a["role"] == "reviewer",
                "Full operations review required.",
                403,
            )
            now = procurement.clock()
            rows = (
                run(
                    conn,
                    """SELECT * FROM software_terms WHERE expires>:cutoff AND channel<>'legacy'""",
                    cutoff=now - timedelta(days=90),
                )
                .mappings()
                .all()
            )
            audit(conn, a["member"], "software.performance")
            return performance(rows, now, body.model_dump())
