"""Local bilateral consent and immutable, site-specific private commercial records."""

import hmac
import json
from datetime import date, datetime
from typing import Literal
from uuid import UUID, uuid4

from fastapi import HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy import text

from app.domain.terms import Terms, Trial, restriction, trial_reason
from app.identity import Input, Receipt, actor, audit, command, digest
from app.register import assess


class Partner(Input):
    name: str = Field(min_length=1, max_length=80)
    mobile: str = Field(pattern="^000000000[0-9]{2}$")
    confirmed: Literal[True]


class Invitation(Partner):
    sites: list[str] = Field(max_length=12)


class Respond(Input):
    proof: str = Field(pattern="^[a-f0-9]{64}$")
    choice: Literal["accept", "decline"]
    sites: list[str] = Field(max_length=12)
    confirmed: Literal[True]


class Consent(Input):
    confirmed: Literal[True]


class Signature(Consent):
    fingerprint: str = Field(pattern="^[0-9a-f]{64}$")


class HistoryInput(Partner):
    reference: str = Field(pattern="^DEMO-[0-9]{1,8}$")
    amount_kobo: int = Field(ge=1, le=100000000000)
    due_on: str


class Share(Consent):
    items: list[str] = Field(min_length=1, max_length=12)


class Answer(Consent):
    response: Literal["confirmed", "disputed"]


class SiteLabel(BaseModel):
    id: UUID
    label: str
    covered: bool


class Signing(BaseModel):
    party: str
    name: str
    authority: str
    signed_at: datetime


class Document(BaseModel):
    id: UUID
    revision: int
    terms: Terms
    fingerprint: str
    signatures: list[Signing]
    status: str
    reason: str | None
    can_sign: bool
    can_hold: bool
    created_at: datetime
    author: str
    review_soon: bool


class Item(BaseModel):
    id: UUID
    reference: str
    amount_kobo: int
    due_on: date
    version: int
    response: str | None
    buyer: str
    relationship_id: UUID | None


class Link(BaseModel):
    source: str
    directions: list[str]
    supplier_review: bool
    id: UUID
    version: int
    buyer: str
    supplier: str
    state: str
    outgoing: bool
    expires_at: datetime
    accepted_at: datetime | None
    proof: str | None
    sites: list[SiteLabel]
    documents: list[Document]


class Ledger(BaseModel):
    links: list[Link]
    items: list[Item]
    authority: str
    today: date


class Result(BaseModel):
    message: str
    live: Literal[False] = False
    matching_fee_kobo: Literal[0] = 0


def run(conn, sql, **values):
    return conn.execute(text(sql), values)


def fail(detail="Record unavailable.", status=404):
    raise HTTPException(status, detail)


def conflict(detail):
    fail(detail, 409)


def today(conn):
    return run(conn, "SELECT (now() AT TIME ZONE 'Africa/Lagos')::date").scalar_one()


def authority(conn, a):
    if (a["kind"], a["role"]) not in {
        ("buyer", "admin"),
        ("household", "household"),
        ("supplier", "dispatcher"),
    }:
        return None
    return run(
        conn, "SELECT authority FROM signing_authorities WHERE member_id=:id", id=a["member"]
    ).scalar()


def principal(conn, request):
    a = actor(conn, request)
    if not authority(conn, a):
        fail("Only an authorised representative can access private records.", 403)
    return a


def target(conn, a, body):
    contact = run(
        conn,
        """SELECT m.id,m.organisation_id AS org,o.kind
        FROM signing_authorities sa JOIN memberships m ON m.id=sa.member_id
        JOIN users u ON u.id=m.user_id JOIN organisations o ON o.id=m.organisation_id
        WHERE m.revoked_at IS NULL AND NOT m.invited AND u.mobile=:mobile AND o.name=:name
        AND ((o.kind='buyer' AND m.role='admin') OR (o.kind='household' AND m.role='household')
          OR (o.kind='supplier' AND m.role='dispatcher'))""",
        mobile=body.mobile,
        name=body.name,
    ).first()
    if not contact or (a["kind"] == "supplier") == (contact.kind == "supplier"):
        fail("Check the fictional business name and authorised number.", 422)
    return contact


def members(conn, r):
    return run(
        conn,
        """SELECT count(*)=2 FROM memberships m JOIN signing_authorities s
        ON m.id=s.member_id WHERE m.id IN (:sender,:recipient) AND m.revoked_at IS NULL
        AND NOT m.invited AND m.organisation_id IN (:buyer,:supplier)""",
        **r,
    ).scalar()


def areas(conn, supplier):
    return {area.zone_id for area in assess(conn, supplier) if not area.reason}


def allowed(conn, a):
    return {
        str(row.id)
        for row in run(
            conn,
            """SELECT site_id AS id FROM permitted_grants
              WHERE member_id=:id AND organisation_id=:org""",
            id=a["member"],
            org=a["org"],
        )
    }


def set_scope(conn, a, selected, identifier):
    if not selected or len(set(selected)) != len(selected) or not set(selected) <= allowed(conn, a):
        fail("Choose only assigned sites.", 403)
    for site in selected:
        run(
            conn,
            """INSERT INTO relationship_sites(relationship_id,buyer,site_id)
           VALUES (:id,:buyer,:site)""",
            id=identifier,
            buyer=a["org"],
            site=site,
        )


def scope(conn, r):
    return run(
        conn,
        """SELECT s.id,s.zone_id,z.neighbourhood AS label
        FROM relationship_sites rs JOIN sites s ON (rs.buyer,rs.site_id)=(s.organisation_id,s.id)
        JOIN service_zones z ON z.id=s.zone_id WHERE rs.relationship_id=:id ORDER BY s.id""",
        id=r["id"],
    ).all()


def permitted(conn, a, r):
    return a["member"] in (r["sender"], r["recipient"]) and (
        a["org"] == r["supplier"] or {str(s.id) for s in scope(conn, r)} <= allowed(conn, a)
    )


def instant(conn):
    return run(conn, "SELECT clock_timestamp()").scalar_one()


LINK_SQL = """SELECT r.*,b.name AS buyer_name,s.name AS supplier_name,
    o.nonce,o.contact_digest,o.expires_at,o.token_hash,o.expires_at<=:instant AS expired
    FROM relationships r JOIN organisations b ON b.id=r.buyer JOIN organisations s ON s.id=r.supplier
    CROSS JOIN LATERAL (SELECT * FROM invitation_outbox x WHERE x.relationship_id=r.id
        ORDER BY revision DESC LIMIT 1) o
    WHERE :org IN (r.buyer,r.supplier)"""


def lookup(conn, a, identifier):
    r = (
        run(
            conn,
            LINK_SQL + " AND r.id=:id FOR UPDATE OF r",
            org=a["org"],
            id=identifier,
            instant=instant(conn),
        )
        .mappings()
        .first()
    )
    if not r or not permitted(conn, a, r):
        fail()
    return r


def active(conn, r, site=None):
    valid = areas(conn, r["supplier"])
    return members(conn, r) and any(
        s.zone_id in valid and (site is None or str(s.id) == site) for s in scope(conn, r)
    )


def ensure(conn, r, site=None):
    if r["state"] != "connected" or not active(conn, r, site):
        conflict("Records only. Check consent, site coverage and supplier credentials.")


def outgoing_buyer(conn, r):
    return (
        run(conn, "SELECT organisation_id FROM memberships WHERE id=:id", id=r["sender"]).scalar()
        == r["buyer"]
    )


def record_origin(conn, buyer, supplier, source):
    row = run(
        conn,
        """INSERT INTO pair_origins AS o(buyer,supplier,source) VALUES (:b,:s,:origin)
        ON CONFLICT (buyer,supplier) DO UPDATE SET disputed=o.disputed OR
          (o.source<>excluded.source AND NOT EXISTS (
             SELECT 1 FROM origin_reviews d WHERE d.referral=o.referral))
        RETURNING source,disputed""",
        b=buyer,
        s=supplier,
        origin=source,
    ).one()
    return row.disputed


def bump(conn, r, state=None, accept=False):
    if state == "connected" and record_origin(conn, r["buyer"], r["supplier"], "existing"):
        audit(conn, r["sender"], "origin.review_required", r["id"])
    run(
        conn,
        """UPDATE relationships SET state=:state,version=version+1,
        accepted_at=CASE WHEN :accept THEN now() ELSE accepted_at END WHERE id=:id""",
        id=r["id"],
        state=state or r["state"],
        accept=accept,
    )


def token(secret, nonce):
    return hmac.digest(secret.encode(), f"invitation/{nonce}".encode(), "sha256").hex()


def outbox(conn, secret, identifier, revision, contact):
    nonce = uuid4()
    run(
        conn,
        """INSERT INTO invitation_outbox
        (relationship_id,revision,contact_digest,nonce,token_hash,expires_at)
        VALUES (:id,:revision,:contact,:nonce,:proof,now()+interval '7 days')""",
        id=identifier,
        revision=revision,
        contact=contact,
        nonce=nonce,
        proof=digest(token(secret, nonce)),
    )


def versions(conn, r, eligible):
    rows = run(
        conn,
        """SELECT v.*,u.display_name AS author,h.reason AS hold
        FROM term_versions v JOIN memberships m ON m.id=v.created_by JOIN users u ON u.id=m.user_id
        LEFT JOIN term_holds h ON h.document_id=v.id
        WHERE v.relationship_id=:id ORDER BY v.revision DESC,v.id""",
        id=r["id"],
    ).mappings()
    day = today(conn)
    latest = set()
    effective = set()
    documents = []
    for row in rows:
        t = Terms.model_validate(row["terms"])
        signs = [
            Signing(**s)
            for s in run(
                conn,
                """SELECT o.name AS party,u.display_name AS name,
            x.authority,x.signed_at FROM term_signatures x JOIN organisations o ON x.party=o.id
            JOIN memberships m ON m.id=x.signer JOIN users u ON u.id=m.user_id
            WHERE x.document_id=:id ORDER BY x.signed_at,x.party""",
                id=row["id"],
            ).mappings()
        ]
        signed = len(signs) == 2
        current = t.site not in latest
        reason = restriction(t, day)
        status = "active"
        if t.site in effective or (not signed and not current):
            status = "superseded"
        elif not signed:
            status = "pending" if signs else "draft"
        elif row["hold"]:
            status = "suspended"
            reason = "Disputed terms. Review the dispute route and agree a replacement."
        elif not t.indefinite and date.fromisoformat(t.end) <= day:
            status = "expired"
        elif t.site not in eligible or reason:
            status = "records only"
            reason = reason or "Private access or supplier coverage is no longer active."
        if signed and date.fromisoformat(t.start) <= day:
            effective.add(t.site)
        latest.add(t.site)
        documents.append(
            Document(
                id=row["id"],
                revision=row["revision"],
                terms=t,
                fingerprint=row["fingerprint"],
                signatures=signs,
                status=status,
                reason=reason,
                can_sign=current and not signed and t.site in eligible,
                can_hold=signed
                and status not in ("superseded", "expired", "suspended")
                and not row["hold"],
                created_at=row["created_at"],
                author=row["author"],
                review_soon=0 <= (date.fromisoformat(t.end) - day).days <= 30,
            )
        )
    return documents


def board(conn, a, secret):
    links = []
    for r in run(
        conn, LINK_SQL + " ORDER BY r.created_at DESC,r.id", org=a["org"], instant=instant(conn)
    ).mappings():
        if not permitted(conn, a, r):
            continue
        state = r["state"]
        outgoing = r["sender"] == a["member"]
        proof = None
        if state == "invited":
            if r["expired"]:
                state = "expired"
            elif not outgoing:
                proof = token(secret, r["nonce"])
        public = state in ("connected", "disconnected")
        valid = areas(conn, r["supplier"]) if public else set()
        labels = [
            SiteLabel(id=s.id, label=s.label, covered=s.zone_id in valid) for s in scope(conn, r)
        ]
        eligible = (
            {str(s.id) for s in labels if s.covered}
            if state == "connected" and members(conn, r)
            else set()
        )
        origin = (
            run(
                conn,
                """SELECT o.disputed,coalesce(d.decision,o.source) AS source
                   FROM pair_origins o LEFT JOIN origin_reviews d USING(referral)
                   WHERE buyer=:b AND supplier=:s""",
                b=r["buyer"],
                s=r["supplier"],
            )
            .mappings()
            .first()
        )
        directions = (
            run(
                conn,
                "SELECT direction FROM link_sources WHERE link=:link ORDER BY recorded",
                link=r["id"],
            )
            .scalars()
            .all()
        )
        supplier_sender = not outgoing_buyer(conn, r)
        links.append(
            Link(
                source=(
                    "Origin disputed · human review · free participation"
                    if origin and origin["disputed"]
                    else origin["source"]
                    if origin
                    else "Pending verification"
                ),
                directions=directions,
                supplier_review=state == "checking" and supplier_sender,
                id=r["id"],
                version=r["version"],
                state=state,
                outgoing=outgoing,
                buyer=r["buyer_name"],
                supplier=r["supplier_name"],
                expires_at=r["expires_at"],
                accepted_at=r["accepted_at"],
                proof=proof,
                sites=labels,
                documents=versions(conn, r, eligible) if public else [],
            )
        )
    visible = {link.id for link in links if link.state in ("connected", "disconnected")}
    items = [
        Item(**i)
        for i in run(
            conn,
            """SELECT h.id,h.reference,h.amount_kobo,h.version,
        h.due_on,h.response,h.relationship_id,b.name AS buyer FROM historical_items h
        JOIN organisations b ON h.buyer=b.id WHERE h.supplier=:org OR
        (h.buyer=:org AND h.relationship_id IS NOT NULL) ORDER BY h.created_at,h.id""",
            org=a["org"],
        ).mappings()
        if i["relationship_id"] in visible or (a["kind"] == "supplier" and not i["relationship_id"])
    ]
    return Ledger(links=links, items=items, authority=authority(conn, a), today=today(conn))


def document_link(conn, a, identifier):
    link = run(
        conn, "SELECT relationship_id FROM term_versions WHERE id=:id", id=identifier
    ).scalar()
    if not link:
        fail()
    r = lookup(conn, a, link)
    if r["state"] not in ("connected", "disconnected"):
        fail()
    return r


class OriginCase(BaseModel):
    id: UUID
    first_source: str
    version: int
    recorded: datetime
    directions: list[str]


class OriginReview(Input):
    decision: Literal["marketplace", "existing"]
    evidence: str = Field(pattern=r"^DEMO-[A-Z0-9]{4,20}$")
    rationale: Literal["first introduction verified", "prior agreement verified"]
    confirmed: Literal[True]


def reviewer(conn, request):
    a = actor(conn, request)
    if a["kind"] != "operations" or a["role"] != "reviewer":
        fail()
    return a


def relationships(api, engine, secret):
    @api.get("/origin-reviews")
    def referrals(request: Request) -> list[OriginCase]:
        with engine.begin() as conn:
            reviewer(conn, request)
            return [
                OriginCase(**row)
                for row in run(
                    conn,
                    """
                SELECT o.referral AS id, o.source AS first_source, o.recorded, 1 AS version,
                  ARRAY(SELECT DISTINCT s.direction FROM link_sources s
                     JOIN relationships r ON r.id=s.link
                     WHERE r.buyer=o.buyer AND r.supplier=o.supplier ORDER BY s.direction) directions
                FROM pair_origins o WHERE disputed ORDER BY recorded,referral
                """,
                ).mappings()
            ]

    @api.post("/origin-reviews/{identifier}")
    def decide_origin(identifier: UUID, body: OriginReview, request: Request) -> Receipt:
        with engine.begin() as conn:
            a = reviewer(conn, request)
            item = run(
                conn,
                """SELECT disputed FROM pair_origins
                       WHERE referral=:id FOR UPDATE""",
                id=identifier,
            ).first()
            if not item:
                fail()

            def apply():
                if not item.disputed:
                    conflict("This review is closed.")
                if (body.decision == "existing") != (body.rationale == "prior agreement verified"):
                    conflict("Check the evidence and the selected origin.")
                run(
                    conn,
                    """INSERT INTO origin_reviews VALUES
                    (:id,:member,clock_timestamp(),:decision,:proof,:reason)""",
                    id=identifier,
                    member=a["member"],
                    decision=body.decision,
                    proof=body.evidence,
                    reason=body.rationale,
                )
                run(
                    conn, "UPDATE pair_origins SET disputed=false WHERE referral=:id", id=identifier
                )

            return command(
                conn,
                request,
                a,
                "origin.decision",
                identifier,
                1 if item.disputed else 2,
                body,
                apply,
            )

    @api.get("/relationships")
    def private_records(request: Request) -> Ledger:
        with engine.begin() as conn:
            return board(conn, principal(conn, request), secret)

    @api.post("/invitations", status_code=201)
    def invite(request: Request, body: Invitation) -> Receipt:
        with engine.begin() as conn:
            a = principal(conn, request)
            other = target(conn, a, body)
            supplier_first = a["kind"] == "supplier"
            buyer, supplier = (other.org, a["org"]) if supplier_first else (a["org"], other.org)

            def apply():
                if supplier_first and (body.sites or not areas(conn, supplier)):
                    fail(
                        "Only verified suppliers may invite. The buyer chooses its own sites.", 403
                    )
                run(
                    conn,
                    "SELECT pg_advisory_xact_lock(hashtextextended(:pair,0))",
                    pair=f"{buyer}:{supplier}",
                )
                run(
                    conn,
                    """UPDATE relationships r SET state='expired',version=version+1
                    WHERE buyer=:buyer AND supplier=:supplier AND state='invited'
                    AND (SELECT expires_at FROM invitation_outbox x WHERE x.relationship_id=r.id
                    ORDER BY revision DESC LIMIT 1)<=clock_timestamp()""",
                    buyer=buyer,
                    supplier=supplier,
                )
                pending = (
                    run(
                        conn,
                        """SELECT * FROM relationships WHERE buyer=:buyer AND supplier=:supplier
                    AND state IN ('invited','checking','connected') FOR UPDATE""",
                        buyer=buyer,
                        supplier=supplier,
                    )
                    .mappings()
                    .first()
                )
                identifier = pending["id"] if pending else uuid4()

                def source():
                    if not run(
                        conn,
                        """INSERT INTO link_sources(link,actor,direction,purpose,proof,sites)
                        VALUES(:link,:member,:direction,'Private diesel records only',:proof,CAST(:sites AS jsonb))
                        ON CONFLICT DO NOTHING RETURNING link""",
                        link=identifier,
                        member=a["member"],
                        direction="supplier" if supplier_first else "buyer",
                        proof=hmac.digest(secret.encode(), body.mobile.encode(), "sha256").hex(),
                        sites=json.dumps(body.sites),
                    ).scalar():
                        conflict("Review the existing invitation.")

                if pending:
                    if (
                        pending["state"] != "invited"
                        or pending["sender"] != other.id
                        or pending["recipient"] != a["member"]
                        or not supplier_first
                        and (not body.sites or not set(body.sites) <= allowed(conn, a))
                    ):
                        conflict("An invitation or connection already exists. Review it first.")
                    source()
                    audit(conn, a["member"], "invite.crossed", identifier)
                    return
                run(
                    conn,
                    """INSERT INTO relationships(id,buyer,supplier,sender,recipient,state)
                    VALUES (:id,:buyer,:supplier,:sender,:recipient,'invited')""",
                    id=identifier,
                    buyer=buyer,
                    supplier=supplier,
                    sender=a["member"],
                    recipient=other.id,
                )
                source()
                if not supplier_first:
                    set_scope(conn, a, body.sites, identifier)
                outbox(
                    conn,
                    secret,
                    identifier,
                    1,
                    hmac.digest(secret.encode(), body.mobile.encode(), "sha256").hex(),
                )
                audit(conn, a["member"], "outbox.issued", identifier)

            return command(conn, request, a, "invite", other.id, 0, body, apply)

    @api.post("/invitations/{identifier}/{action}")
    def respond(
        identifier: UUID,
        action: Literal["respond", "resend", "revoke"],
        body: Respond | Consent,
        request: Request,
    ) -> Receipt:
        with engine.begin() as conn:
            a = principal(conn, request)
            r = lookup(conn, a, identifier)
            outgoing = r["sender"] == a["member"]
            if (action == "respond") != isinstance(body, Respond) or outgoing == (
                action == "respond"
            ):
                fail("Only the intended party can perform this action.", 403)

            def apply():
                if r["state"] != "invited" or r["expired"]:
                    conflict("This invitation is no longer valid. Request a fresh invitation.")
                if action == "revoke":
                    bump(conn, r, "revoked")
                elif action == "resend":
                    if not members(conn, r) or (
                        a["kind"] == "supplier" and not areas(conn, r["supplier"])
                    ):
                        fail("Renew verification before resending.", 403)
                    outbox(conn, secret, identifier, r["version"] + 1, r["contact_digest"])
                    bump(conn, r)
                else:
                    mobile = run(
                        conn,
                        """SELECT u.mobile FROM users u JOIN memberships m ON u.id=m.user_id
                        WHERE m.id=:id""",
                        id=a["member"],
                    ).scalar_one()
                    if not hmac.compare_digest(
                        digest(body.proof), r["token_hash"]
                    ) or not hmac.compare_digest(
                        hmac.digest(secret.encode(), mobile.encode(), "sha256").hex(),
                        r["contact_digest"],
                    ):
                        fail("This invitation was replaced or is invalid.", 403)
                    if body.choice == "decline":
                        bump(conn, r, "declined")
                        return
                    if a["kind"] != "supplier":
                        set_scope(conn, a, body.sites, identifier)
                    elif body.sites:
                        fail("Only the buyer selects sites.", 403)
                    bump(
                        conn,
                        r,
                        "connected" if a["kind"] == "supplier" and active(conn, r) else "checking",
                        True,
                    )

            return command(
                conn,
                request,
                a,
                "invite." + getattr(body, "choice", action),
                identifier,
                r["version"],
                body,
                apply,
            )

    @api.post("/agreements/{identifier}/versions", status_code=201)
    def proposal(identifier: UUID, request: Request, body: Terms) -> Receipt:
        with engine.begin() as conn:
            a = principal(conn, request)
            r = lookup(conn, a, identifier)

            def apply():
                ensure(conn, r, body.site)
                previous = run(
                    conn,
                    """SELECT coalesce(max(revision),0) FROM term_versions
                    WHERE relationship_id=:id AND site_id=:site""",
                    id=identifier,
                    site=body.site,
                ).scalar_one()
                doc = uuid4()
                contents = json.dumps(body.model_dump(), sort_keys=True, separators=(",", ":"))
                fingerprint = digest(
                    f"AGO/{r['buyer']}/{r['supplier']}/{doc}/{previous + 1}/{contents}"
                )
                run(
                    conn,
                    """INSERT INTO term_versions(id,relationship_id,site_id,revision,
                    created_by,terms,fingerprint) VALUES (:doc,:link,:site,:revision,:member,
                    CAST(:terms AS jsonb),:fingerprint)""",
                    doc=doc,
                    link=identifier,
                    site=body.site,
                    revision=previous + 1,
                    member=a["member"],
                    terms=contents,
                    fingerprint=fingerprint,
                )
                bump(conn, r)
                audit(conn, a["member"], "agreement.created", doc)

            return command(
                conn, request, a, "agreement.propose", identifier, r["version"], body, apply
            )

    @api.post("/agreements/{identifier}/acceptances")
    def sign(identifier: UUID, request: Request, body: Signature) -> Receipt:
        with engine.begin() as conn:
            a = principal(conn, request)
            r = document_link(conn, a, identifier)

            def apply():
                doc = (
                    run(
                        conn,
                        """SELECT v.* FROM term_versions v WHERE v.id=:id
                    AND NOT EXISTS (SELECT 1 FROM term_versions n WHERE n.relationship_id=v.relationship_id
                     AND n.site_id=v.site_id AND n.revision>v.revision)""",
                        id=identifier,
                    )
                    .mappings()
                    .first()
                )
                if not doc or not hmac.compare_digest(doc["fingerprint"], body.fingerprint):
                    conflict("Review the latest version and fingerprint before signing.")
                ensure(conn, r, str(doc["site_id"]))
                if run(
                    conn,
                    "SELECT 1 FROM term_signatures WHERE document_id=:id AND party=:org",
                    id=identifier,
                    org=a["org"],
                ).first():
                    conflict("Your party already signed this version.")
                run(
                    conn,
                    """INSERT INTO term_signatures(document_id,fingerprint,party,signer,authority)
                    VALUES (:id,:proof,:org,:member,:authority)""",
                    id=identifier,
                    proof=body.fingerprint,
                    org=a["org"],
                    member=a["member"],
                    authority=authority(conn, a),
                )
                bump(conn, r)

            return command(
                conn, request, a, "agreement.sign", identifier, r["version"], body, apply
            )

    @api.post("/agreements/{identifier}/hold")
    def hold(identifier: UUID, request: Request, body: Consent) -> Receipt:
        with engine.begin() as conn:
            a = principal(conn, request)
            r = document_link(conn, a, identifier)

            def apply():
                if not any(d.id == identifier and d.can_hold for d in versions(conn, r, set())):
                    conflict("This version cannot be suspended.")
                run(
                    conn,
                    """INSERT INTO term_holds(document_id,recorded_by,reason)
                   VALUES (:id,:member,'disputed')""",
                    id=identifier,
                    member=a["member"],
                )
                bump(conn, r)

            return command(
                conn, request, a, "agreement.dispute", identifier, r["version"], body, apply
            )

    @api.post("/history", status_code=201)
    def save(request: Request, body: HistoryInput) -> Receipt:
        with engine.begin() as conn:
            a = principal(conn, request)
            if a["kind"] != "supplier":
                fail("Only a supplier can record its prior invoice.", 403)
            buyer = target(conn, a, body)

            def apply():
                try:
                    due = date.fromisoformat(body.due_on)
                except ValueError:
                    fail("Check the due date.", 422)
                from app.finance import reference_lock

                reference_lock(conn, body.reference)
                if run(
                    conn,
                    "SELECT 1 FROM bills WHERE supplier=:seller AND reference=:ref",
                    seller=a["org"],
                    ref=body.reference,
                ).scalar():
                    conflict("Invoice already exists in reconciliation.")
                if not run(
                    conn,
                    """INSERT INTO historical_items
                  (id,buyer,supplier,reference,amount_kobo,due_on,created_by)
                  VALUES (:id,:buyer,:supplier,:ref,:amount,:due,:member)
                  ON CONFLICT DO NOTHING RETURNING id""",
                    id=uuid4(),
                    buyer=buyer.org,
                    supplier=a["org"],
                    ref=body.reference,
                    amount=body.amount_kobo,
                    due=due,
                    member=a["member"],
                ).scalar():
                    conflict("A record already has this reference.")

            return command(conn, request, a, "history.save", buyer.org, 0, body, apply)

    @api.post("/links/{identifier}/share")
    def share(identifier: UUID, request: Request, body: Share) -> Receipt:
        with engine.begin() as conn:
            a = principal(conn, request)
            r = lookup(conn, a, identifier)
            if a["org"] != r["supplier"]:
                fail("Only the supplier may share prior items.", 403)

            def apply():
                ensure(conn, r)
                for item in sorted(body.items):
                    try:
                        key = UUID(item)
                    except ValueError:
                        fail()
                    if not run(
                        conn,
                        """UPDATE historical_items SET relationship_id=:id,version=version+1
                        WHERE id=:item AND buyer=:buyer AND supplier=:supplier AND relationship_id IS NULL
                        RETURNING id""",
                        id=identifier,
                        item=key,
                        buyer=r["buyer"],
                        supplier=a["org"],
                    ).scalar():
                        fail()
                    audit(conn, a["member"], "item.shared", key)
                bump(conn, r)

            return command(conn, request, a, "history.share", identifier, r["version"], body, apply)

    @api.post("/history/{identifier}/respond")
    def resolve(identifier: UUID, request: Request, body: Answer) -> Receipt:
        with engine.begin() as conn:
            a = principal(conn, request)
            item = run(
                conn,
                """SELECT relationship_id,version,response FROM historical_items
                WHERE id=:id AND buyer=:org AND relationship_id IS NOT NULL FOR UPDATE""",
                id=identifier,
                org=a["org"],
            ).first()
            if not item:
                fail()
            lookup(conn, a, item.relationship_id)

            def apply():
                if item.response:
                    conflict("An item can only be reviewed once.")
                run(
                    conn,
                    """UPDATE historical_items SET response=:response,responded_by=:member,
                    responded_at=now(),version=version+1 WHERE id=:id""",
                    response=body.response,
                    member=a["member"],
                    id=identifier,
                )

            return command(
                conn, request, a, "history." + body.response, identifier, item.version, body, apply
            )

    @api.post("/links/{identifier}/check-terms")
    def check(identifier: UUID, request: Request, body: Trial) -> Result:
        with engine.begin() as conn:
            a = principal(conn, request)
            r = lookup(conn, a, identifier)
            if a["org"] != r["buyer"]:
                fail("Only the buyer can check a proposed purchasing mode.", 403)
            ensure(conn, r, body.site)
            day = today(conn)
            signed = []
            for link in run(
                conn,
                """SELECT id,supplier FROM relationships
                WHERE buyer=:org AND accepted_at IS NOT NULL""",
                org=a["org"],
            ).mappings():
                current = next(
                    (
                        d
                        for d in versions(conn, link, {body.site})
                        if d.terms.site == body.site
                        and len(d.signatures) == 2
                        and d.status != "superseded"
                        and date.fromisoformat(d.terms.start) <= day
                    ),
                    None,
                )
                if current and current.status != "expired":
                    signed.append((link, current))
            selected = next((d for link, d in signed if link["id"] == identifier), None)
            if any(
                link["id"] != identifier
                and (
                    d.terms.exclusive
                    or link["supplier"] == r["supplier"]
                    or (selected and selected.terms.exclusive)
                )
                for link, d in signed
            ):
                reason = "Overlapping commitments. Resolve the site conflict before proceeding."
            elif not selected:
                reason = "No current, mutually signed terms for this site. Review and confirm the same version."
            else:
                reason = (
                    selected.reason
                    if selected.status == "suspended"
                    else trial_reason(selected.terms, day, body)
                )
            if not reason:
                return Result(
                    message="Commercial terms allow this rehearsal. Matching fee ₦0. No request was sent."
                )
            audit(conn, a["member"], "terms.denied", identifier)
        fail(reason, 403)

    @api.post("/links/{identifier}/export")
    def export(identifier: UUID, body: Consent, request: Request) -> Link:
        with engine.begin() as conn:
            a = principal(conn, request)
            r = lookup(conn, a, identifier)
            if r["state"] not in ("connected", "disconnected"):
                fail()
            if request.headers.get("if-match") != str(r["version"]):
                fail("Refresh the record before exporting.", 412)
            record = next(x for x in board(conn, a, secret).links if x.id == identifier)
            audit(conn, a["member"], "history.export", identifier)
            return record

    @api.post("/links/{identifier}/{action}")
    def manage(
        identifier: UUID, action: Literal["disconnect", "recheck"], body: Consent, request: Request
    ) -> Receipt:
        with engine.begin() as conn:
            a = principal(conn, request)
            r = lookup(conn, a, identifier)

            def apply():
                if r["state"] not in ("connected", "checking"):
                    conflict("This relationship has ended.")
                if action == "disconnect":
                    run(
                        conn,
                        """UPDATE preferences p SET supplier=NULL,version=version+1
                        FROM relationship_sites rs WHERE rs.relationship_id=:link AND p.site=rs.site_id
                        AND p.supplier=:org""",
                        link=identifier,
                        org=r["supplier"],
                    )
                    bump(conn, r, "disconnected")
                elif r["state"] == "checking" and active(conn, r):
                    if a["org"] != r["supplier"] and not outgoing_buyer(conn, r):
                        fail("The supplier must confirm the selected sites.", 403)
                    bump(conn, r, "connected")
                else:
                    conflict("Check supplier credentials and service areas before connecting.")

            return command(
                conn, request, a, "link." + action, identifier, r["version"], body, apply
            )
