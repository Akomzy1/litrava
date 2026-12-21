"""Simulated buyer approvals and supplier-owned delivery records. No external effects."""

import json
import secrets
from datetime import datetime
from uuid import UUID, uuid4

from fastapi import Request
from pydantic import BaseModel

from app import procurement as p
from app.domain.delivery import (
    CONFIRM_TIME,
    REVIEW_TIME,
    Acceptance,
    Assignment,
    Award,
    Departure,
    Reconcile,
    Stock,
    Stop,
    Ticket,
    Transfer,
    check_time,
    due_notices,
    released,
)
from app.domain.procurement import instant
from app.identity import Receipt, actor, command, digest
from app.relationships import conflict, fail, run


def require_ok(test, msg):
    if not test:
        conflict(msg)


def authorised(conn, a, site):
    if a["site_id"] != site or a["kind"] not in ("household", "buyer"):
        return False
    return run(
        conn,
        """SELECT EXISTS(SELECT 1 FROM permitted_grants g WHERE g.site_id=:site AND g.member_id=:member
       AND g.organisation_id=:org AND (g.role IN ('approver','household') OR
       (g.role='requester' AND EXISTS(SELECT 1 FROM site_approvers WHERE site=:site AND member=:member))))""",
        site=site,
        org=a["org"],
        member=a["member"],
    ).scalar()


def last_job(conn, identifier):
    return (
        run(
            conn,
            """SELECT b.* FROM bookings b JOIN procurement_rounds r ON r.id=b.round_id
        WHERE b.request_id=:request ORDER BY r.revision DESC LIMIT 1 FOR UPDATE OF b""",
            request=identifier,
        )
        .mappings()
        .first()
    )


def notify(conn, job, event, now, *audiences):
    for audience in audiences or ("buyer", "supplier"):
        run(
            conn,
            """INSERT INTO booking_alerts VALUES (:job,:target,:event,:now) ON CONFLICT DO NOTHING""",
            job=job,
            target=audience,
            event=event,
            now=now,
        )


def record(conn, job, member, event, data, now):
    run(
        conn,
        """INSERT INTO booking_events VALUES (:id,:v,:member,:event,CAST(:data AS jsonb),:now)""",
        id=job["id"],
        v=job["version"],
        member=member,
        event=event,
        data=json.dumps(data),
        now=now,
    )
    notify(conn, job["id"], event, now)


def update(conn, job, member, event, data, now):
    job["version"] += 1
    run(
        conn,
        """UPDATE bookings SET status=:status,payment=:payment,details=CAST(:details AS jsonb),
        version=:v WHERE id=:id""",
        status=job["status"],
        payment=job["payment"],
        details=json.dumps(job["details"]),
        v=job["version"],
        id=job["id"],
    )
    record(conn, job, member, event, data, now)
    from app.finance import booking_event

    booking_event(conn, job, member, event, now)


def sweep(conn, now, a):
    # Local timer processing on workspace reads, never an outbound notification.
    rows = run(
        conn,
        """SELECT b.* FROM bookings b JOIN procurement_requests p ON p.id=b.request_id
       WHERE ((b.status='awaiting_supplier' AND b.confirm_by<=:now)
       OR b.status IN ('booked','awaiting_receipt') OR b.payment='reported')
       AND (:review OR b.supplier=:org OR (p.buyer=:org AND p.site=:site AND EXISTS (
          SELECT 1 FROM permitted_grants g WHERE g.member_id=:member AND g.site_id=p.site)))
       ORDER BY b.id FOR UPDATE OF b SKIP LOCKED""",
        now=now,
        review=a["kind"] == "operations" and a["role"] == "reviewer",
        org=a["org"],
        site=a["site_id"],
        member=a["member"],
    ).mappings()
    for row in rows:
        if row["status"] == "awaiting_supplier":
            job = dict(row)
            job["status"] = "expired"
            update(conn, job, None, "Confirmation expired", {}, now)
        else:
            for event in due_notices(row["status"], row["payment"], row["details"], now):
                notify(conn, row["id"], event, now, "buyer", "supplier", "support", "recipient")


def blocked(conn, identifier):
    last = last_job(conn, identifier)
    return bool(last and not released(last["status"], last["payment"]))


def review_snapshot(conn, r, offer):
    invite = run(
        conn,
        """SELECT i.scope_hash,i.agreement_id,v.revision FROM bid_inbox i
       LEFT JOIN term_versions v ON v.id=i.agreement_id WHERE i.round_id=:id AND i.supplier=:supplier""",
        id=r["round_id"],
        supplier=offer.supplier,
    ).one()
    recipient = run(
        conn,
        """SELECT m.id,u.display_name FROM permitted_grants g JOIN memberships m ON g.member_id=m.id
       JOIN users u ON u.id=m.user_id WHERE g.site_id=:site AND m.organisation_id=:org
       AND m.revoked_at IS NULL AND NOT m.invited AND g.role IN ('recipient','household','requester')
       ORDER BY CASE g.role WHEN 'recipient' THEN 1 WHEN 'household' THEN 2 ELSE 3 END,m.id LIMIT 1""",
        site=r["site"],
        org=r["buyer"],
    ).first()
    require_ok(recipient, "Assign an active recipient to this site.")
    previous = last_job(conn, r["id"])
    return dict(
        offer=offer.model_dump(mode="json"),
        plan=r["current_plan"],
        request_version=r["version"],
        agreement=invite.revision,
        terms_id=str(invite.agreement_id) if invite.agreement_id else None,
        scope=invite.scope_hash,
        recipient=str(recipient.id),
        recipient_name=recipient.display_name,
        previous=str(previous["id"]) if previous else None,
        previous_total=previous["snapshot"]["offer"]["total_kobo"] if previous else None,
        matching_fee_kobo=0,
        rule="AGO-v1.7",
        currency="NGN",
        po=str(r["id"]),
        maker=str(r["created_by"]),
        controls={k: v for k, v in p.policy(conn, r["site"]).items() if k != "site"},
    )


def fingerprint(snapshot):
    return digest(json.dumps(snapshot, sort_keys=True))


def create_review(conn, a, r, offer):
    data = review_snapshot(conn, r, offer)
    result = p.Approval(
        asset=data["controls"]["asset"],
        centre=data["controls"]["centre"],
        offer=offer,
        origin="existing" if offer.existing else "marketplace",
        agreement=data["agreement"],
        recipient=data["recipient_name"],
        previous_kobo=data["previous_total"],
    )
    if authorised(conn, a, r["site"]) and p.independent(conn, a, r):
        result.review_token = secrets.token_hex(32)
        result.valid_until = min(offer.expires, p.clock() + REVIEW_TIME)
        run(
            conn,
            """INSERT INTO approval_reviews VALUES (:token,:id,:member,:offer,:stamp,:until)""",
            token=digest(result.review_token),
            id=r["id"],
            member=a["member"],
            offer=offer.id,
            stamp=fingerprint(data),
            until=result.valid_until,
        )
    return result


def reserve(conn, r, data, now):
    # Commit the booking and its budget reservation under the same organisation lock.
    period = now.astimezone(p.WAT).strftime("%Y-%m")
    run(conn, "SELECT pg_advisory_xact_lock(hashtextextended(:key,3))", key=str(r["buyer"]))
    committed = run(
        conn,
        """SELECT coalesce(sum((b.snapshot->'offer'->>'total_kobo')::bigint),0)
       FROM bookings b JOIN procurement_requests p ON p.id=b.request_id WHERE p.buyer=:buyer
       AND b.status NOT IN ('expired','cancelled')
       AND to_char(b.approved_at AT TIME ZONE 'Africa/Lagos','YYYY-MM')=:period""",
        buyer=r["buyer"],
        period=period,
    ).scalar()
    cost = data["offer"]["total_kobo"]
    rules = data["controls"]
    require_ok(
        cost <= rules["ceiling_kobo"] and committed + cost <= rules["monthly_kobo"],
        "Order or shared monthly limit exceeded. Splitting the purchase cannot raise the limit.",
    )


def approve(conn, a, r, body, secret):
    if not authorised(conn, a, r["site"]) or not p.independent(conn, a, r):
        fail("An assigned approver is required.", 403)
    token = digest(body.review_token)
    review = (
        run(
            conn,
            """SELECT * FROM approval_reviews WHERE token_hash=:token AND request_id=:id
        AND member=:member""",
            token=token,
            id=r["id"],
            member=a["member"],
        )
        .mappings()
        .first()
    )
    require_ok(
        review and r["round_id"] and str(review["offer"]) == body.offer,
        "Review the current offer again.",
    )
    # The request lock serialises competing quotes and awards. Keep verification stable to commit.
    run(
        conn,
        """SELECT id FROM credentials WHERE organisation_id=(
        SELECT supplier FROM private_offers WHERE id=:offer) ORDER BY id FOR SHARE""",
        offer=review["offer"],
    )
    now = p.clock()
    offers = p.compare(conn, r, now, secret).offers
    selected = next(
        (
            o
            for o in offers
            if str(o.id) == body.offer
            and o.revision == body.revision
            and o.total_kobo == body.total_kobo
            and not o.reason
        ),
        None,
    )
    require_ok(
        selected, "The quote changed or expired. Check supplier eligibility and price again."
    )
    data = review_snapshot(conn, r, selected)
    now = p.clock()
    require_ok(
        now < review["valid_until"] and fingerprint(data) == review["fingerprint"],
        "Approval review expired or changed. Preview the current terms.",
    )
    require_ok(
        body.replacement == bool(data["previous"]) and not blocked(conn, r["id"]),
        "A replacement requires fresh consent and a closed prior booking.",
    )
    reserve(conn, r, data, now)
    from app.relationships import record_origin

    record_origin(
        conn, r["buyer"], selected.supplier, "existing" if selected.existing else "marketplace"
    )
    data["approver"] = str(a["member"])
    job = dict(id=uuid4(), version=1)
    run(
        conn,
        """INSERT INTO bookings(id,request_id,round_id,proof,supplier,recipient,snapshot,
        approved_at,confirm_by,status,payment,previous) VALUES (:id,:request,:round,:proof,:supplier,
        :recipient,CAST(:snapshot AS jsonb),:now,:until,'awaiting_supplier','unpaid',:previous)""",
        id=job["id"],
        request=r["id"],
        round=r["round_id"],
        proof=token,
        supplier=selected.supplier,
        recipient=data["recipient"],
        snapshot=json.dumps(data),
        now=now,
        until=now + CONFIRM_TIME,
        previous=data["previous"],
    )
    run(
        conn,
        """UPDATE procurement_requests SET version=version+1,plan=CAST(:plan AS jsonb) WHERE id=:id""",
        id=r["id"],
        plan=json.dumps(data["plan"]),
    )
    record(
        conn,
        job,
        a["member"],
        "Approval recorded",
        {"offer": body.offer, "replacement": body.replacement},
        now,
    )


def payee(conn, supplier, now):
    # The non-routable fixture alias is bound to the reviewed ownership evidence.
    return run(
        conn,
        """SELECT c.number_ref FROM credentials c JOIN reviews v ON v.credential_id=c.id
       AND v.version=c.version JOIN memberships m ON m.id=v.reviewer
       WHERE c.organisation_id=:org AND c.subject='bank' AND v.decision='verified'
       AND v.evidence IS NOT NULL AND v.reviewed_at<=:now AND v.valid_to>:now
       AND m.organisation_id<>:org AND m.role='reviewer'""",
        org=supplier,
        now=now,
    ).scalar()


BASE = """SELECT b.*,p.buyer,p.site,s.name AS location,r.opened_at,r.plan AS current_plan,
         i.scope_hash,o.name AS seller FROM bookings b JOIN procurement_requests p ON p.id=b.request_id
         JOIN sites s ON s.id=p.site JOIN organisations o ON b.supplier=o.id
         JOIN procurement_rounds r ON r.id=b.round_id
         JOIN bid_inbox i ON i.round_id=b.round_id AND i.supplier=b.supplier """


def role(conn, a, j):
    if a["org"] == j["supplier"] and a["role"] in ("finance", "dispatcher"):
        return a["role"]
    if a["org"] == j["buyer"] and a["site_id"] == j["site"]:
        if authorised(conn, a, j["site"]):
            return "approver"
        grant = run(
            conn,
            "SELECT role FROM permitted_grants WHERE site_id=:site AND member_id=:member",
            site=j["site"],
            member=a["member"],
        ).scalar()
        if grant == "requester":
            return "requester"
        if grant == "recipient" and a["member"] == j["recipient"]:
            return "recipient"
    return None


class Drop(BaseModel):
    ticket: str
    reported_l: int
    accepted_l: int
    rejected_l: int
    evidence: str
    recorded: datetime


def drop_history(conn, job):
    return [
        Drop(**row["data"]["drop"], recorded=row["occurred_at"])
        for row in run(
            conn,
            """SELECT data,occurred_at FROM booking_events
                WHERE job=:job AND data ? 'drop' ORDER BY version""",
            job=job,
        ).mappings()
    ]


class Job(BaseModel):
    drops: list[Drop]
    id: UUID
    request_id: UUID
    version: int
    role: str
    status: str
    seller: str
    location: str | None
    recipient: str | None
    litres: int
    confirm_by: datetime
    arrival: datetime
    deadline: str
    payment: str | None
    payee: str | None
    total_kobo: int | None
    unit_kobo: int | None
    actions: list[str]
    alerts: list[str]
    details: dict[str, str | int]
    short_l: int | None
    fee_frozen: bool


def actions(j, who, a, now):
    status, payment, d = j["status"], j["payment"], j["details"]
    result = []
    if status == "awaiting_supplier" and now < j["confirm_by"]:
        if who == "dispatcher":
            result += ["confirm", "cancel"]
        if who == "approver":
            result.append("withdraw")
    if status == "booked":
        if who == "dispatcher":
            result += ["cancel"]
            if now < instant(d["dispatch_by"]):
                if "team" not in d:
                    result.append("assignments")
                elif payment == "cleared":
                    result.append("depart")
        if who == "approver" and payment == "unpaid" and now < instant(d["dispatch_by"]):
            result.append("payment-reports")
        if who == "finance" and payment == "reported":
            result += ["received", "contested"]
    if status == "cancelled" and payment in ("reported", "cleared", "contested"):
        if who == "finance" and not d.get("resolution"):
            result.append("resolved with buyer")
        if who == "approver" and d.get("resolution"):
            result.append("accept resolution")
    if status == "in_transit" and who == "dispatcher":
        result += ["update", "ticket"]
    if status == "awaiting_receipt" and a["member"] == j["recipient"]:
        result.append("responses")
    return result


def project(conn, a, j, who, now):
    s = j["snapshot"]
    o = s["offer"]
    d = j["details"].copy()
    d.pop("review_owner", None)
    financial = who != "recipient"
    # Expose assignment in the operations projection only.
    after = j["status"] not in ("awaiting_supplier", "cancelled", "expired")
    audience = {"dispatcher": "supplier", "finance": "supplier", "recipient": "recipient"}.get(
        who, "buyer"
    )
    alerts = (
        run(
            conn,
            "SELECT event FROM booking_alerts WHERE job=:id AND audience=:target ORDER BY created_at,event",
            id=j["id"],
            target=audience,
        )
        .scalars()
        .all()
    )
    available = actions(j, who, a, now)
    alias = payee(conn, j["supplier"], now) if "payment-reports" in available else None
    if not financial:
        d = {
            k: v
            for k, v in d.items()
            if k
            in (
                "eta",
                "reported_l",
                "ticket",
                "ticket_at",
                "partial_l",
                "accepted_l",
                "issue",
                "accepted_at",
                "evidence",
            )
        }
    if who == "finance":
        d = {
            k: v
            for k, v in d.items()
            if k
            in (
                "reference",
                "reported_at",
                "amount_kobo",
                "cleared_at",
                "invoice",
                "due",
                "contested_kobo",
                "resolution",
            )
        }
    return Job(
        drops=drop_history(conn, j["id"]) if who != "finance" else [],
        id=j["id"],
        request_id=j["request_id"],
        version=j["version"],
        role=who,
        status=j["status"],
        seller=j["seller"],
        location=j["location"]
        if who not in ("finance", "dispatcher") or (who == "dispatcher" and after)
        else None,
        recipient=s["recipient_name"]
        if who in ("approver", "requester", "recipient") or (who == "dispatcher" and after)
        else None,
        litres=s["plan"]["litres"],
        confirm_by=j["confirm_by"],
        arrival=o["arrival"],
        deadline=s["plan"]["deadline"],
        payment=j["payment"] if financial else None,
        payee=alias,
        total_kobo=o["total_kobo"] if financial else None,
        unit_kobo=o["unit_kobo"] if financial else None,
        actions=available,
        alerts=alerts,
        details=d,
        short_l=s["plan"]["litres"] - d["accepted_l"] if "accepted_l" in d else None,
        fee_frozen=False,
    )


def transition(conn, a, j, who, body, now, secret):
    d = j["details"]
    order = j["snapshot"]
    offer = order["offer"]
    identity = j["id"]
    is_supplier = who == "dispatcher"
    if isinstance(body, Stock):
        key = "confirm"
    elif isinstance(body, Stop):
        key = "cancel" if is_supplier else "withdraw"
    elif isinstance(body, Transfer):
        key = "payment-reports"
    elif isinstance(body, Reconcile):
        key = body.decision
    elif isinstance(body, Assignment):
        key = "assignments"
    elif isinstance(body, Acceptance):
        key = "responses"
    else:
        key = body.action
    require_ok(
        key in actions(j, who, a, now),
        "This step is unavailable. Check the role, payment and deadline.",
    )
    if key in ("confirm", "assignments", "depart", "payment-reports"):
        _, choice, _ = p.scope_for(conn, j, j["supplier"], secret)
        require_ok(choice, "Service eligibility or terms changed. Contact support.")
        now = p.clock()
        require_ok(key in actions(j, who, a, now), "Deadline passed. Refresh this booking.")
    event = key
    if key == "confirm":
        when = check_time(body.dispatch_by)
        require_ok(
            when and now < when <= instant(offer["arrival"]),
            "Choose a future dispatch deadline by the promised arrival.",
        )
        j["status"] = "booked"
        d.update(
            dispatch_by=when.isoformat(),
            due=when.isoformat(),
            invoice="INV-" + identity.hex[:12].upper(),
            eta=offer["arrival"],
        )
        event = "Supplier confirmed"
    elif key in ("cancel", "withdraw"):
        require_ok(
            (body.reason == "buyer withdrawal") == (not is_supplier),
            "Choose the applicable cancellation reason.",
        )
        j["status"] = "cancelled"
        d.update(reason=body.reason)
        event = "Supplier cancelled" if is_supplier else "Buyer withdrew"
        if j["payment"] != "unpaid":
            notify(conn, identity, "Payment resolution required", now, "support")
    elif key == "payment-reports":
        require_ok(
            body.payee == payee(conn, j["supplier"], now),
            "Payee verification changed. Pause and contact support.",
        )
        require_ok(body.amount_kobo == offer["total_kobo"], "Report the exact prepaid total.")
        from app.finance import reference_lock

        reference_lock(conn, body.reference)
        if run(
            conn, "SELECT 1 FROM invoice_transfers WHERE reference=:ref", ref=body.reference
        ).scalar():
            notify(conn, identity, "Duplicate reference under review", now, "support", "buyer")
            return "Duplicate reference blocked"
        unique = run(
            conn,
            """INSERT INTO transfer_refs VALUES (:ref,:id,:amount,:now)
          ON CONFLICT DO NOTHING RETURNING reference""",
            ref=body.reference,
            id=identity,
            amount=body.amount_kobo,
            now=now,
        ).scalar()
        if not unique:
            notify(conn, identity, "Duplicate reference under review", now, "support", "buyer")
            return "Duplicate reference blocked"
        d.update(
            reference=body.reference, amount_kobo=body.amount_kobo, reported_at=now.isoformat()
        )
        j["payment"] = "reported"
        event = "Transfer reported"
    elif key == "received":
        j["payment"] = "cleared"
        d["cleared_at"] = now.isoformat()
        event = "Supplier finance confirmed receipt"
    elif key == "contested":
        j["payment"] = "contested"
        d["contested_kobo"] = d["amount_kobo"]
        notify(conn, identity, "Payment contested", now, "support")
        event = "Payment contested"
    elif key == "resolved with buyer":
        d["resolution"] = "Supplier acknowledged external resolution"
        event = "Resolution awaiting buyer"
    elif key == "accept resolution":
        j["payment"] = "resolved"
        d["resolution"] = "Both parties confirmed external resolution"
        event = "Payment resolution acknowledged"
    elif key == "assignments":
        suffix = body.team[-1]
        d.update(
            team=body.team,
            driver="Demo driver " + suffix,
            vehicle="Demo tanker " + suffix,
            carrier=j["seller"],
        )
        event = "Supplier assigned crew"
    elif key in ("depart", "update"):
        eta = check_time(body.eta)
        require_ok(eta and eta >= now, "Choose a current or future arrival estimate.")
        d.update(eta=eta.isoformat())
        j["status"] = "in_transit"
        if key == "depart":
            d["departed_at"] = now.isoformat()
        if eta > instant(offer["arrival"]):
            notify(
                conn, identity, "Arrival delayed", now, "buyer", "supplier", "recipient", "support"
            )
        event = "Supplier departed" if key == "depart" else "Arrival updated"
    elif key == "ticket":
        require_ok(
            not any(row.ticket == body.ticket for row in drop_history(conn, identity)),
            "This supplier ticket was already counted.",
        )
        d.update(ticket=body.ticket, reported_l=body.reported_l, ticket_at=now.isoformat())
        j["status"] = "awaiting_receipt"
        event = "Meter ticket recorded"
        notify(conn, identity, "Confirm delivery", now, "recipient")
    elif key == "responses":
        prior = drop_history(conn, identity)
        total = sum(row.accepted_l for row in prior) + body.accepted_l
        difference = order["plan"]["litres"] - total
        require_ok(difference >= 0, "Accepted litres cannot exceed the order.")
        mismatch = body.accepted_l != d["reported_l"] or body.rejected_l or body.issue != "none"
        require_ok(
            body.evidence or (body.final and not prior and not mismatch and not difference),
            "Enter unique evidence for split deliveries and differences.",
        )
        require_ok(
            not any(row.evidence == body.evidence for row in prior),
            "This receipt evidence was already counted.",
        )
        if not body.final:
            require_ok(
                not mismatch and body.accepted_l and difference,
                "Continue only a clean partial drop. Record any discrepancy for review.",
            )
            d["partial_l"] = total
            j["status"] = "in_transit"
            notify(conn, identity, "Further supplier ticket required", now, "supplier")
            return "Partial delivery counted"
        disputed = difference != 0 or mismatch
        d.pop("partial_l", None)
        issue = body.issue
        if disputed:
            require_ok(body.evidence, "Attach a fictional evidence reference for the discrepancy.")
            if issue == "none":
                issue = "quantity"
            run(
                conn,
                """INSERT INTO delivery_cases VALUES (:id,:diff,:issue,:evidence,:now,true)""",
                id=identity,
                diff=difference,
                issue=issue,
                evidence=body.evidence,
                now=now,
            )
            # A blocked or offline reviewer must never prevent recording the recipient's issue.
            owner = run(
                conn,
                """SELECT m.id FROM memberships m JOIN organisations o
                ON o.id=m.organisation_id WHERE o.kind='operations' AND m.role='reviewer'
                AND NOT m.invited AND m.revoked_at IS NULL ORDER BY m.id LIMIT 1""",
            ).scalar()
            d["review_owner"] = str(owner) if owner else "operations"
            j["status"] = "disputed"
            event = "Discrepancy opened"
            notify(conn, identity, event, now, "support", "recipient")
        else:
            j["status"] = "delivered"
            d["receipt"] = "REC-" + identity.hex[:12].upper()
            event = "Delivery accepted"
            notify(conn, identity, event, now, "recipient")
        d.update(
            accepted_l=total,
            accepted_at=now.isoformat(),
            issue=issue,
            evidence=body.evidence,
        )
    return event


def bookings(api, engine, secret):
    @api.post("/requests/{identifier}/awards", status_code=201)
    def award(identifier: UUID, body: Award, request: Request) -> Receipt:
        with engine.begin() as conn:
            a = actor(conn, request)
            r = p.current_request(conn, a, identifier)
            return command(
                conn,
                request,
                a,
                "booking.award",
                identifier,
                r["version"],
                body,
                lambda: approve(conn, a, r, body, secret),
            )

    @api.get("/bookings")
    def jobs(request: Request) -> list[Job]:
        with engine.begin() as conn:
            a = actor(conn, request)
            now = p.clock()
            sweep(conn, now, a)
            rows = run(
                conn,
                BASE
                + """WHERE b.supplier=:org OR (p.buyer=:org AND p.site=:site)
                ORDER BY b.approved_at DESC,b.id LIMIT 50""",
                org=a["org"],
                site=a["site_id"],
            ).mappings()
            visible=[]
            for j in rows:
                who=role(conn,a,j)
                if not who:
                    continue
                if j["status"] in ("awaiting_supplier","booked"):
                    _,choice,_=p.scope_for(conn,j,j["supplier"],secret)
                    if not choice:
                        notify(conn,j["id"],"Eligibility changed · review before dispatch",now,
                            "buyer","supplier","support","recipient")
                visible.append(project(conn,a,j,who,now))
            return visible

    @api.get("/booking-alerts")
    def support(request: Request) -> list[str]:
        with engine.begin() as conn:
            a = actor(conn, request)
            if a["kind"] != "operations" or a["role"] != "reviewer":
                fail()
            sweep(conn, p.clock(), a)
            # Only the dispute reference belongs in the human review queue.
            referrals = (
                run(
                    conn,
                    """SELECT DISTINCT upper(left(r.id::text,8)) ||
                ' · Review introduction evidence · free participation · ' || upper(left(o.referral::text,8))
                FROM pair_origins o JOIN relationships r USING (buyer,supplier)
                WHERE o.disputed AND r.accepted_at IS NOT NULL ORDER BY 1""",
                )
                .scalars()
                .all()
            )
            return list(referrals) + list(
                run(
                    conn,
                    """SELECT upper(left(a.job::text,8)) || ' · ' || a.event ||
                  CASE WHEN a.event='Discrepancy opened' THEN
                    ' · ' || c.problem || ' · ' || c.difference_l || ' L difference · ' ||
                    CASE WHEN b.details->>'review_owner'=:member THEN 'Assigned to you'
                         ELSE 'Operations review' END
                  ELSE '' END FROM booking_alerts a JOIN bookings b ON b.id=a.job
                  LEFT JOIN delivery_cases c ON c.job=a.job
                WHERE a.audience='support' ORDER BY a.created_at DESC LIMIT 50""",
                    member=str(a["member"]),
                ).scalars()
            )

    def action(identifier, body, request, operation):
        with engine.begin() as conn:
            a = actor(conn, request)
            row = (
                run(conn, BASE + " WHERE b.id=:id FOR UPDATE OF b", id=identifier)
                .mappings()
                .first()
            )
            if not row or not (who := role(conn, a, row)):
                fail()
            j = dict(row)

            def apply():
                now = p.clock()
                for notice in due_notices(j["status"], j["payment"], j["details"], now):
                    notify(
                        conn, identifier, notice, now, "buyer", "supplier", "support", "recipient"
                    )
                event = transition(conn, a, j, who, body, now, secret)
                payload = body.model_dump(exclude={"payee"})
                if isinstance(body, Acceptance):
                    d = j["details"]
                    payload["drop"] = dict(
                        ticket=d["ticket"],
                        reported_l=d["reported_l"],
                        accepted_l=body.accepted_l,
                        rejected_l=body.rejected_l,
                        evidence=body.evidence or d["receipt"],
                    )
                update(conn, j, a["member"], event, payload, now)

            return command(
                conn, request, a, "booking." + operation, identifier, j["version"], body, apply
            )

    @api.post("/bookings/{identifier}/confirm")
    def confirm(identifier: UUID, body: Stock, request: Request) -> Receipt:
        return action(identifier, body, request, "confirm")

    @api.post("/bookings/{identifier}/cancel")
    def cancel_job(identifier: UUID, body: Stop, request: Request) -> Receipt:
        return action(identifier, body, request, "cancel")

    @api.post("/bookings/{identifier}/payment-reports")
    def transfer(identifier: UUID, body: Transfer, request: Request) -> Receipt:
        return action(identifier, body, request, "report")

    @api.post("/bookings/{identifier}/receipts")
    def receipt(identifier: UUID, body: Reconcile, request: Request) -> Receipt:
        return action(identifier, body, request, "reconcile")

    @api.post("/bookings/{identifier}/assignments")
    def assign(identifier: UUID, body: Assignment, request: Request) -> Receipt:
        return action(identifier, body, request, "assign")

    @api.post("/bookings/{identifier}/milestones")
    def milestone(identifier: UUID, body: Departure | Ticket, request: Request) -> Receipt:
        return action(identifier, body, request, "milestone")

    @api.post("/deliveries/{identifier}/responses")
    def accept(identifier: UUID, body: Acceptance, request: Request) -> Receipt:
        return action(identifier, body, request, "respond")
