"""Authorised buyer reporting, invitation staging and limited evidence review."""

import json
import re
from datetime import timedelta
from typing import Literal
from uuid import UUID, uuid4

from fastapi import Request
from pydantic import BaseModel, Field

from app import bookings, commercial, procurement, subscriptions
from app import enterprise as close
from app.config import ROOT
from app.domain.close import fingerprint, period, require
from app.domain.workbook import convert
from app.identity import Input, Receipt, actor, audit, command
from app.relationships import authority, run

RULES = json.loads((ROOT / "fixtures/enterprise_directory.json").read_text())


class ExcelFile(Input):
    month: str
    term: int = Field(gt=0)
    content: str = Field(max_length=174764)


class ExcelReview(BaseModel):
    data: str
    preview: close.ClosePreview


class SiteResult(BaseModel):
    name: str
    centre: str
    phase: str
    revision: int
    amount: dict[str, int | None]


class Rollup(BaseModel):
    month: str
    term: int
    expires: str
    sites: list[SiteResult]
    totals: dict[str, int | None]
    complete: bool


def current(conn, a):
    close.scope(conn, a)
    term = commercial.current(conn, a)
    require(term, "An active Enterprise plan and enabled site are required.", 403)
    return close.paid(conn, a, term["version"])


def approver(conn, a):
    require(
        a["kind"] == "buyer" and a["role"] == "admin" and authority(conn, a),
        "A buyer representative must review this action.",
        403,
    )
    close.scope(conn, a)


def permitted(conn, a, plan):
    for g in run(
        conn,
        """SELECT DISTINCT s.id,s.name,g.centre FROM permitted_grants g
        JOIN sites s ON s.id=g.site_id AND s.organisation_id=g.organisation_id
        WHERE g.organisation_id=:org AND g.member_id=:member AND g.location_id=ANY(:enabled)
        ORDER BY s.name,s.id""",
        org=a["org"],
        member=a["member"],
        enabled=plan["sites"],
    ):
        local = dict(a, site_id=g.id)
        if not bookings.authorised(conn, local, g.id):
            continue
        yield g


def rollup(conn, a, month):
    period(month)
    plan = current(conn, a)
    result = []
    for g in permitted(conn, a, plan):
        local = dict(a, site_id=g.id)
        close.paid(conn, local, plan["version"])
        items = close.history(conn, local, month, conn.info["evidence_key"])
        s = close.latest(items, month)
        amount = {}
        if s["phase"] == "closed":
            t = s["recognition"]
            amount = {
                key: t[key]
                for key in (
                    "billed",
                    "paid",
                    "credited",
                    "outstanding",
                    "disputed",
                    "collectible",
                    "overdue",
                    "recognised",
                    "net",
                )
            }
            amount["costs"] = sum(s["costs"]) if s["costs"] is not None else None
        result.append(
            SiteResult(
                name=g.name, centre=g.centre, phase=s["phase"], revision=len(items), amount=amount
            )
        )
    amounts = [r.amount for r in result if r.amount]
    totals = {}
    if amounts:
        for key in amounts[0]:
            values = [row[key] for row in amounts]
            totals[key] = sum(values) if None not in values else None
        # Never present an incomplete set of sites as a complete net result.
        if len(amounts) != len(result):
            totals["net"] = None
    require(
        all(v is None or abs(v) <= 2**53 - 1 for v in totals.values()),
        "Consolidated totals exceed safe display limits. Review individual sites.",
    )
    audit(conn, a["member"], "portfolio.read", a["site_id"])
    close.paid(conn, a, plan["version"])
    return Rollup(
        month=month,
        term=plan["version"],
        expires=plan["expires"].isoformat(),
        sites=result,
        totals=totals,
        complete=bool(amounts) and len(amounts) == len(result),
    )


class InviteList(Input):
    contacts: list[str] = Field(min_length=1, max_length=200)
    term: int = Field(gt=0)


class InviteConfirmation(InviteList):
    selected: list[int] = Field(min_length=1, max_length=200)
    digest: str = Field(pattern=r"^[0-9a-f]{64}$")
    confirmed: Literal[True]


class InviteCandidate(BaseModel):
    number: int
    contact: str
    outcome: str


class Screening(BaseModel):
    rows: list[InviteCandidate]
    digest: str


class BatchDesk(BaseModel):
    term: int
    version: int
    example: list[str]
    message: str
    expires: str
    outcomes: list[InviteCandidate]
    latest: str


MESSAGE = "Invitation to review a private diesel trading relationship in LitravaEnergies. No obligation or automatic sharing. Local simulation only."


def example():
    codes = [f"DEMO-{i:04d}" for i in range(1, 181)]
    return codes + codes[:8] + ["INVALID"] * 5 + RULES["suppressed"] + RULES["connected"]


def batch_history(conn, a):
    return run(
        conn,
        """SELECT created,outcomes FROM private_invite_batches
        WHERE organisation=:org AND site=:site ORDER BY created DESC,id DESC""",
        org=a["org"],
        site=a["site_id"],
    ).all()


def screen(conn, a, body):
    prior = {
        row.contact: row.site
        for row in run(
            conn,
            """SELECT m.contact,b.site FROM private_invite_messages m
               JOIN private_invite_batches b ON b.id=m.batch WHERE m.organisation=:org""",
            org=a["org"],
        )
    }
    seen = set()
    rows = []
    for number, raw in enumerate(body.contacts, 1):
        code = raw.strip().upper()
        if not re.fullmatch("DEMO-[0-9]{4}", code) or code == "DEMO-0000":
            code = ""
            reason = "Invalid"
        elif code in seen:
            reason = "Duplicate"
        elif code in RULES["suppressed"]:
            reason = "Suppressed"
        elif code in RULES["connected"]:
            reason = "Connected"
        elif code in prior:
            reason = "Already invited" if str(prior[code]) == str(a["site_id"]) else "Unavailable"
        else:
            reason = "Eligible"
        seen.add(code)
        rows.append(InviteCandidate(number=number, contact=code, outcome=reason))
    return Screening(
        rows=rows,
        digest=fingerprint(
            [str(a["org"]), str(a["site_id"]), body.term, [r.model_dump() for r in rows], MESSAGE]
        ),
    )


def issue(conn, a, body):
    review = screen(conn, a, body)
    require(body.digest == review.digest, "Supplier list changed. Preview again.")
    chosen = set(body.selected)
    require(
        len(chosen) == len(body.selected)
        and chosen <= {r.number for r in review.rows if r.outcome == "Eligible"},
        "Only eligible rows can be invited.",
    )
    batch = uuid4()
    now = procurement.clock()
    for r in review.rows:
        if r.outcome == "Eligible":
            r.outcome = "Queued locally" if r.number in chosen else "Skipped"
    run(
        conn,
        """INSERT INTO private_invite_batches VALUES(:id,:org,:site,:member,:now,:digest,CAST(:rows AS jsonb))""",
        id=batch,
        org=a["org"],
        site=a["site_id"],
        member=a["member"],
        now=now,
        digest=review.digest,
        rows=json.dumps([r.model_dump() for r in review.rows]),
    )
    from sqlalchemy import text

    conn.execute(
        text("INSERT INTO private_invite_messages VALUES(:org,:contact,:batch,:expires,:message)"),
        [
            dict(
                org=a["org"],
                contact=r.contact,
                batch=batch,
                expires=now + timedelta(days=7),
                message=MESSAGE,
            )
            for r in review.rows
            if r.number in chosen
        ],
    )


class AccessRequest(Input):
    member: str = Field(max_length=36)
    document: str = Field(max_length=61)
    revision: int = Field(gt=0)
    hours: int = Field(ge=1, le=168)
    term: int = Field(gt=0)
    confirmed: Literal[True]


class Withdraw(Input):
    confirmed: Literal[True]


class AuditPass(BaseModel):
    identifier: str
    month: str
    document: str
    revision: int
    expires: str
    state: str
    label: str


class GrantDesk(BaseModel):
    version: int
    term: int
    revision: int
    viewers: dict[str, str]
    documents: list[str]
    grants: list[AuditPass]


class AuditEvidence(BaseModel):
    document: str
    month: str
    revision: int
    expires: str
    figures: dict[str, int]
    evidence: str


def grants(conn, a, month=None):
    where = " AND g.period=:period" if month else " AND g.viewer=:viewer"
    return run(
        conn,
        """SELECT g.*,r.revoked,u.display_name AS label,m.version AS current_viewer,
      i.version AS current_issuer FROM close_audit_grants g
      LEFT JOIN close_audit_revocations r ON g.id=r.grant_id
      JOIN memberships m ON g.viewer=m.id JOIN users u ON m.user_id=u.id
      JOIN memberships i ON g.issuer=i.id WHERE g.organisation=:org AND g.site=:site"""
        + where
        + " ORDER BY g.issued DESC,g.id DESC",
        org=a["org"],
        site=a["site_id"],
        viewer=a["member"],
        period=period(month) if month else None,
    ).all()


def eligible_viewers(conn, a, term):
    # Restricted reviewers must be named site members with an enabled seat.
    return {
        str(m.id): m
        for m in run(
            conn,
            """SELECT m.id,m.version,u.display_name AS name
        FROM memberships m JOIN users u ON u.id=m.user_id
        JOIN permitted_grants g ON m.id=g.member_id AND g.organisation_id=m.organisation_id
        WHERE m.organisation_id=:org AND g.site_id=:site AND m.role='staff'
        AND NOT m.invited AND m.revoked_at IS NULL AND m.user_id=ANY(:seats)
        AND g.location_id=ANY(:sites) AND g.role='recipient'""",
            org=a["org"],
            site=a["site_id"],
            seats=term["people"],
            sites=term["sites"],
        )
    }


def state(row, now):
    if (
        row.revoked
        or row.current_viewer != row.viewer_version
        or row.current_issuer != row.issuer_version
    ):
        return "Revoked"
    if not row.issued <= now < row.expires:
        return "Expired"
    return "Active"


def public_pass(row):
    return AuditPass(
        identifier=str(row.id),
        month=str(row.period)[:7],
        document=row.document,
        revision=row.revision,
        expires=row.expires.isoformat(),
        state=state(row, procurement.clock()),
        label=row.label,
    )


def documents(items):
    if not items or items[-1]["snapshot"]["phase"] != "closed":
        return []
    return [m["source"] for m in items[-1]["snapshot"]["recognition"]["matches"]]


def review_grant(conn, a, month, body):
    plan = close.paid(conn, a, body.term)
    viewer = eligible_viewers(conn, a, plan).get(body.member)
    require(viewer, "Choose a current site reviewer with an enabled seat.", 403)
    items = close.history(conn, a, month, conn.info["evidence_key"])
    require(
        body.document in documents(items) and len(items) == body.revision,
        "Review the current signed version.",
    )
    now = procurement.clock()
    end = min(now + timedelta(hours=body.hours), plan["expires"])
    existing = grants(conn, a, month)
    require(
        not any(
            str(g.viewer) == body.member
            and g.revision == body.revision
            and g.document == body.document
            and state(g, now) == "Active"
            for g in existing
        ),
        "This access is already active.",
    )
    run(
        conn,
        """INSERT INTO close_audit_grants
        SELECT :id,:org,:site,:month,:revision,:document,m.id,m.version,:viewer,:version,:start,:end
        FROM memberships m WHERE m.id=:issuer""",
        id=uuid4(),
        org=a["org"],
        site=a["site_id"],
        month=period(month),
        revision=body.revision,
        document=body.document,
        viewer=viewer.id,
        version=viewer.version,
        start=now,
        end=end,
        issuer=a["member"],
    )


def room_access(conn, a):
    grant = subscriptions.buyer(conn, a)
    term = commercial.current(conn, a)
    require(
        a["role"] == "staff"
        and subscriptions.eligible(a, term, grant)
        and "internal_audit" in commercial.rights(term, procurement.clock())
        and str(a["member"]) in eligible_viewers(conn, a, term),
        "No current review access.",
        403,
    )
    return term


def inspect_document(conn, a, identifier):
    term = room_access(conn, a)
    row = next((g for g in grants(conn, a) if g.id == identifier), None)
    require(
        row and row.issued >= term["started"] and state(row, procurement.clock()) == "Active",
        "Review access unavailable.",
        404,
    )
    month = str(row.period)[:7]
    items = close.history(conn, a, month, conn.info["evidence_key"])
    require(
        len(items) == row.revision and row.document in documents(items),
        "Review access unavailable.",
        404,
    )
    match = next(
        m for m in items[-1]["snapshot"]["recognition"]["matches"] if m["source"] == row.document
    )
    audit(conn, a["member"], "room.read", identifier)
    require(
        room_access(conn, a)["version"] == term["version"]
        and state(row, procurement.clock()) == "Active",
        "Review access unavailable.",
        403,
    )
    return AuditEvidence(
        document=row.document,
        month=month,
        revision=row.revision,
        expires=row.expires.isoformat(),
        figures={
            k: match[k]
            for k in ("ordered", "accepted", "billed", "outstanding", "disputed", "collectible")
        },
        evidence=match["evidence"],
    )


def install(api, engine):
    @api.get("/portfolio/summary/{month}")
    def summary_view(month: str, request: Request) -> Rollup:
        with engine.begin() as conn:
            return rollup(conn, actor(conn, request), month)

    @api.post("/portfolio/workbook")
    def preview_excel(request: Request, body: ExcelFile) -> ExcelReview:
        with engine.begin() as conn:
            a = actor(conn, request)
            close.scope(conn, a)
            close.paid(conn, a, body.term)
            state_ = close.latest(
                close.history(conn, a, body.month, conn.info["evidence_key"]), body.month
            )
            data = convert(body.content, body.month)
            preview, _, _ = close.check_file(conn, a, state_, data)
            audit(conn, a["member"], "close.xlsx.preview", a["site_id"])
            close.paid(conn, a, body.term)
            return ExcelReview(data=data, preview=preview)

    @api.get("/portfolio/invitations")
    def batch_desk(request: Request) -> BatchDesk:
        with engine.begin() as conn:
            a = actor(conn, request)
            approver(conn, a)
            term = current(conn, a)
            batches = batch_history(conn, a)
            audit(conn, a["member"], "batch.view", a["site_id"])
            close.paid(conn, a, term["version"])
            return BatchDesk(
                term=term["version"],
                version=len(batches),
                example=example(),
                message=MESSAGE,
                expires=term["expires"].isoformat(),
                outcomes=batches[0].outcomes if batches else [],
                latest=subscriptions.stamp(batches[0].created) if batches else "",
            )

    @api.post("/portfolio/invitations/preview")
    def check_batch(request: Request, body: InviteList) -> Screening:
        with engine.begin() as conn:
            a = actor(conn, request)
            approver(conn, a)
            close.paid(conn, a, body.term)
            result = screen(conn, a, body)
            audit(conn, a["member"], "batch.preview", a["site_id"])
            close.paid(conn, a, body.term)
            return result

    @api.post("/portfolio/invitations")
    def confirm_batch(request: Request, body: InviteConfirmation) -> Receipt:
        with engine.begin() as conn:
            a = actor(conn, request)
            approver(conn, a)
            close.paid(conn, a, body.term)
            result = command(
                conn,
                request,
                a,
                "batch.queue",
                a["site_id"],
                len(batch_history(conn, a)),
                body,
                lambda: issue(conn, a, body),
            )
            close.paid(conn, a, body.term)
            return result

    @api.get("/portfolio/grants/{month}")
    def grant_desk(request: Request, month: str) -> GrantDesk:
        with engine.begin() as conn:
            a = actor(conn, request)
            approver(conn, a)
            rows = grants(conn, a, month)
            term = commercial.current(conn, a)
            enabled = subscriptions.eligible(
                a, term, commercial.scoped(conn, a, a["member"], a["site_id"])
            ) and "internal_audit" in commercial.rights(term, procurement.clock())
            items = close.history(conn, a, month, conn.info["evidence_key"]) if enabled else []
            names = (
                {k: v.name for k, v in eligible_viewers(conn, a, term).items()} if enabled else {}
            )
            result = GrantDesk(
                term=term["version"] if enabled else 0,
                revision=len(items),
                viewers=names,
                version=len(rows),
                documents=documents(items),
                grants=[public_pass(g) for g in rows],
            )
            audit(conn, a["member"], "room.admin", a["site_id"])
            if enabled:
                close.paid(conn, a, term["version"])
            return result

    @api.post("/portfolio/grants/{month}")
    def invite_auditor(request: Request, month: str, body: AccessRequest) -> Receipt:
        with engine.begin() as conn:
            a = actor(conn, request)
            approver(conn, a)
            close.paid(conn, a, body.term)
            result = command(
                conn,
                request,
                a,
                "room.grant." + month,
                a["site_id"],
                len(grants(conn, a, month)),
                body,
                lambda: review_grant(conn, a, month, body),
            )
            close.paid(conn, a, body.term)
            return result

    @api.post("/portfolio/grants/{identifier}/revoke")
    def revoke_auditor(request: Request, identifier: UUID, body: Withdraw) -> Receipt:
        with engine.begin() as conn:
            a = actor(conn, request)
            approver(conn, a)
            grant = run(
                conn,
                """SELECT r.grant_id FROM close_audit_grants g LEFT JOIN close_audit_revocations r
            ON g.id=r.grant_id WHERE g.id=:id AND g.organisation=:org AND g.site=:site""",
                id=identifier,
                org=a["org"],
                site=a["site_id"],
            ).first()
            require(grant, "Grant unavailable.", 404)

            def remove():
                require(not grant.grant_id, "Already revoked.")
                run(
                    conn,
                    "INSERT INTO close_audit_revocations VALUES(:id,:member,:now)",
                    id=identifier,
                    member=a["member"],
                    now=procurement.clock(),
                )

            return command(
                conn, request, a, "room.revoke", identifier, int(bool(grant.grant_id)), body, remove
            )

    @api.get("/portfolio/room")
    def room_index(request: Request) -> list[AuditPass]:
        with engine.begin() as conn:
            a = actor(conn, request)
            term = room_access(conn, a)
            rows = []
            for g in grants(conn, a):
                if g.issued < term["started"] or state(g, procurement.clock()) != "Active":
                    continue
                items = close.history(conn, a, str(g.period)[:7], conn.info["evidence_key"])
                if g.revision == len(items) and g.document in documents(items):
                    rows.append(public_pass(g))
            audit(conn, a["member"], "room.index", a["site_id"])
            room_access(conn, a)
            return rows

    @api.get("/portfolio/room/{identifier}")
    def room_document(request: Request, identifier: UUID) -> AuditEvidence:
        with engine.begin() as conn:
            return inspect_document(conn, actor(conn, request), identifier)
