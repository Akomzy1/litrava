"""Scoped invoice and evidence projections for the offline simulation."""

import csv
import io
import json
from datetime import date
from uuid import UUID, uuid4

from fastapi import Request
from pydantic import BaseModel

from app import bookings as jobs
from app import commercial, subscriptions
from app import procurement as p
from app.domain import finance as f
from app.domain.procurement import WAT, instant
from app.identity import Receipt, actor, audit, command, digest
from app.relationships import conflict, fail, run


def today():
    return p.clock().astimezone(WAT).date()


def day(value):
    try:
        result = date.fromisoformat(value)
        if result.isoformat() != value:
            raise ValueError()
        return result
    except (TypeError, ValueError):
        fail("Check the calendar date.", 422)


def uid(value):
    try:
        return UUID(value)
    except (TypeError, ValueError, AttributeError):
        fail()


def check(value, message):
    if not value:
        conflict(message)


def party(conn, a):
    if a["kind"] == "supplier" and a["role"] == "finance":
        return "finance"
    if a["kind"] == "operations" and a["role"] == "reviewer":
        return "reviewer"
    if a["site_id"] and jobs.authorised(conn, a, a["site_id"]):
        return "buyer"
    fail("No financial access to this site.", 403)


def scope(who):
    return {
        "finance": "b.supplier=:org",
        "buyer": "b.buyer=:org AND b.site=:site",
        "reviewer": "(b.data ? 'case' OR j.status='disputed')",
    }[who]


def params(a):
    return dict(org=a["org"], site=a["site_id"])


SQL = """SELECT b.*,s.name AS location,o.name AS seller,c.name AS customer,j.status,j.payment,
    j.details,j.snapshot,j.approved_at FROM bills b JOIN sites s ON s.id=b.site
    JOIN organisations o ON o.id=b.supplier JOIN organisations c ON c.id=b.buyer
    LEFT JOIN bookings j ON j.id=b.job WHERE """


def bill(conn, a, who, identifier, lock=True):
    row = (
        run(
            conn,
            SQL + scope(who) + " AND b.id=:id" + (" FOR UPDATE OF b" if lock else ""),
            **params(a),
            id=identifier,
        )
        .mappings()
        .first()
    )
    if not row:
        fail()
    return dict(row)


def evidence(conn, r, member, content):
    content = json.dumps(content, sort_keys=True, separators=(",", ":"))
    run(
        conn,
        """INSERT INTO review_files VALUES (:id,:bill,:actor,'v1.' || encode(pgp_sym_encrypt(:content,:key,'cipher-algo=aes256'),'base64'),:hash,:now)
        ON CONFLICT DO NOTHING""",
        id=uuid4(),
        bill=r["id"],
        actor=member,
        key=conn.info["evidence_key"],
        content=content,
        hash=digest(content),
        now=p.clock(),
    )


def post(conn, r, a, who, action, payload):
    r["version"] += 1
    run(
        conn,
        """UPDATE bills SET data=CAST(:data AS jsonb),verified=:verified,version=:v WHERE id=:id""",
        data=json.dumps(r["data"]),
        v=r["version"],
        verified=r["verified"],
        id=r["id"],
    )
    run(
        conn,
        """INSERT INTO finance_events VALUES (:id,:b,:v,:member,:party,:action,CAST(:data AS jsonb),:at)""",
        id=uuid4(),
        b=r["id"],
        v=r["version"],
        member=a["member"],
        party=who,
        action=action,
        data=json.dumps(payload),
        at=p.clock(),
    )


def booking_event(conn, j, member, event, now):
    if not j.get("snapshot") or not member:
        return
    d = j["details"]
    if event == "Supplier confirmed":
        offer = j["snapshot"]["offer"]
        run(
            conn,
            """INSERT INTO bills(id,buyer,site,supplier,reference,amount_kobo,issued,due,origin,source_ref,job,verified)
            VALUES (:id,:buyer,:site,:supplier,:ref,:amount,:issued,:due,:origin,:ref,:id,true)""",
            id=j["id"],
            buyer=j["buyer"],
            site=j["site"],
            supplier=j["supplier"],
            ref=d["invoice"],
            amount=offer["total_kobo"],
            issued=now.astimezone(WAT).date(),
            due=instant(d["due"]).astimezone(WAT).date(),
            origin="direct" if offer["existing"] else "marketplace",
        )
        evidence(
            conn,
            j,
            member,
            dict(invoice=d["invoice"], total_kobo=offer["total_kobo"], due=d["due"]),
        )
    if event in (
        "Discrepancy opened",
        "Delivery accepted",
        "Meter ticket recorded",
        "Partial delivery counted",
    ):
        evidence(
            conn,
            j,
            member,
            dict(
                event=event,
                ticket=d.get("ticket"),
                reported_l=d.get("reported_l"),
                accepted_l=d.get("accepted_l", d.get("partial_l")),
                drop=run(
                    conn,
                    "SELECT data->'drop' FROM booking_events WHERE job=:j AND version=:v",
                    j=j["id"],
                    v=j["version"],
                ).scalar(),
                reference=d.get("evidence"),
                problem=d.get("issue"),
            ),
        )

def case_for(row):
    state = row["data"].get("case")
    if state:
        return state
    if row["status"] != "disputed":
        return {}
    d = row["details"]
    delta = max(0, row["snapshot"]["plan"]["litres"] - d["accepted_l"])
    return dict(
        stage="open",
        problem=d["issue"],
        evidence=d["evidence"],
        kobo=delta * row["snapshot"]["offer"]["unit_kobo"]
        if delta and d["issue"] == "quantity"
        else row["amount_kobo"],
        owner=d.get("review_owner", "operations"),
    )


def totals(conn, row):
    d = row["details"] or {}
    credited = row["data"].get("credits", 0)
    case = case_for(row)
    paid = run(
        conn, "SELECT coalesce(sum(kobo),0) FROM applications WHERE bill=:id", id=row["id"]
    ).scalar()
    if row["payment"] == "cleared":
        paid += d["amount_kobo"]
    void = row["status"] == "cancelled"
    contested = case.get("kobo", 0) if case.get("stage") != "closed" else 0
    if row["payment"] == "contested":
        contested = row["amount_kobo"]
    return f.balance(
        row["amount_kobo"],
        row["amount_kobo"] if void else credited,
        int(paid) - row["data"].get("returned", 0),
        contested,
        row["due"],
        today(),
    )


class BillView(BaseModel):
    id: UUID
    version: int
    site: UUID
    location: str
    seller: str
    customer: str
    reference: str
    origin: str
    issued: date
    due: date
    verified: bool
    cancelled: bool
    payment: str | None
    ordered_l: int
    accepted_l: int
    partial_l: int | None
    ticket: str | None
    balance: f.Balance
    paid_on_time: bool
    open_case: bool
    stage: str
    owner: str
    next_action: str
    problem: str | None
    evidence: str | None
    proposal: int | None
    remedy: str | None
    source: str | None
    independent: str | None
    actions: list[str]
    events: list[str]
    files: list[str]
    notices: list[str]
    fee_kobo: int
    applications: dict[str, int]
    credit_note: str | None
    posted_to: dict[str, str]


def permissions(r, who, state, bal):
    stage = state.get("stage", "")
    if r["status"] == "cancelled" or r["data"].get("pending_adjustment"):
        return []
    if stage and stage != "closed":
        actions = ["evidence", "escalate"]
        if (
            who == "buyer"
            and r["verified"]
            and not r["job"]
            and not r["history"]
            and bal.collectible
        ):
            actions.append("report")
        if who == "reviewer":
            if state["problem"] == "quality" and not state.get("independent"):
                actions += ["independent"]
            elif stage == "agreed":
                actions += ["close"]
            elif stage != "proposed":
                actions += ["propose"]
        elif stage == "proposed" and who not in state.get("accepted", []):
            actions += ["accept", "reject"]
        return actions
    if who == "reviewer":
        return []
    actions = []
    if who == "buyer":
        if not r["verified"]:
            actions.append("verify")
        if not r["job"] or r["status"] == "delivered":
            actions += ["challenge", "quality"]
        if r["verified"] and not r["job"] and not r["history"] and bal.outstanding:
            actions.append("report")
    return actions


def reminder(conn, r, b, member):
    if r["history"] or not r["verified"] or not b.collectible or r["job"]:
        return []
    if not f.reminder_due(today(), r["due"], r["data"].get("notice_day")):
        return []
    linked, terms, blocked, _ = p.context(conn, r["buyer"], r["site"], today())
    seller = r["supplier"]
    if seller not in linked or seller in blocked or seller not in terms:
        return []
    run(
        conn,
        """INSERT INTO invoice_notices VALUES (:bill,:actor,:date,:amount)
          ON CONFLICT DO NOTHING""",
        bill=r["id"],
        actor=member,
        date=today(),
        amount=b.collectible,
    )
    return [
        f"Due reminder · {min(b.collectible, run(conn, 'SELECT kobo FROM invoice_notices WHERE bill=:id AND member=:member AND due_day=:day', id=r['id'], member=member, day=today()).scalar()) / 100:,.2f} NGN"
    ]


def project(conn, r, a, who, notices):
    b = totals(conn, r)
    state = case_for(r)
    stage = state.get("stage", "")
    opened = stage not in ("", "closed")
    d = r["details"] or {}
    data = r["data"]
    actions = permissions(r, who, state, b)
    events = []
    for event in run(
        conn, "SELECT * FROM finance_events WHERE bill=:id ORDER BY revision", id=r["id"]
    ).mappings():
        v = event["payload"]
        amount = f" · ₦{v['kobo'] / 100:,.2f}" if "kobo" in v else ""
        events.append(
            f"v{event['revision']} · {event['recorded'].astimezone(WAT):%d %b %Y %H:%M} WAT · {event['party']} · {event['action']}"
            + amount
        )
    files = (
        run(conn, "SELECT id FROM review_files WHERE bill=:id ORDER BY recorded,id", id=r["id"])
        .scalars()
        .all()
    )
    applies = run(
        conn,
        """SELECT x.id,x.kobo,x.transfer FROM applications x WHERE x.bill=:id AND x.reverses IS NULL
        AND NOT EXISTS(SELECT 1 FROM applications y WHERE y.reverses=x.id)""",
        id=r["id"],
    ).all()
    if data.get("pending_adjustment") or opened or data.get("returned"):
        applies = []
    paid_at = d.get("cleared_at") or data.get("settled_at")
    cancelled = r["status"] == "cancelled"
    next_action = (
        "Cancelled"
        if cancelled
        else "Review discrepancy"
        if opened
        else "Confirm original"
        if not r["verified"]
        else "Resolve overpayment directly"
        if b.refund
        else "Settled"
        if not b.outstanding
        else "Check booking"
        if r["job"]
        else "Reconcile receipt"
    )
    owner = "Operations review" if opened else "Buyer" if not r["verified"] else "Supplier finance"
    if opened and state.get("owner") == str(a["member"]):
        owner = "Assigned to you"
    return BillView(
        id=r["id"],
        version=r["version"],
        site=r["site"],
        location=r["location"],
        seller=r["seller"],
        customer=r["customer"],
        reference=r["reference"],
        origin=r["origin"],
        issued=r["issued"],
        due=r["due"],
        verified=r["verified"],
        payment=r["payment"],
        cancelled=cancelled,
        ordered_l=r["snapshot"]["plan"]["litres"] if r["job"] else 0,
        accepted_l=d.get("accepted_l", 0),
        partial_l=d.get("partial_l"),
        ticket=d.get("ticket"),
        balance=b,
        paid_on_time=bool(
            paid_at and not b.outstanding and instant(paid_at).astimezone(WAT).date() <= r["due"]
        ),
        open_case=opened,
        stage=stage,
        owner=owner,
        next_action=next_action,
        problem=state.get("problem"),
        evidence=state.get("evidence"),
        proposal=state.get("proposal"),
        remedy=state.get("remedy"),
        source=state.get("source"),
        independent=state.get("independent"),
        actions=actions,
        events=events,
        files=[str(i) for i in files],
        notices=reminder(conn, r, b, a["member"]) if notices and who == "buyer" else [],
        fee_kobo=commercial.supplier_charge(),
        credit_note=state.get("credit_note"),
        posted_to={str(k): str(t) for k, v, t in applies} if who == "finance" else {},
        applications={str(k): v for k, v, t in applies} if who == "finance" else {},
    )


class Cash(BaseModel):
    id: UUID
    invoice: UUID
    reference: str
    kobo: int
    cleared: bool
    remaining: int
    version: int
    eligible: list[str]


class PriorInvoice(BaseModel):
    id: str
    site: str
    reference: str
    amount: int
    due: str


class Statement(BaseModel):
    role: str
    month: str
    items: list[BillView]
    receipts: list[Cash]
    sites: dict[str, str]
    history: list[PriorInvoice]
    ageing: dict[str, int]
    monthly: dict[str, int | None]
    refill_date: date | None
    refill_litres: int
    reminder_version: int
    plan_name: str
    plan_version: int
    plan_usage: str
    trial_ended: bool
    subscriptions_kobo: int
    fees_kobo: int
    can_draft: bool


def statement(conn, a, who, month, notices=True):
    first = day(month + "-01")
    rows = (
        run(conn, SQL + scope(who) + " ORDER BY b.issued DESC,b.id", **params(a)).mappings().all()
    )
    items = [project(conn, r, a, who, notices) for r in rows]
    restricted = {r["id"] for r in rows if r["history"] or r["data"].get("pending_adjustment")}
    # Reviewers get the pilot's aggregate scorecard, but individual records only for cases.
    metrics = items
    if who == "reviewer":
        metrics = [
            project(conn, row, a, who, False) for row in run(conn, SQL + "TRUE").mappings().all()
        ]
    period = [i for i in metrics if i.issued.strftime("%Y-%m") == month]
    ageing = {key: 0 for key in ["current", "1–7", "8–30", "31–60", "61+"]}
    for i in metrics:
        if i.verified and not i.cancelled:
            ageing[i.balance.bucket] += i.balance.collectible
    sites = {}
    history = []
    receipts = []
    if who == "finance":
        sites = {
            str(id): name
            for id, name in run(
                conn,
                """SELECT s.id,o.name||' / '||s.name FROM relationships r
             JOIN relationship_sites l ON l.relationship_id=r.id JOIN sites s ON s.id=l.site_id
             JOIN organisations o ON o.id=r.buyer WHERE r.supplier=:org AND r.state='connected'
             ORDER BY o.name,s.name""",
                org=a["org"],
            ).all()
        }
        history = [
            dict(id=str(id), reference=ref, amount=k, due=due.isoformat(), site=str(site))
            for id, ref, k, due, site in run(
                conn,
                """SELECT h.id,h.reference,h.amount_kobo,h.due_on,s.site_id FROM historical_items h
             JOIN relationship_sites s ON s.relationship_id=h.relationship_id
             WHERE h.supplier=:org AND h.response='confirmed'
             AND NOT EXISTS(SELECT 1 FROM bills b WHERE b.history=h.id)""",
                org=a["org"],
            ).all()
            if str(site) in sites
        ]
    if who != "reviewer":
        for t in run(
            conn,
            """SELECT t.*,b.site,coalesce((SELECT sum(kobo) FROM applications x WHERE x.transfer=t.id),0) applied
            FROM invoice_transfers t JOIN bills b ON b.id=t.bill WHERE """
            + scope(who)
            + " ORDER BY t.reference",
            **params(a),
        ).mappings():
            receipts.append(
                Cash(
                    id=t["id"],
                    invoice=t["bill"],
                    reference=t["reference"],
                    kobo=t["amount_kobo"],
                    cleared=t["cleared"],
                    remaining=t["amount_kobo"] - t["applied"],
                    version=t["version"],
                    eligible=[
                        str(i.id)
                        for i in items
                        if i.site == t["site"]
                        and i.origin == "imported"
                        and i.id not in restricted
                        and i.verified
                        and i.balance.collectible
                        and str(t["id"]) not in i.posted_to.values()
                    ],
                )
            )
    reminder = (
        run(
            conn,
            "SELECT * FROM refill_dates WHERE site=:site AND member=:member",
            site=a["site_id"],
            member=a["member"],
        )
        .mappings()
        .first()
    )
    plan = commercial.current(conn, a, first) if a["role"] == "admin" else None
    enabled = commercial.rights(plan, p.clock())
    return Statement(
        role=who,
        items=items,
        sites=sites,
        history=history,
        receipts=receipts,
        ageing=ageing,
        month=month,
        monthly=f.monthly(period),
        refill_date=reminder["next_date"] if reminder else None,
        refill_litres=reminder["litres"] if reminder else 600,
        reminder_version=reminder["version"] if reminder else 0,
        plan_name=plan["plan"] if enabled else "basic",
        plan_version=plan["version"] if plan else 0,
        plan_usage=(f"{len(plan['sites'])}/{plan['site_limit']} sites and "
                    f"{len(plan['people'])}/{plan['seat_limit']} buyer users") if enabled else "",
        trial_ended=bool(not enabled and a["role"]=="admin" and commercial.history(conn,a)),
        subscriptions_kobo=0,
        fees_kobo=commercial.supplier_charge(),
        can_draft=who == "buyer" and p.site_access(conn, a, a["site_id"]) != "approver",
    )


def reference_lock(conn, value):
    run(conn, "SELECT pg_advisory_xact_lock(hashtextextended(:ref,5))", ref=value)


def require_party(conn, a, allowed):
    who = party(conn, a)
    if who not in allowed:
        fail("This role cannot make that change.", 403)
    return who


def assigned(conn):
    reviewer = run(
        conn,
        """SELECT m.id FROM memberships m JOIN organisations o ON o.id=m.organisation_id
        WHERE m.role='reviewer' AND o.kind='operations' AND NOT m.invited AND m.revoked_at IS NULL
        ORDER BY m.id LIMIT 1""",
    ).scalar()
    return str(reviewer) if reviewer else "operations"


def case_event(conn, r, a, who, body):
    state = case_for(r)
    bal = totals(conn, r)
    action = body.action
    check(action in permissions(r, who, state, bal), "Review current permissions and case stage.")
    data = r["data"]
    if who == "reviewer":
        check(
            state.get("owner") in ("operations", str(a["member"])),
            "Refer to the assigned reviewer.",
        )
        state["owner"] = str(a["member"])
    if action == "verify":
        r["verified"] = True
    elif action in ("challenge", "quality"):
        check(
            body.kobo > 0 and body.kobo <= bal.original - bal.credits and body.evidence,
            "Enter the disputed amount and supporting demo evidence.",
        )
        check(
            action != "quality" or body.source,
            "Include the supplier source reference for independent review.",
        )
        state = dict(
            stage="open",
            problem="quality" if action == "quality" else "amount",
            kobo=body.kobo,
            owner=assigned(conn),
            source=body.source,
            evidence=body.evidence,
        )
    elif action == "evidence":
        check(body.evidence, "Enter a supporting reference.")
        state["evidence"] = body.evidence
        state.update(stage="open", accepted=[])
        state.pop("independent", None)
        if body.source:
            state["source"] = body.source
    elif action in ("reject", "escalate"):
        check(body.evidence, "Record the disagreement reference.")
        state.update(stage="escalated", accepted=[], evidence=body.evidence)
    elif action == "independent":
        check(
            body.evidence and body.source,
            "Record the independent provider report and supplier source.",
        )
        state.update(stage="reviewed", independent=body.evidence, source=body.source)
    elif action == "propose":
        check(
            not r["history"] or body.remedy == "no adjustment",
            "Management history cannot generate credit.",
        )
        check(body.evidence and body.remedy, "Document the proposed remedy.")
        check(
            (body.remedy == "credit note") == bool(body.kobo)
            and body.kobo <= min(bal.disputed, bal.original - bal.credits),
            "A credit must be positive and within the disputed amount. Other remedies use zero.",
        )
        check(
            body.remedy != "supplier top-up" or (r["job"] and state["problem"] == "quantity"),
            "Only a documented supplier quantity correction can be a top-up.",
        )
        state.update(
            stage="proposed",
            remedy=body.remedy,
            proposal=body.kobo,
            evidence=body.evidence,
            accepted=[],
        )
    elif action == "accept":
        state["accepted"].append(who)
        if set(state["accepted"]) == {"buyer", "finance"}:
            state["stage"] = "agreed"
    elif action == "close":
        check(
            set(state["accepted"]) == {"buyer", "finance"} and body.evidence,
            "Both parties and closure evidence are required.",
        )
        data["credits"] = bal.credits + state["proposal"]
        state.update(stage="closed", closure=body.evidence)
        if state["proposal"]:
            state["credit_note"] = "CN-" + uuid4().hex[:12].upper()
        if r["job"]:
            j = dict(
                run(conn, jobs.BASE + " WHERE b.id=:id FOR UPDATE OF b", id=r["job"])
                .mappings()
                .one()
            )
            if state["remedy"] == "supplier top-up":
                j["details"]["original_accepted_l"] = j["details"]["accepted_l"]
                j["details"]["accepted_l"] = j["snapshot"]["plan"]["litres"]
            j["details"]["receipt"] = "REC-" + j["id"].hex[:12].upper()
            j["status"] = "delivered"
            jobs.update(
                conn,
                j,
                a["member"],
                "Case resolved",
                dict(remedy=state["remedy"], kobo=state["proposal"]),
                p.clock(),
            )
    if state:
        data["case"] = state
    if r["job"] and action in ("challenge", "quality"):
        j = dict(
            run(conn, jobs.BASE + " WHERE b.id=:id FOR UPDATE OF b", id=r["job"]).mappings().one()
        )
        j["status"] = "disputed"
        j["details"].update(
            issue=state["problem"], evidence=body.evidence, review_owner=state["owner"]
        )
        jobs.update(
            conn, j, a["member"], "Review reopened", dict(problem=state["problem"]), p.clock()
        )
    payload = body.model_dump(exclude_none=True)
    if action == "close":
        payload.update(kobo=state["proposal"], credit_note=state.get("credit_note"))
    if body.evidence:
        evidence(conn, r, a["member"], dict(revision=r["version"] + 1, **payload))
    if r["job"]:
        jobs.notify(
            conn,
            r["job"],
            "Review · " + action + " · v" + str(r["version"] + 1),
            p.clock(),
            "buyer",
            "supplier",
            "support",
        )
    post(conn, r, a, who, action, payload)


def finance(api, engine):
    from app import enterprise

    subscriptions.install(api, engine)
    enterprise.install(api, engine)
    @api.get("/finance/{month}")
    def finance_desk(month: str, request: Request) -> Statement:
        with engine.begin() as conn:
            a = actor(conn, request)
            return statement(conn, a, party(conn, a), month)

    @api.get("/files/{identifier}")
    def read_file(identifier: UUID, request: Request) -> dict[str, str]:
        with engine.begin() as conn:
            a = actor(conn, request)
            who = party(conn, a)
            row = (
                run(conn, "SELECT * FROM review_files WHERE id=:id", id=identifier)
                .mappings()
                .first()
            )
            if not row:
                fail()
            bill(conn, a, who, row["bill"], False)
            content=run(conn,"SELECT pgp_sym_decrypt(decode(:cipher,'base64'),:key)",
                cipher=row["content"][3:],key=conn.info["evidence_key"]).scalar_one()
            check(digest(content) == row["checksum"], "The evidence needs review.")
            audit(conn, a["member"], "finance.evidence", identifier)
            return dict(content=content, checksum=row["checksum"])

    @api.post("/invoices", status_code=201)
    def capture_bill(body: f.ImportBill, request: Request) -> Receipt:
        with engine.begin() as conn:
            a = actor(conn, request)
            require_party(conn, a, ["finance"])
            site = uid(body.site)

            def apply():
                issued, due = day(body.issued), day(body.due)
                check(issued <= today() and due >= issued, "Check issue and due dates.")
                if body.notice_day:
                    check(day(body.notice_day) >= issued, "Check the agreed notice date.")
                link = (
                    run(
                        conn,
                        """SELECT r.* FROM relationships r JOIN relationship_sites s ON r.id=s.relationship_id
                    WHERE r.state='connected' AND r.supplier=:org AND s.site_id=:site FOR SHARE OF r""",
                        site=site,
                        org=a["org"],
                    )
                    .mappings()
                    .first()
                )
                if not link:
                    fail()
                if body.history:
                    check(not body.notice_day, "No payment reminders on management records.")
                reference_lock(conn, body.reference)
                old = (
                    run(
                        conn,
                        "SELECT * FROM historical_items WHERE supplier=:org AND reference=:ref FOR SHARE",
                        org=a["org"],
                        ref=body.reference,
                    )
                    .mappings()
                    .all()
                )
                if old or body.history:
                    check(
                        len(old) == 1
                        and str(old[0]["id"]) == body.history
                        and old[0]["relationship_id"] == link["id"]
                        and old[0]["amount_kobo"] == body.amount_kobo
                        and old[0]["due_on"] == due
                        and old[0]["response"] == "confirmed",
                        "Use the shared historical record once with its original amount and due date.",
                    )
                identifier = uuid4()
                ok = run(
                    conn,
                    """INSERT INTO bills(id,buyer,site,supplier,reference,amount_kobo,issued,due,
                    origin,source_ref,history,verified,data) VALUES (:id,:buyer,:site,:supplier,:ref,:amount,
                    :issued,:due,'imported',:document,:history,false,CAST(:data AS jsonb)) ON CONFLICT DO NOTHING RETURNING id""",
                    id=identifier,
                    buyer=link["buyer"],
                    site=site,
                    supplier=a["org"],
                    ref=body.reference,
                    amount=body.amount_kobo,
                    issued=issued,
                    due=due,
                    document=body.document,
                    history=body.history,
                    data=json.dumps(dict(notice_day=body.notice_day)),
                ).scalar()
                check(ok, "This supplier invoice is already recorded.")
                evidence(conn, {"id": identifier}, a["member"], body.model_dump())
                audit(conn, a["member"], "bill.import", identifier)

            return command(conn, request, a, "bill.create", site, 0, body, apply)

    @api.post("/cases/{identifier}/events")
    def review_case(identifier: UUID, body: f.ReviewAction, request: Request) -> Receipt:
        with engine.begin() as conn:
            a = actor(conn, request)
            who = party(conn, a)
            r = bill(conn, a, who, identifier)
            return command(
                conn,
                request,
                a,
                "bill." + body.action,
                identifier,
                r["version"],
                body,
                lambda: case_event(conn, r, a, who, body),
            )

    @api.post("/payment-reports", status_code=201)
    def report_money(body: f.ReportTransfer, request: Request) -> Receipt:
        with engine.begin() as conn:
            a = actor(conn, request)
            who = require_party(conn, a, ["buyer"])
            r = bill(conn, a, who, uid(body.invoice))

            def apply():
                check(
                    "report" in permissions(r, who, case_for(r), totals(conn, r)),
                    "Confirm the invoice and review any disputes first.",
                )
                reference_lock(conn, body.reference)
                check(
                    not run(
                        conn, "SELECT 1 FROM transfer_refs WHERE reference=:ref", ref=body.reference
                    ).scalar(),
                    "Transfer reference already recorded.",
                )
                created = run(
                    conn,
                    """INSERT INTO invoice_transfers(id,bill,reference,amount_kobo) VALUES
                    (:id,:b,:ref,:amount) ON CONFLICT DO NOTHING RETURNING id""",
                    id=uuid4(),
                    b=r["id"],
                    ref=body.reference,
                    amount=body.kobo,
                ).scalar()
                check(created, "Transfer reference already recorded.")
                post(conn, r, a, who, "transfer reported", body.model_dump())

            return command(conn, request, a, "bill.report", r["id"], r["version"], body, apply)

    @api.post("/receipts")
    def clear_receipt(body: f.Clear, request: Request) -> Receipt:
        with engine.begin() as conn:
            a = actor(conn, request)
            who = require_party(conn, a, ["finance"])
            t = (
                run(
                    conn,
                    """SELECT t.* FROM invoice_transfers t JOIN bills b ON t.bill=b.id
              WHERE t.id=:id AND b.supplier=:org FOR UPDATE OF t""",
                    id=uid(body.transfer),
                    org=a["org"],
                )
                .mappings()
                .first()
            )
            if not t:
                fail()
            r = bill(conn, a, who, t["bill"])

            def apply():
                check(not t["cleared"], "Receipt already confirmed.")
                run(
                    conn,
                    "UPDATE invoice_transfers SET cleared=true,version=version+1 WHERE id=:id",
                    id=t["id"],
                )
                post(
                    conn,
                    r,
                    a,
                    who,
                    "funds confirmed",
                    dict(reference=t["reference"], kobo=t["amount_kobo"]),
                )

            return command(conn, request, a, "cash.clear", t["id"], t["version"], body, apply)

    @api.post("/allocations")
    def allocate(body: f.Allocate, request: Request) -> Receipt:
        with engine.begin() as conn:
            a = actor(conn, request)
            who = require_party(conn, a, ["finance"])
            t = (
                run(
                    conn,
                    """SELECT t.*,b.buyer,b.site FROM invoice_transfers t JOIN bills b ON t.bill=b.id
                WHERE t.id=:id AND b.supplier=:org FOR UPDATE OF t""",
                    id=uid(body.transfer),
                    org=a["org"],
                )
                .mappings()
                .first()
            )
            if not t:
                fail()
            r = bill(conn, a, who, uid(body.invoice))
            if r["site"] != t["site"] or r["buyer"] != t["buyer"] or r["job"]:
                fail()

            def apply():
                b = totals(conn, r)
                check(
                    t["cleared"]
                    and r["verified"]
                    and not r["history"]
                    and not r["data"].get("pending_adjustment"),
                    "Only cleared receipts and confirmed invoices can be matched.",
                )
                if body.reverses:
                    check(not r["data"].get("returned"), "Cash return already confirmed.")
                    ok = run(
                        conn,
                        """SELECT 1 FROM applications WHERE id=:id AND transfer=:transfer AND bill=:bill
                        AND kobo=:k AND reverses IS NULL
                        AND NOT EXISTS (SELECT 1 FROM applications WHERE reverses=:id)""",
                        id=uid(body.reverses),
                        transfer=t["id"],
                        bill=r["id"],
                        k=body.kobo,
                    ).scalar()
                    check(ok, "Reverse the exact original posting.")
                    check(
                        case_for(r).get("stage", "closed") == "closed",
                        "Resolve the open dispute before changing a posting.",
                    )
                    proposal = dict(
                        action="allocation reversal",
                        amount=body.kobo,
                        target=str(uid(body.reverses)),
                        transfer=str(t["id"]),
                        reference="REV-" + uuid4().hex[:16].upper(),
                        proposer=str(a["member"]),
                    )
                    r["data"]["pending_adjustment"] = proposal
                    post(conn, r, a, who, "allocation reversal proposed", proposal)
                    return
                else:
                    used = run(
                        conn,
                        "SELECT coalesce(sum(kobo),0) FROM applications WHERE transfer=:id",
                        id=t["id"],
                    ).scalar()
                    check(
                        body.kobo <= min(b.collectible, t["amount_kobo"] - used),
                        "Cannot allocate disputed or unavailable funds.",
                    )
                applied = run(
                    conn,
                    """INSERT INTO applications VALUES (:id,:transfer,:bill,:amount,:reversal)
                    ON CONFLICT DO NOTHING RETURNING id""",
                    id=uuid4(),
                    transfer=t["id"],
                    bill=r["id"],
                    amount=body.kobo,
                    reversal=None,
                ).scalar()
                check(applied, "This allocation or reversal already exists.")
                if not totals(conn, r).outstanding:
                    r["data"]["settled_at"] = p.clock().isoformat()
                else:
                    r["data"].pop("settled_at", None)
                post(
                    conn,
                    r,
                    a,
                    who,
                    "allocated",
                    dict(**body.model_dump(), id=str(applied)),
                )

            return command(conn, request, a, "cash.apply", r["id"], r["version"], body, apply)

    @api.post("/refills")
    def refills(body: f.Reminder, request: Request) -> Receipt:
        with engine.begin() as conn:
            a = actor(conn, request)
            require_party(conn, a, ["buyer"])
            site = uid(body.site)
            p.site_access(conn, a, site, True)
            v = (
                run(
                    conn,
                    "SELECT version FROM refill_dates WHERE member=:member AND site=:site FOR UPDATE",
                    member=a["member"],
                    site=site,
                ).scalar()
                or 0
            )

            def apply():
                when = day(body.next_date) if body.next_date else None
                check(not when or when >= today(), "Use today or a later date.")
                run(
                    conn,
                    """INSERT INTO refill_dates(site,member,next_date,litres) VALUES (:site,:member,:day,:l)
                    ON CONFLICT (site,member) DO UPDATE SET version=refill_dates.version+1,
                    next_date=excluded.next_date,litres=excluded.litres""",
                    site=site,
                    member=a["member"],
                    day=when,
                    l=body.litres,
                )

            return command(conn, request, a, "refill.schedule", site, v, body, apply)

    @api.post("/subscriptions/downgrade")
    @api.post("/subscriptions/enable")
    def change_plan(body: f.PlanChange, request: Request) -> Receipt:
        with engine.begin() as conn:
            a = actor(conn, request)
            require_party(conn, a, ["buyer"])
            month = day(body.month + "-01")
            plan = commercial.current(conn, a, month)
            enable = request.url.path.endswith("/enable")
            if a["role"] != "admin" or month != today().replace(day=1):
                fail("No current buyer plan.", 403)
            if enable != bool(body.member and body.site) or bool(body.member) != bool(body.site):
                fail("Check member and site.", 422)

            def apply():
                commercial.change(conn, a, month, p.clock(),
                                  uid(body.member) if enable else None,
                                  uid(body.site) if enable else None)

            action = "plan.enable" if enable else "plan.downgrade"
            result = command(conn, request, a, action, a["org"], plan["version"] if plan else commercial.revision(conn,a), body, apply)
            if enable and not commercial.current(conn, a):
                fail("Access ended. Refresh the plan.", 403)
            return result

    @api.post("/subscriptions", status_code=201)
    def subscribe(body: f.Subscription, request: Request) -> Receipt:
        with engine.begin() as conn:
            a = actor(conn, request)
            require_party(conn, a, ["buyer"])
            if a["role"] != "admin":
                fail("Buyer administrator required.", 403)

            def apply():
                check(day(body.month + "-01") == today().replace(day=1),
                      "Only the current demo month is available.")
                commercial.start(conn, a, body.plan.lower().replace(" ", "_"), p.clock())

            return command(conn, request, a, "plan.simulate", a["org"], 0, body, apply)

    @api.get("/reports/fee-trial")
    def fee_example(request: Request) -> dict[str, int]:
        with engine.begin() as conn:
            require_party(conn, actor(conn, request), ["finance", "reviewer"])
            return {"All supplier participation": commercial.supplier_charge()}

    @api.get("/reports/buyer/{version}/{feature}")
    def review(version: int, feature: str, request: Request) -> dict[str, int]:
        with engine.begin() as conn:
            a = actor(conn, request)
            require_party(conn, a, ["buyer"])
            commercial.authorise(conn, a, feature, p.clock(), version)
            month = today().strftime("%Y-%m")
            rows = statement(conn, a, "buyer", month, False).monthly
            commercial.authorise(conn, a, feature, p.clock(), version)
            return {"cases": rows["cases"], "disputed_kobo": rows["disputed_kobo"]}


    @api.post("/exports")
    def export(body: f.Export, request: Request) -> dict[str, str]:
        with engine.begin() as conn:
            a = actor(conn, request)
            who = require_party(conn, a, ["buyer", "finance"])
            site = uid(body.site)
            if who == "buyer" and a["site_id"] != site:
                fail()
            desk = statement(conn, a, who, body.month, False)
            if who == "finance" and not any(row.site == site for row in desk.items):
                fail()
            output = io.StringIO()
            writer = csv.writer(output)
            writer.writerow(
                [
                    "simulation_month",
                    "origin",
                    "issue_day",
                    "due_day",
                    "ordered_l",
                    "accepted_l",
                    "original_kobo",
                    "credits_kobo",
                    "paid_kobo",
                    "outstanding_kobo",
                    "disputed_kobo",
                    "collectible_kobo",
                    "status",
                ]
            )
            for i in desk.items:
                if i.site != site or i.issued.strftime("%Y-%m") != body.month:
                    continue
                b = i.balance
                writer.writerow(
                    [
                        body.month,
                        i.origin,
                        i.issued,
                        i.due,
                        i.ordered_l,
                        i.accepted_l,
                        b.original,
                        b.credits,
                        b.paid,
                        b.outstanding,
                        b.disputed,
                        b.collectible if i.verified else 0,
                        "cancelled"
                        if i.cancelled
                        else "review"
                        if i.open_case
                        else "confirmed"
                        if i.verified
                        else "unverified",
                    ]
                )
            audit(conn, a["member"], "statement.export", site)
            return {"csv": output.getvalue()}
