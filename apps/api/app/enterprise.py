"""Buyer-owned AGO history. No supplier account, order, payment or live approval."""

import json
import re
from datetime import date, timezone
from typing import Literal

from fastapi import Request
from pydantic import BaseModel, Field

from app import bookings, journal, procurement, subscriptions
from app import commercial as plans
from app.domain.close import (
    REF,
    CloseSummary,
    fingerprint,
    identities,
    parse,
    period,
    require,
    summary,
)
from app.domain.procurement import WAT
from app.identity import Input, Receipt, actor, audit, command
from app.relationships import run


class SourceFile(Input):
    data: str = Field(min_length=1, max_length=1350)
    term: int = Field(gt=0)


class CloseDecision(Input):
    action: Literal[
        "prepare", "approve", "import", "submit", "sign", "return", "reverse", "reopen", "authorise"
    ]
    term: int = Field(gt=0)
    confirmed: Literal[True]
    reference: str = Field(pattern="^" + REF + "$")
    budget: int = Field(default=0, ge=0, le=10**14)
    baseline: int = Field(default=0, ge=0, le=10000000)
    terms: str = Field("", max_length=30)
    frozen: str = Field("", max_length=10)
    data: str = Field("", max_length=1350)
    digest: str = Field("", max_length=64)
    costs: list[int] | None = Field(None, min_length=3, max_length=3)
    owner: str = Field("", max_length=30)
    due: str = Field("", max_length=10)
    source: str = Field("", max_length=60)
    amount: int = Field(0, ge=0, le=10**13)


class ClosePreview(BaseModel):
    digest: str
    totals: CloseSummary


class PeriodView(BaseModel):
    phase: str
    revision: int
    term: int
    expires: str
    budget: int
    details: str
    digest: str
    maker: bool
    totals: CloseSummary
    costs: list[int] | None
    activity: list[str]
    offsets: list[str]
    retained: bool


def scope(conn, a):
    grant = subscriptions.buyer(conn, a)
    require(
        bookings.authorised(conn, a, a["site_id"]),
        "Finance access is required at the selected site.",
        403,
    )
    return str(grant.user_id)


def paid(conn, a, version):
    row = plans.authorise(conn, a, "invoice_match", procurement.clock(), version)
    require(
        "internal_audit" in plans.rights(row, procurement.clock()),
        "Enterprise finance access is required.",
        403,
    )
    return row


def stamp(secret, a, item):
    return journal.stamp(
        secret,
        dict(
            purpose="buyer-close/v1",
            org=str(a["org"]),
            site=str(a["site_id"]),
            revision=item["revision"],
            event=item["event"],
            member=str(item["member"]),
            time=item["recorded"].astimezone(timezone.utc).isoformat(),
            snapshot=item["snapshot"],
        ),
    )


def history(conn, a, month, secret):
    items = (
        run(
            conn,
            """SELECT * FROM enterprise_closes WHERE organisation=:org AND site=:site
        AND period=:month ORDER BY revision""",
            org=a["org"],
            site=a["site_id"],
            month=period(month),
        )
        .mappings()
        .all()
    )
    previous = ""
    for index, item in enumerate(items, 1):
        s = item["snapshot"]
        require(
            item["revision"] == index
            and s["previous"] == previous
            and s["month"] == month
            and stamp(secret, a, item) == item["seal"],
            "Review period evidence integrity.",
        )
        previous = item["seal"]
    return items


def empty(month):
    return dict(phase="new", month=month, budget=0, rows=[], offsets=[], maker="", costs=None)


def latest(items, month):
    return items[-1]["snapshot"] if items else empty(month)


def saved(items):
    return [i for i in items if i["event"] == "sign"]


def read(conn, a, month, secret):
    user = scope(conn, a)
    items = history(conn, a, month, secret)
    state = latest(items, month)
    term = plans.current(conn, a)
    enabled = subscriptions.eligible(
        a, term, plans.scoped(conn, a, a["member"], a["site_id"])
    ) and "internal_audit" in plans.rights(term, procurement.clock())
    if not enabled:
        require(
            saved(items),
            "Open Plans & billing. This review needs an Enterprise plan and enabled seat.",
            403,
        )
        items = [saved(items)[-1]]
        state = items[-1]["snapshot"]
    info = state.get("baseline")
    detail = (
        f"Frozen on {info['date']} · {info['terms']} · {info['rate']} kobo/L"
        if info
        else "No rate comparator"
    )
    if state.get("shared"):
        detail += " · Shared costs locked · " + state["shared"]["reference"]
    if state.get("carry"):
        detail += " · Carry to " + state["carry"]
    result = PeriodView(
        phase=state["phase"] if enabled else "archive",
        revision=items[-1]["revision"] if items else 0,
        term=term["version"] if enabled else 0,
        expires=term["expires"].isoformat() if enabled else "",
        budget=state["budget"],
        details=detail,
        digest=fingerprint(state),
        maker=user == state["maker"],
        totals=(
            CloseSummary.model_validate(state["recognition"])
            if state["phase"] in ("closed", "reopening")
            else summary(state)
        ),
        costs=state["costs"],
        retained=bool(saved(items)),
        activity=[
            f"v{i['revision']} · {i['event']} · {i['snapshot']['reference']} · {subscriptions.stamp(i['recorded'])}"
            for i in items
        ],
        offsets=[f"{o['source']} · {o['amount']} kobo" for o in state["offsets"]],
    )
    audit(conn, a["member"], "close.read", a["site_id"])
    if enabled:
        paid(conn, a, result.term)
    return result


def check_file(conn, a, state, raw):
    require(state["phase"] == "open", "Approve the site budget first.")
    rows = parse(raw, state["month"])
    keys = [k for r in rows for k in identities(r)]
    require(
        len(set(keys)) == len(keys)
        and not run(
            conn,
            "SELECT 1 FROM enterprise_sources WHERE organisation=:org AND source=ANY(:keys) LIMIT 1",
            org=a["org"],
            keys=keys,
        ).first(),
        "Duplicate source. Review invoice, PO, receipt, credit and settlement references.",
    )
    combined = state["rows"] + rows
    totals = summary(dict(state, rows=combined))
    require(
        totals.reserved <= state["budget"],
        "Cumulative approved order value exceeds this site budget.",
    )
    return ClosePreview(digest=fingerprint([state, rows]), totals=totals), rows, keys


def checked_date(value):
    try:
        return date.fromisoformat(value)
    except ValueError:
        require(False, "Use an ISO date.", 422)


def reverse(conn, a, s, b, secret):
    original, _, key = b.source.partition("/")
    require(not any(o["reference"] == b.reference for o in s["offsets"]), "Duplicate offset.")
    require(
        period(original) < period(s["month"]) and b.amount > 0,
        "Use a later period and positive offset.",
    )
    old = latest(history(conn, a, original, secret), original)
    require(old["phase"] == "closed", "Only a signed period can be offset.")
    original_result = CloseSummary.model_validate(old["recognition"])
    benefit = next((m.benefit for m in original_result.matches if m.source == key), 0)
    prior = run(
        conn,
        """SELECT DISTINCT ON (period) snapshot FROM enterprise_closes
        WHERE organisation=:org AND site=:site ORDER BY period,revision DESC""",
        org=a["org"],
        site=a["site_id"],
    ).scalars()
    used = sum(o["amount"] for doc in prior for o in doc["offsets"] if o["source"] == b.source)
    require(used + b.amount <= benefit, "Offset exceeds the unadjusted realised amount.")
    s["offsets"].append(dict(source=b.source, amount=b.amount, reference=b.reference))


def transition(conn, a, user, items, month, b, secret):
    s = latest(items, month)
    phase = s["phase"]
    maker = user == s["maker"]
    action = b.action
    keys = []
    if action == "prepare" and phase == "new":
        require(b.budget > 0, "Enter the approved budget in kobo.")
        if b.baseline:
            require(
                re.fullmatch(REF, b.terms) and checked_date(b.frozen) < period(month),
                "Supply the comparable terms and a pre-period approval date.",
            )
            s["baseline"] = dict(terms=b.terms, rate=b.baseline, date=b.frozen)
        s.update(budget=b.budget, maker=user, phase="budget")
    elif action in ("approve", "sign", "authorise", "return"):
        require(not maker, "A different finance reviewer is required.", 403)
        require(b.digest == fingerprint(s), "Statement changed. Review the new version.")
        if action == "approve" and phase == "budget":
            s["phase"] = "open"
        elif action == "sign" and phase == "review":
            require(
                month < procurement.clock().astimezone(WAT).strftime("%Y-%m"),
                "Sign after the month ends in Lagos.",
            )
            s["phase"] = "closed"
            s["recognition"] = summary(s).model_dump()
        elif action == "return" and phase in ("review", "reopening"):
            s["phase"] = "open" if phase == "review" else "closed"
            if phase == "review" and "shared" not in s:
                # Manual costs must be re-entered on the replacement proposal.
                # The previous reviewed values are retained in its sealed revision.
                s["costs"] = None
        elif action == "authorise" and phase == "reopening":
            s.update(phase="open", costs=s.get("shared", {}).get("costs"), carry="")
            s.pop("recognition", None)
        else:
            require(False, "Decision unavailable for this version.")
    elif action == "reopen" and phase == "closed":
        require(maker, "Only the preparer can request a successor.", 403)
        require(
            not run(
                conn,
                """SELECT 1 FROM enterprise_closes WHERE organisation=:org
            AND site=:site AND period>:period LIMIT 1""",
                org=a["org"],
                site=a["site_id"],
                period=period(month),
            ).first(),
            "Use an offset in the latest open period instead.",
        )
        s["phase"] = "reopening"
    elif phase == "open":
        require(maker, "Only the preparer can change this statement.", 403)
        if action == "import":
            preview, rows, keys = check_file(conn, a, s, b.data)
            require(b.digest == preview.digest, "Preview the current rows before importing.")
            s["rows"].extend(rows)
        elif action == "reverse":
            reverse(conn, a, s, b, secret)
            keys = ["reversal/" + b.reference]
        elif action == "submit":
            require(s["rows"] or s["offsets"], "Add records first.")
            require(not b.costs or all(0 <= v <= 10**13 for v in b.costs), "Review cost amounts.")
            if summary(s).outstanding:
                require(
                    re.fullmatch(REF, b.owner)
                    and checked_date(b.due) > period(month)
                    and b.due[:7] > month,
                    "Assign an owner and a follow-up date after period end.",
                )
                s["carry"] = b.owner + " by " + b.due
            if "shared" in s:
                require(b.costs is None, "Shared costs have already been allocated.")
            s.update(costs=s.get("shared", {}).get("costs", b.costs), phase="review")
        else:
            require(False, "Choose a valid finance action.")
    else:
        require(False, "Refresh the month and check the current phase.")
    append_revision(conn, a, items, month, s, action, b.reference, keys, secret)


def append_revision(conn, a, items, month, s, action, reference, keys, secret):
    s.update(reference=reference, previous=items[-1]["seal"] if items else "")
    item = dict(
        revision=len(items) + 1,
        event=action,
        member=a["member"],
        recorded=procurement.clock(),
        snapshot=s,
    )
    seal = stamp(secret, a, item)
    params = dict(org=a["org"], site=a["site_id"], period=period(month), revision=len(items) + 1)
    run(
        conn,
        """INSERT INTO enterprise_closes
        VALUES(:org,:site,:period,:revision,:member,:event,:recorded,CAST(:doc AS jsonb),:seal)""",
        **params,
        member=a["member"],
        event=action,
        recorded=item["recorded"],
        doc=json.dumps(s),
        seal=seal,
    )
    for k in keys:
        require(
            run(
                conn,
                """INSERT INTO enterprise_sources VALUES(:org,:site,:period,:revision,:key)
         ON CONFLICT DO NOTHING RETURNING source""",
                **params,
                key=k,
            ).first(),
            "Duplicate source.",
        )


def install(api, engine):
    from app import allocations, performance, portfolio, usage

    usage.install(api, engine)

    allocations.install(api, engine)
    performance.install(api, engine)

    portfolio.install(api, engine)

    @api.get("/enterprise/{month}")
    def period_view(month: str, request: Request) -> PeriodView:
        with engine.begin() as conn:
            return read(conn, actor(conn, request), month, conn.info["evidence_key"])

    @api.post("/enterprise/{month}/preview")
    def preview_month(month: str, body: SourceFile, request: Request) -> ClosePreview:
        with engine.begin() as conn:
            a = actor(conn, request)
            scope(conn, a)
            paid(conn, a, body.term)
            state = latest(history(conn, a, month, conn.info["evidence_key"]), month)
            result, _, _ = check_file(conn, a, state, body.data)
            audit(conn, a["member"], "close.preview", a["site_id"])
            paid(conn, a, body.term)
            return result

    @api.post("/enterprise/{month}")
    def decide_month(month: str, body: CloseDecision, request: Request) -> Receipt:
        with engine.begin() as conn:
            a = actor(conn, request)
            user = scope(conn, a)
            paid(conn, a, body.term)
            secret = conn.info["evidence_key"]
            items = history(conn, a, month, secret)
            result = command(
                conn,
                request,
                a,
                "close." + body.action + "." + month,
                a["site_id"],
                len(items),
                body,
                lambda: transition(conn, a, user, items, month, body, secret),
            )
            paid(conn, a, body.term)
            return result

    @api.get("/enterprise/{month}/evidence")
    def retained_month(month: str, request: Request) -> list[dict]:
        with engine.begin() as conn:
            a = actor(conn, request)
            scope(conn, a)
            items = history(conn, a, month, conn.info["evidence_key"])
            require(saved(items), "No retained close for this period.", 404)
            audit(conn, a["member"], "close.export", a["site_id"])
            return [
                dict(
                    period=month,
                    site=str(a["site_id"]),
                    revision=i["revision"],
                    approved_by=str(i["member"]),
                    budget=i["snapshot"]["budget"],
                    baseline=i["snapshot"].get("baseline"),
                    prepared_digest=fingerprint(items[i["revision"] - 2]["snapshot"]),
                    confirmed=subscriptions.stamp(i["recorded"]),
                    seal=i["seal"],
                    totals=i["snapshot"]["recognition"],
                    records=i["snapshot"]["rows"],
                    offsets=i["snapshot"]["offsets"],
                    costs=i["snapshot"]["costs"],
                    carry=i["snapshot"].get("carry"),
                    shared=i["snapshot"].get("shared"),
                    reference=i["snapshot"]["reference"],
                )
                for i in saved(items)
            ]
