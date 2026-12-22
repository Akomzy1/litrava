"""Local buyer software only. No gateway, payment credentials or outbound messages."""

import json
from datetime import datetime, timedelta, timezone
from typing import Literal
from uuid import UUID, uuid4

from fastapi import Request
from pydantic import BaseModel, Field

from app import bookings
from app import commercial as c
from app import procurement as p
from app.domain.procurement import WAT
from app.identity import Input, Receipt, actor, audit, command
from app.relationships import fail, run


class SoftwareSimulation(Input):
    action: Literal[
        "trial",
        "pilot",
        "paid",
        "pending",
        "confirm",
        "request",
        "report",
        "schedule",
        "release",
        "cancel",
    ]
    plan: Literal["business", "enterprise", "enterprise_plus"] | None = None
    channel: Literal["invoice", "transfer", "card", "contract"] = "invoice"
    starts: str | None = Field(None, max_length=40)
    ends: str | None = Field(None, max_length=40)
    target: str | None = Field(None, max_length=36)
    confirmed: Literal[True]


class BillingEntry(BaseModel):
    id: UUID
    label: str
    start: datetime
    end: datetime
    state: str
    reference: str
    channel: str
    confirmed: datetime | None
    cancellation: bool
    document: str


class SoftwareDesk(BaseModel):
    admin: bool
    allowed: bool
    entitled: bool
    version: int
    plan_version: int
    plan: str
    state: str
    now: datetime
    end: datetime | None
    successor: str
    usage: str
    message: str
    contact: str
    history: list[BillingEntry]
    activity: list[str]
    trials: list[str]
    reports: dict[str, str]
    jobs: list[str]
    reminders: list[str]
    next_start: datetime
    trial_days: dict[str, int]


def stamp(value):
    local = value.astimezone(WAT)
    return (
        local.strftime("%A, %d %B %Y at %H:%M:%S")
        + (local.strftime(".%f").rstrip("0") if local.microsecond else "")
        + " WAT"
    )


def buyer(conn, a):
    if a["kind"] != "buyer" or a["role"] not in ("admin", "staff") or not a["site_id"]:
        c.reject()
    c.lock(conn, a)
    return c.scoped(conn, a, a["member"], a["site_id"])


def eligible(a, row, grant):
    return bool(
        row
        and a["role"] in ("admin", "staff")
        and grant.user_id in row["people"]
        and grant.location_id in row["sites"]
    )


def successor(rows, row):
    return c.resolve([r for r in rows if r["id"] != row["id"]], row["expires"])


FREE = "Your organisation is now on Free. You can still access your records, manage orders and resolve disputes. Renew to run new premium checks."
EMPLOYEE = "Your organisation is on Free. Ask your administrator about upgrading, or continue with free tools."
PENDING = "Your renewal is awaiting confirmation. Free access continues until the new term is confirmed and effective."


def notice(rows, term, days, now, opted_in=True):
    # Rendering a stale expiry event cannot change a grant.
    current = c.resolve(rows, now)
    plan = c.LABELS[term["plan"]]
    if not days:
        if now < term["expires"]:
            return ""
        if current:
            return f"Your {c.LABELS[current['plan']]} access is confirmed through {stamp(current['expires'])}. View your subscription details."
        return (
            PENDING if any(r["status"] == "pending" and r["expires"] > now for r in rows) else FREE
        )
    if (
        not opted_in
        or not current
        or current["id"] != term["id"]
        or successor(rows, term)
        or term["cancellation"]
    ):
        return ""
    due = term["expires"] - timedelta(days=days)
    if (
        days not in (7, 14)
        or due <= max(term["started"], term["confirmed_at"])
        or not due <= now < due + timedelta(days=1)
    ):
        return ""
    if term["status"] == "trial":
        return f"Your {plan} trial ends on {stamp(term['expires'])}. Review your results or choose a plan. You will not be charged automatically."
    return f"Your {plan} access ends on {stamp(term['expires'])}. Confirm your renewal before then to continue using paid tools. Your records will remain available on Free."


def entry(row):
    ref = "DEMO-" + row["id"].hex[:10].upper()
    name = c.LABELS[row["plan"]]
    document = f"Software only · Simulation · {ref}\n{name} · {row['channel']} · {row['status']}\n{stamp(row['started'])} to {stamp(row['expires'])}\n{row['site_limit']} sites / {row['seat_limit']} users"
    if row["channel"] in ("invoice", "contract", "card", "transfer"):
        document += (
            f"\nSoftware invoice SW-{ref} · PO-{ref} · agreed simulation terms · no money due."
        )
        if row["confirmed_at"] and row["channel"] in ("card", "transfer"):
            document += f"\nSimulated settlement receipt RC-{ref} · {stamp(row['confirmed_at'])}"
        else:
            document += "\nNo settlement recorded."
    return BillingEntry(
        id=row["id"],
        label=name,
        start=row["started"],
        end=row["expires"],
        state=row["status"],
        reference=ref,
        channel=row["channel"],
        confirmed=row["confirmed_at"],
        cancellation=row["cancellation"],
        document=document,
    )


def events(conn, a):
    return (
        run(
            conn,
            "SELECT * FROM software_events WHERE organisation=:org ORDER BY version DESC",
            org=a["org"],
        )
        .mappings()
        .all()
    )


def scheduled(log, a):
    finished = {e["payload"]["detail"].get("job") for e in log if e["operation"] == "release"}
    return {
        str(e["version"]): e["payload"]["detail"]
        for e in log
        if e["operation"] == "schedule"
        and e["actor"] == a["member"]
        and e["payload"]["detail"]["site"] == str(a["site_id"])
        and str(e["version"]) not in finished
    }


def overview(conn, a):
    grant = buyer(conn, a)
    admin = a["role"] == "admin"
    rows = c.history(conn, a)
    log = events(conn, a)
    financial = bookings.authorised(conn, a, a["site_id"])
    reports = {}
    if financial:
        reports = {
            str(r.id): "Site review · " + stamp(r.created)
            for r in run(
                conn,
                "SELECT id,created FROM software_reports WHERE organisation=:org AND site=:site ORDER BY created DESC",
                org=a["org"],
                site=a["site_id"],
            )
        }
    entries = [entry(r) for r in reversed(rows)] if admin else []
    activity = (
        [f"{stamp(e['recorded'])} · {e['operation']} · v{e['version']}" for e in log]
        if admin
        else []
    )
    due = (
        run(
            conn,
            """SELECT n.term,n.days FROM software_notices n JOIN software_terms t ON t.id=n.term
        WHERE t.organisation=:org ORDER BY due""",
            org=a["org"],
        ).all()
        if admin
        else []
    )
    now = p.clock()
    row = c.resolve(rows, now)
    following = successor(rows, row) if row else None
    pending = any(r["status"] == "pending" and r["expires"] > now for r in rows)
    trials = [
        k
        for k in c.TRIALS
        if not any(r["plan"] == k and r["channel"] in ("trial", "legacy") for r in rows)
    ]
    if not any(r["channel"] == "pilot" for r in rows):
        trials.append("enterprise_plus")
    if row:
        suffix = " No automatic charge." if row["status"] == "trial" else ""
        message = (
            f"Your {c.LABELS[row['plan']]} {row['status']} access ends on {stamp(row['expires'])}."
            + suffix
        )
        if any(r["expires"] == row["started"] for r in rows):
            message = f"Your {c.LABELS[row['plan']]} access is confirmed through {stamp(row['expires'])}. View your subscription details."
    else:
        message = (
            EMPLOYEE
            if not admin
            else PENDING
            if pending
            else FREE
            if rows
            else "Free buying includes invitations, quotes, orders and records."
        )
    return SoftwareDesk(
        admin=admin,
        allowed=financial,
        entitled=financial and eligible(a, row, grant),
        version=log[0]["version"] if log else 0,
        plan_version=row["version"] if row else 0,
        plan=c.LABELS[row["plan"]] if row else "Free",
        state=row["status"] if row else "free",
        now=now,
        end=row["expires"] if row else None,
        message=message,
        successor=(
            "Confirmed · " + c.LABELS[following["plan"]] + " through " + stamp(following["expires"])
            if following
            else "Pending confirmation"
            if pending
            else "Ends as scheduled"
            if row and row["cancellation"]
            else "No automatic renewal"
        ),
        usage=(
            f"{len(row['sites'])}/{row['site_limit']} sites · {len(row['people'])}/{row['seat_limit']} buyer users"
            if row and admin
            else ""
        ),
        contact="Buyer administrator · local inbox" if admin else "Your buyer administrator",
        history=entries,
        activity=activity,
        trials=trials if admin and not row and not pending else [],
        reports=reports,
        jobs=list(scheduled(log, a)) if row and financial and eligible(a, row, grant) else [],
        reminders=[
            msg
            for key, days in due
            if days and row and key == row["id"] and (msg := notice(rows, row, days, now))
        ],
        next_start=row["expires"] if row else now.replace(microsecond=0),
        trial_days=c.TRIALS,
    )


def value_summary(corrections):
    # Only independently accepted and closed notes can contribute. A flag has no value.
    credits = {}
    reversed_notes = set()
    for event in corrections:
        if event.get("reversal"):
            reversed_notes.add(event["reversal"])
        if event.get("approved") and event.get("credit_note") and event.get("kobo", 0) > 0:
            credits.setdefault(event["credit_note"], event["kobo"])
    return sum(v for k, v in credits.items() if k not in reversed_notes)


def build_report(conn, a, term):
    from app import finance

    current = p.clock()
    items = finance.statement(
        conn, a, "buyer", current.astimezone(WAT).strftime("%Y-%m"), False
    ).items
    corrections = run(
        conn,
        """SELECT e.payload FROM finance_events e JOIN bills b ON b.id=e.bill
        WHERE b.buyer=:org AND b.site=:site AND b.verified AND e.action='close'
        AND e.recorded>=:start AND e.recorded<:end""",
        org=a["org"],
        site=a["site_id"],
        start=max(term["started"], term["confirmed_at"]),
        end=min(current, term["expires"]),
    ).scalars()
    return dict(
        invoices=len(items),
        unresolved_kobo=sum(i.balance.disputed for i in items),
        realised_kobo=value_summary(dict(x, approved=True) for x in corrections),
        opportunities="No verified estimate",
        costs="No attributable cost record",
        basis="Site records to date. Realised credit requires a closed, mutually approved note during this term. No net savings assumed.",
    )


def save_report(conn, a, version, job=None):
    if not bookings.authorised(conn, a, a["site_id"]):
        c.reject()
    row = c.authorise(conn, a, "invoice_match", p.clock(), version)
    result = build_report(conn, a, row)
    key = uuid4()
    c.authorise(conn, a, "invoice_match", p.clock(), version)
    run(
        conn,
        """INSERT INTO software_reports VALUES(:id,:org,:site,:actor,:term,:at,CAST(:result AS jsonb))""",
        id=key,
        org=a["org"],
        site=a["site_id"],
        actor=a["member"],
        term=row["id"],
        at=p.clock(),
        result=json.dumps(result),
    )
    c.record(conn, a, "release" if job else "report", row["id"], dict(report=str(key), job=job))
    c.authorise(conn, a, "invoice_match", p.clock(), version)


def instant(value):
    try:
        t = datetime.fromisoformat(value)
        if t.tzinfo:
            return t.astimezone(timezone.utc)
    except (TypeError, ValueError, OverflowError):
        pass
    c.reject("Choose an exact date and time with time zone.", 422)


def simulate(conn, a, body):
    action = body.action
    if action == "request":
        if a["role"] != "staff":
            c.reject()
        c.record(conn, a, "upgrade requested")
        return
    if action in ("report", "schedule", "release"):
        if not bookings.authorised(conn, a, a["site_id"]):
            c.reject()
        if action == "release":
            job = scheduled(events(conn, a), a).get(body.target)
            if not job:
                c.reject()
            version = job["version"]
        else:
            if not body.target or not body.target.isdecimal() or len(body.target) > 9:
                c.reject()
            version = int(body.target)
        row = c.authorise(conn, a, "invoice_match", p.clock(), version)
        if action == "schedule":
            c.record(conn, a, action, row["id"], dict(site=str(a["site_id"]), version=version))
        else:
            save_report(conn, a, version, body.target if action == "release" else None)
        return version
    if a["role"] != "admin":
        c.reject()
    now = p.clock()
    rows = c.history(conn, a)
    active = c.resolve(rows, now)
    if action == "confirm":
        row = next(
            (r for r in rows if str(r["id"]) == body.target and r["status"] == "pending"), None
        )
        if not row or row["expires"] <= now:
            c.reject("Review this organisation’s pending software invoice.", 409)
        confirmed = (
            run(
                conn,
                """UPDATE software_terms SET confirmed_at=:now,status='paid',version=:v
            WHERE organisation=:org AND id=:id AND confirmed_at IS NULL RETURNING *""",
                now=now,
                v=c.revision(conn, a) + 1,
                org=a["org"],
                id=row["id"],
            )
            .mappings()
            .one()
        )
        c.record(conn, a, "confirmed", row["id"])
        c.schedule(conn, confirmed, now)
        return
    if action == "cancel":
        if not active or active["cancellation"]:
            c.reject()
        c.change(conn, a, None, now)
        return
    plan = body.plan
    if not plan:
        c.reject()
    start = instant(body.starts)
    if active:
        if start != active["expires"] or action in ("trial", "pilot"):
            c.reject("Review the next term.", 409)
    elif not now - timedelta(minutes=10) <= start <= now:
        c.reject("Refresh the proposed start time.", 409)
    contract = None
    if plan == "enterprise_plus":
        contract = dict(org=a["org"], reference="DEMO-PLUS", sites=25, users=80)
    if action == "trial":
        c.start(conn, a, plan, start)
    elif action == "pilot":
        end = instant(body.ends)
        if end > start + timedelta(days=365):
            c.reject("Review the pilot dates.", 422)
        c.issue(conn, a, plan, "pilot", start, end, "pilot", contract)
    else:
        if body.channel == "transfer" and action != "pending":
            c.reject("Transfer evidence requires independent confirmation.", 409)
        c.issue(conn, a, plan, action, start, start + timedelta(days=30), body.channel, contract)


def install(api, engine):
    @api.get("/subscriptions")
    def subscription_desk(request: Request) -> SoftwareDesk:
        with engine.begin() as conn:
            return overview(conn, actor(conn, request))

    @api.post("/subscriptions/simulate")
    def simulate_event(request: Request, body: SoftwareSimulation) -> Receipt:
        with engine.begin() as conn:
            a = actor(conn, request)
            buyer(conn, a)
            protected = []

            def apply():
                protected.append(simulate(conn, a, body))

            receipt = command(
                conn,
                request,
                a,
                "software." + body.action,
                a["org"],
                c.revision(conn, a),
                body,
                apply,
            )
            if body.action in ("report", "schedule", "release"):
                if not protected:
                    saved = run(
                        conn,
                        "SELECT payload FROM software_events WHERE organisation=:org AND version=:v",
                        org=a["org"],
                        v=receipt.version,
                    ).scalar_one()
                    protected.append(saved["term"]["version"])
                c.authorise(conn, a, "invoice_match", p.clock(), protected[0])
            return receipt

    @api.get("/subscriptions/reports/{identifier}")
    def retained(identifier: UUID, request: Request) -> dict:
        with engine.begin() as conn:
            a = actor(conn, request)
            buyer(conn, a)
            if not bookings.authorised(conn, a, a["site_id"]):
                c.reject()
            report = run(
                conn,
                "SELECT result FROM software_reports WHERE id=:id AND organisation=:org AND site=:site",
                id=identifier,
                org=a["org"],
                site=a["site_id"],
            ).scalar()
            if not report:
                fail()
            audit(conn, a["member"], "software.history", identifier)
            return report
