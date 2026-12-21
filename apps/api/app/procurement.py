"""Server-authorised diesel discovery and bidding, with separate booking authorisation."""

import hmac
import json
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from uuid import UUID, uuid4

from fastapi import Request
from pydantic import BaseModel, Field

from app.domain.procurement import (
    WAT,
    Bid,
    Offer,
    Plan,
    Publish,
    Strict,
    instant,
    rank,
    reason,
    thin_supply,
)
from app.domain.terms import restriction
from app.identity import Receipt, actor, audit, command, digest, require
from app.register import assess
from app.relationships import Consent, conflict, fail, members, run, versions


def clock():
    return datetime.now(timezone.utc)


class Candidate(BaseModel):
    supplier: UUID
    name: str
    existing: bool
    preferred: bool
    delivery_kobo: int
    minimum_l: int
    capacity_l: int
    metres: int
    lead_minutes: int
    agreement: int | None
    fixed_kobo: int | None
    preferred_match: bool


class Shortlist(BaseModel):
    review: str
    options: list[Candidate]
    messages: list[str]


class Preference(Strict):
    site: str
    supplier: str | None


class Preview(Strict):
    offer: str
    revision: int = Field(ge=1)
    request_version: int = Field(ge=1)


class Opening(Consent):
    independent: bool
    exception: str = Field("", max_length=120, pattern=r"^[A-Za-z0-9 ._-]*$")


class Approval(BaseModel):
    centre: str
    asset: str
    agreement: int | None
    recipient: str
    previous_kobo: int | None
    review_token: str | None = None
    valid_until: datetime | None = None
    offer: Offer
    origin: str
    live: bool = False
    matching_fee_kobo: int = 0


class QuoteComparison(BaseModel):
    sealed: bool = False
    offers: list[Offer]
    best: UUID | None
    saving_kobo: int | None
    thin: bool
    waiting: list[str]
    declined: list[str]


class Purchase(BaseModel):
    replacement: bool
    id: UUID
    version: int
    plan: Plan
    comparison: QuoteComparison | None


class Dispatch(BaseModel):
    round_id: UUID
    neighbourhood: str
    litres: int
    access: str
    earliest: str
    deadline: str
    replies_by: str
    version: int
    reason: str | None
    delivery_kobo: int | None
    fixed_kobo: int | None
    offer: Offer | None


class Desk(BaseModel):
    private_default: bool = False
    sealed: bool = False
    site: UUID | None
    requests: list[Purchase]
    inbox: list[Dispatch]
    preference_version: int
    preferred: UUID | None
    can_request: bool
    can_review: bool


def site_access(conn, a, site, write=False):
    if not site or str(a["site_id"]) != str(site) or a["kind"] not in ("buyer", "household"):
        fail()
    grant = run(
        conn,
        """SELECT role FROM permitted_grants WHERE organisation_id=:org AND site_id=:site
             AND member_id=:member""",
        org=a["org"],
        site=site,
        member=a["member"],
    ).scalar()
    if grant not in ("requester", "household", "approver") or (write and grant == "approver"):
        fail("This site role does not permit that action.", 403)
    return grant


def can_review(a, grant):
    return grant in ("approver", "household") or a["role"] == "admin"


def minute(t):
    local = t.astimezone(WAT)
    return local.hour * 60 + local.minute + local.second / 60


def context(conn, buyer, site, day, *, related=True):
    connected = set()
    terms = {}
    blocked = {}
    exclusive = set()
    links = run(
        conn,
        """SELECT r.* FROM relationships r JOIN relationship_sites s ON r.id=s.relationship_id
                WHERE r.buyer=:buyer AND s.site_id=:site AND r.accepted_at IS NOT NULL
                ORDER BY r.id FOR SHARE OF r""",
        buyer=buyer,
        site=site,
    ).mappings()
    for link in links:
        seller = link["supplier"]
        if link["state"] == "connected" and members(conn, link):
            connected.add(seller)
        history = [d for d in versions(conn, link, {str(site)}) if d.terms.site == str(site)]
        signed = next(
            (
                d
                for d in history
                if len(d.signatures) == 2 and date.fromisoformat(d.terms.start) <= day
            ),
            None,
        )
        if not signed:
            if link["state"] != "disconnected":
                blocked[seller] = "Both parties must sign compatible terms for this site."
            continue
        t = signed.terms
        if t.exclusive and (t.indefinite or day < date.fromisoformat(t.end)):
            exclusive.add(seller)
        if seller in terms:
            blocked[seller] = "Resolve overlapping agreements with both parties."
        terms[seller] = signed
        if signed.status == "suspended":
            blocked[seller] = "Agreement disputed. Review the dispute before requesting."
        elif link["state"] != "connected" or seller not in connected:
            blocked[seller] = "Disconnected agreement. Resolve the outstanding terms."
        elif why := restriction(t, day):
            blocked[seller] = why
    # Respect location-wide exclusivity without disclosing contracts or enabling
    # a sibling asset's supplier relationship in this scope.
    if related:
        siblings = run(
            conn,
            """
            WITH physical AS (
                SELECT s.id, coalesce(l.location,s.id) AS location
                FROM sites s LEFT JOIN asset_locations l ON l.scope=s.id
                WHERE s.organisation_id=:buyer)
            SELECT id FROM physical WHERE id<>:site AND location=(
                SELECT location FROM physical WHERE id=:site) ORDER BY id
            """,
            buyer=buyer,
            site=site,
        ).scalars()
        for sibling in siblings:
            exclusive.update(context(conn, buyer, sibling, day, related=False)[3])
    return connected, terms, blocked, exclusive


def record_gap(conn, a, plan, when, secret, reason):
    # One failed search per distinct plan, site and WAT day. No pin, customer,
    # price, recipient, raw plan or selected supplier in the observation table.
    def token(value):
        return hmac.digest(secret.encode(), ("coverage/v1/" + value).encode(), "sha256").hex()

    day = when.astimezone(WAT).date()
    sample = plan.model_dump_json(exclude={"recipient", "benchmark"})
    run(
        conn,
        """INSERT INTO coverage_samples(token,cohort,zone_id,day,segment,outcome)
        SELECT :token,:cohort,e.zone_id,:day,:segment,:reason FROM sites s
        JOIN simulation_zones e ON e.zone_id=s.zone_id WHERE s.id=:site AND s.organisation_id=:org
        ON CONFLICT DO NOTHING""",
        token=token(str(day) + "/" + sample),
        cohort=token(plan.site),
        day=day,
        segment=a["kind"],
        reason=reason,
        site=plan.site,
        org=a["org"],
    )


def shortlist(conn, buyer, plan, anchor, secret, gaps=None):
    """Also used for eligibility rechecks. Never project the whole result to a supplier."""
    run(conn, "SELECT pg_advisory_xact_lock_shared(281501)")
    failures = []
    site = UUID(plan.site)
    start, end = map(instant, (plan.earliest, plan.deadline))
    day = start.astimezone(WAT).date()
    connected, terms, blocked, exclusive = context(conn, buyer, site, day)
    pref = run(conn, "SELECT supplier FROM preferences WHERE site=:site", site=site).scalar()
    choices = []
    messages = []
    scopes = {}

    def finish():
        if gaps is not None and not choices:
            gaps.append(failures[0] if failures else "No eligible supplier")
        if not choices and not messages:
            messages.append(
                "No eligible coverage for this pin and access type. Check the site or access needs. No one was contacted."
            )
        choices.sort(key=lambda c: (not c.preferred_match, str(c.supplier)))
        payload = (
            plan.model_dump_json()
            + str(buyer)
            + str(pref)
            + json.dumps(sorted((str(k), v[0]) for k, v in scopes.items()))
        )
        signature = hmac.digest(secret.encode(), payload.encode(), "sha256").hex()
        return Shortlist(
            review=signature, options=choices, messages=list(dict.fromkeys(messages))
        ), scopes

    revisions = dict(
        run(conn, "SELECT zone_id,max(revision) FROM zone_history GROUP BY zone_id").all()
    )
    enabled, home_zone = run(
        conn,
        """SELECT coalesce(e.enabled,false) AND z.preview AND m.preview,z.id FROM sites s
        JOIN service_zones z ON z.id=s.zone_id JOIN markets m ON m.code=z.market
        LEFT JOIN simulation_zones e ON e.zone_id=z.id WHERE s.id=:site AND s.organisation_id=:buyer""",
        site=site,
        buyer=buyer,
    ).one()
    if not enabled:
        failures.append("Service paused or unmapped")
        messages.append("Service is paused or unmapped here. Choose another assigned site.")
    if plan.payment != "prepaid":
        failures.append("Payment terms")
        messages.append(
            "Credit is unavailable. Review payment requirements without changing existing terms."
        )
    if plan.budget_kobo and plan.budget_unit == "month":
        failures.append("Budget basis")
        messages.append(
            "Set a per-delivery limit before inviting suppliers. The monthly cap is not a delivery budget."
        )
    if exclusive and (len(exclusive) > 1 or plan.mode != "private"):
        failures.append("Agreement restrictions")
        messages.append(
            "Exclusive site. Only a private request to the contracted supplier is permitted."
        )
    if messages:
        return finish()

    matches = defaultdict(list)
    for row in run(
        conn,
        """SELECT l.*,o.name,p.compact_access,p.opt_in,d.eligible,d.verified,d.payment
            FROM delivery_lanes l JOIN discovery_profiles p USING(supplier)
            JOIN supplier_profiles sp ON sp.organisation_id=l.supplier
            JOIN demo_suppliers d ON d.code=sp.supplier JOIN organisations o ON o.id=l.supplier
            WHERE l.site=:site AND l.buyer=:buyer ORDER BY l.supplier,l.zone_id""",
        site=site,
        buyer=buyer,
    ).mappings():
        matches[row["supplier"]].append(row)
    unavailable = []
    for seller, lanes in matches.items():
        first = lanes[0]
        own = seller in connected
        if exclusive and seller not in exclusive:
            continue
        if plan.mode == "private" and not own:
            continue
        if not first["opt_in"] and (not own or plan.mode == "marketplace"):
            continue
        if seller in blocked:
            messages.append(blocked[seller])
            continue
        if not first["verified"] or not first["eligible"] or first["payment"] != plan.payment:
            continue
        if plan.access == "compact" and not first["compact_access"]:
            failures.append("Site access")
            continue
        doc = terms.get(seller)
        t = doc.terms if doc else None
        if t and plan.litres < t.minimum_l:
            failures.append("Volume")
            messages.append(f"Agreement minimum is {t.minimum_l:,} L. Check the quantity.")
            continue
        current = {
            (p.zone_id, p.revision) for p in assess(conn, seller, through=end) if not p.reason
        }
        valid = [
            r
            for r in lanes
            if (r["zone_id"], r["revision"]) in current
            and r["valid_from"] <= anchor
            and end < r["valid_to"]
            and r["min_l"] <= plan.litres <= r["capacity_l"]
            and max(start, anchor + timedelta(minutes=r["lead_minutes"])) <= end
            and r["opens"] <= minute(start)
            and minute(end) <= r["closes"]
        ]
        if not valid:
            permitted = [r for r in lanes if (r["zone_id"], r["revision"]) in current]
            if not permitted:
                failures.append("Eligibility")
                unavailable.append(
                    "No verified service here through the delivery deadline. Try a nearer date."
                )
            elif not any(r["min_l"] <= plan.litres <= r["capacity_l"] for r in permitted):
                failures.append("Volume")
                unavailable.append(
                    "The quantity falls outside available minimums or capacity. Review litres."
                )
            else:
                failures.append("Delivery window")
                unavailable.append("Check the delivery date, service hours and minimum lead time.")
            continue
        if len({r["delivery_kobo"] for r in valid}) > 1:
            failures.append("Price conflict")
            messages.append(
                "Overlapping delivery charges need clarification. The affected supplier is withheld."
            )
            continue
        lane = min(valid, key=lambda r: (r["lead_minutes"], r["metres"], str(r["zone_id"])))
        if t and t.delivery_kobo != lane["delivery_kobo"]:
            failures.append("Price conflict")
            messages.append(
                "The agreement and service area charges differ. Clarify the delivery fee."
            )
            continue
        choice = Candidate(
            supplier=seller,
            name=first["name"],
            existing=own,
            preferred=own and pref == seller,
            delivery_kobo=lane["delivery_kobo"],
            minimum_l=max(lane["min_l"], t.minimum_l if t else 1),
            capacity_l=lane["capacity_l"],
            metres=lane["metres"],
            lead_minutes=lane["lead_minutes"],
            agreement=doc.revision if doc else None,
            fixed_kobo=t.unit_kobo if t and t.pricing == "fixed" else None,
            preferred_match=(plan.preference == "nearby" and lane["metres"] <= 5000)
            or (
                plan.preference == "earliest"
                and anchor + timedelta(minutes=lane["lead_minutes"]) <= start
            ),
        )
        choices.append(choice)
        # A preference change must never rewrite a previously invited relationship.
        stamp = digest(
            choice.model_dump_json(exclude={"preferred"})
            + str(doc.id if doc else "")
            + str((lane["zone_id"], lane["revision"], lane["site_version"], lane["zone_version"]))
            + "".join(
                f"/{z}/{revisions[z]}" for z in (home_zone, lane["zone_id"]) if z in revisions
            )
        )
        scopes[seller] = (stamp, doc.id if doc else None, lane)
    if not choices:
        messages.extend(unavailable)
    if plan.mode == "private" and not choices:
        messages.append("No eligible private supplier. Check the agreement, coverage and quantity.")
    if plan.mode == "hybrid" and not any(c.existing for c in choices):
        messages.append(
            "Hybrid needs a connected supplier. Review the mode before contacting anyone."
        )
    return finish()


REQUEST = """SELECT p.*,r.id AS round_id,r.opened_at,coalesce(r.plan,p.plan) AS current_plan
    FROM procurement_requests p LEFT JOIN procurement_rounds r
      ON r.request_id=p.id AND r.revision=p.version"""


def current_request(conn, a, identifier, write=False):
    row = (
        run(
            conn,
            REQUEST + " WHERE p.id=:id AND p.buyer=:org AND p.site=:site FOR UPDATE OF p",
            id=identifier,
            org=a["org"],
            site=a["site_id"],
        )
        .mappings()
        .first()
    )
    if not row:
        fail()
    site_access(conn, a, row["site"], write)
    return row


def invite(conn, a, identifier):
    require(a, "supplier", "dispatcher")
    row = (
        run(
            conn,
            """SELECT p.buyer,p.site,r.id AS round_id,r.opened_at,r.plan AS current_plan,
          i.version,i.declined,i.scope_hash,i.existing,z.neighbourhood
        FROM bid_inbox i JOIN procurement_rounds r ON r.id=i.round_id
        JOIN procurement_requests p ON p.id=r.request_id AND p.version=r.revision
        JOIN sites s ON s.id=p.site JOIN service_zones z ON z.id=s.zone_id
        WHERE i.supplier=:org AND r.id=:id FOR UPDATE OF p,i""",
            org=a["org"],
            id=identifier,
        )
        .mappings()
        .first()
    )
    if not row:
        fail()
    return row


def scope_for(conn, row, seller, secret):
    plan = Plan.model_validate(row["current_plan"])
    result, scopes = shortlist(conn, row["buyer"], plan, row["opened_at"], secret)
    if seller not in scopes or scopes[seller][0] != row["scope_hash"]:
        return plan, None, None
    return plan, next(c for c in result.options if c.supplier == seller), scopes[seller][2]


def offer_for(conn, plan, identifier, seller, now, why=None):
    row = (
        run(
            conn,
            """SELECT q.id,q.supplier,q.revision,q.submitted_at,q.arrival,q.expires,q.unit_kobo,
        q.delivery_kobo,q.additional_kobo,o.name,i.existing,d.resolved,d.otif
        FROM bid_inbox i JOIN private_offers q ON q.round_id=i.round_id AND q.supplier=i.supplier
          AND q.revision=i.version
        JOIN organisations o ON o.id=i.supplier JOIN supplier_profiles p ON p.organisation_id=i.supplier
        JOIN demo_suppliers d ON d.code=p.supplier
        WHERE i.round_id=:id AND i.supplier=:seller AND NOT i.declined""",
            id=identifier,
            seller=seller,
        )
        .mappings()
        .first()
    )
    if not row:
        return None
    total = row["unit_kobo"] * plan.litres + row["delivery_kobo"] + row["additional_kobo"]
    return Offer(
        **row,
        total_kobo=total,
        delivered_unit_kobo=(total + plan.litres // 2) // plan.litres,
        reason=why or reason(plan, row["arrival"], row["expires"], total, now),
    )


def policy(conn, site):
    rule = run(conn, "SELECT * FROM site_controls WHERE site=:s", s=site).mappings().first()
    if not rule:
        fail("Missing site controls.", 403)
    return rule


def independent(conn, a, r):
    if a["kind"] == "household":
        return True
    maker = run(
        conn, "SELECT created_by FROM procurement_rounds WHERE id=:id", id=r["round_id"]
    ).scalar()
    return a["member"] not in (r["created_by"], maker)


def compare(conn, r, now, secret):
    if (
        policy(conn, r["site"])["sealed"]
        and not run(
            conn, "SELECT 1 FROM sealed_openings WHERE round_id=:id", id=r["round_id"]
        ).scalar()
    ):
        return QuoteComparison(
            sealed=True, offers=[], best=None, saving_kobo=None, thin=False, waiting=[], declined=[]
        )
    plan = Plan.model_validate(r["current_plan"])
    _, scopes = shortlist(conn, r["buyer"], plan, r["opened_at"], secret)
    offers = []
    waiting = []
    declined = []
    for i in run(
        conn,
        """SELECT i.*,o.name FROM bid_inbox i JOIN organisations o ON o.id=i.supplier
        WHERE i.round_id=:id ORDER BY i.supplier""",
        id=r["round_id"],
    ).mappings():
        if i["declined"]:
            declined.append(i["name"])
            continue
        seller = i["supplier"]
        why = None
        if seller not in scopes or scopes[seller][0] != i["scope_hash"]:
            why = "Coverage, verification or terms changed. Review a fresh round."
        offer = offer_for(conn, plan, r["round_id"], seller, now, why)
        if offer:
            offers.append(offer)
        else:
            waiting.append(i["name"] + (" · eligibility changed" if why else ""))
    ranked = rank(offers)
    saving = None
    if plan.benchmark and ranked:
        regular = [q for q in ranked if q.existing]
        if len(regular) == 1 and ranked[0].total_kobo < regular[0].total_kobo:
            saving = regular[0].total_kobo - ranked[0].total_kobo
    return QuoteComparison(
        offers=ranked + [o for o in offers if o.reason],
        best=ranked[0].id if ranked else None,
        saving_kobo=saving,
        thin=thin_supply(plan.mode, len(ranked), r["opened_at"], now),
        waiting=waiting,
        declined=declined,
    )


def validate_window(plan, now):
    if instant(plan.replies_by) <= now:
        fail("Choose a future reply deadline before delivery.", 422)


def procurement(api, engine, secret):
    from app.bookings import blocked, create_review, last_job, sweep

    @api.get("/procurement")
    def desk(request: Request) -> Desk:
        with engine.begin() as conn:
            a = actor(conn, request)
            now = clock()
            sweep(conn, now, a)
            result = Desk(
                site=a["site_id"],
                requests=[],
                inbox=[],
                preferred=None,
                preference_version=0,
                can_request=False,
                can_review=False,
            )
            if a["kind"] == "supplier":
                require(a, "supplier", "dispatcher")
                for identifier in run(
                    conn,
                    """SELECT i.round_id FROM bid_inbox i
                    JOIN procurement_rounds r ON r.id=i.round_id JOIN procurement_requests p
                    ON p.id=r.request_id AND p.version=r.revision WHERE i.supplier=:org
                    ORDER BY r.opened_at DESC,r.id LIMIT 25""",
                    org=a["org"],
                ).scalars():
                    row = invite(conn, a, identifier)
                    plan, choice, _ = scope_for(conn, row, a["org"], secret)
                    why = None
                    if row["declined"]:
                        why = "Declined or withdrawn."
                    elif not choice:
                        why = "Eligibility changed. New offers are unavailable."
                    elif now >= instant(plan.replies_by):
                        why = "Reply deadline passed."
                    result.inbox.append(
                        Dispatch(
                            round_id=identifier,
                            neighbourhood=row["neighbourhood"],
                            litres=plan.litres,
                            access=plan.access,
                            earliest=plan.earliest,
                            deadline=plan.deadline,
                            replies_by=plan.replies_by,
                            version=row["version"],
                            reason=why,
                            delivery_kobo=choice.delivery_kobo if choice else None,
                            fixed_kobo=choice.fixed_kobo if choice else None,
                            offer=offer_for(conn, plan, identifier, a["org"], now),
                        )
                    )
                return result

            grant = site_access(conn, a, a["site_id"])
            connected, _, blocked_sellers, _ = context(
                conn, a["org"], a["site_id"], now.astimezone(WAT).date()
            )
            result.private_default = bool(connected - set(blocked_sellers))
            result.sealed = policy(conn, a["site_id"])["sealed"]
            result.can_request = grant != "approver"
            result.can_review = can_review(a, grant)
            pref = run(
                conn, "SELECT supplier,version FROM preferences WHERE site=:site", site=a["site_id"]
            ).first()
            if pref:
                result.preferred = pref.supplier
                result.preference_version = pref.version
            for r in run(
                conn,
                REQUEST
                + """ WHERE p.site=:site AND p.buyer=:buyer
                ORDER BY p.created_at DESC,p.id LIMIT 25""",
                site=a["site_id"],
                buyer=a["org"],
            ).mappings():
                if blocked(conn, r["id"]):
                    continue
                result.requests.append(
                    Purchase(
                        replacement=bool(last_job(conn, r["id"])),
                        id=r["id"],
                        version=r["version"],
                        plan=r["current_plan"],
                        comparison=compare(conn, r, now, secret) if r["round_id"] else None,
                    )
                )
            return result

    @api.post("/preferences")
    def set_preference(body: Preference, request: Request) -> Receipt:
        with engine.begin() as conn:
            a = actor(conn, request)
            site_access(conn, a, body.site, True)
            site = a["site_id"]
            run(conn, "SELECT pg_advisory_xact_lock(hashtextextended(:site,1))", site=str(site))
            version = (
                run(conn, "SELECT version FROM preferences WHERE site=:site", site=site).scalar()
                or 0
            )

            def apply():
                if body.supplier:
                    connected, _, blocked, _ = context(
                        conn, a["org"], site, clock().astimezone(WAT).date()
                    )
                    if body.supplier not in {str(s) for s in connected if s not in blocked}:
                        fail("Select a connected supplier for this site.", 403)
                run(
                    conn,
                    """INSERT INTO preferences(site,supplier) VALUES (:site,:seller)
                   ON CONFLICT(site) DO UPDATE SET supplier=excluded.supplier,version=preferences.version+1""",
                    site=site,
                    seller=body.supplier,
                )

            return command(conn, request, a, "site.preference", site, version, body, apply)

    @api.post("/shortlists")
    def discover(body: Plan, request: Request) -> Shortlist:
        with engine.begin() as conn:
            a = actor(conn, request)
            site_access(conn, a, body.site, True)
            now = clock()
            validate_window(body, now)
            gaps = []
            result = shortlist(conn, a["org"], body, now, secret, gaps)[0]
            if gaps:
                record_gap(conn, a, body, now, secret, gaps[0])
            return result

    @api.post("/requests", status_code=201)
    def save(body: Plan, request: Request) -> Receipt:
        with engine.begin() as conn:
            a = actor(conn, request)
            site_access(conn, a, body.site, True)

            def apply():
                identifier = uuid4()
                run(
                    conn,
                    """INSERT INTO procurement_requests(id,buyer,site,plan,created_by)
                    VALUES (:id,:buyer,:site,CAST(:plan AS jsonb),:actor)""",
                    id=identifier,
                    buyer=a["org"],
                    site=body.site,
                    plan=body.model_dump_json(),
                    actor=a["member"],
                )
                audit(conn, a["member"], "draft.saved", identifier)

            return command(conn, request, a, "request.create", a["site_id"], 0, body, apply)

    @api.post("/requests/{identifier}/cancel")
    def cancel(identifier: UUID, body: Consent, request: Request) -> Receipt:
        with engine.begin() as conn:
            a = actor(conn, request)
            r = current_request(conn, a, identifier, True)

            def apply():
                if not r["round_id"]:
                    conflict("There is no open round.")
                run(
                    conn,
                    "UPDATE procurement_requests SET version=version+1 WHERE id=:id",
                    id=identifier,
                )

            return command(conn, request, a, "round.cancel", identifier, r["version"], body, apply)

    @api.post("/requests/{identifier}/rounds", status_code=201)
    def send(identifier: UUID, body: Publish, request: Request) -> Receipt:
        with engine.begin() as conn:
            a = actor(conn, request)
            r = current_request(conn, a, identifier, True)
            plan = body.plan
            site_access(conn, a, plan.site, True)

            def apply():
                now = clock()
                validate_window(plan, now)
                sweep(conn, now, a)
                if blocked(conn, identifier) or body.replacement != bool(
                    last_job(conn, identifier)
                ):
                    conflict(
                        "Close the previous booking and explicitly review replacement recipients."
                    )
                review, scopes = shortlist(conn, a["org"], plan, now, secret)
                if not hmac.compare_digest(review.review, body.review):
                    conflict("The plan or supplier scope changed. Review recipients again.")
                selected = [o for o in review.options if str(o.supplier) in body.recipients]
                if len(selected) != len(body.recipients):
                    fail("Review only distinct eligible suppliers.", 403)
                if plan.mode == "private" and (len(selected) != 1 or not selected[0].existing):
                    fail("Choose one connected supplier.", 403)
                if plan.mode == "hybrid" and (
                    not any(c.existing for c in selected) or len(selected) < 2
                ):
                    fail("Hybrid needs a connected supplier and an alternative.", 403)
                round_id = uuid4()
                run(
                    conn,
                    "UPDATE procurement_requests SET version=version+1 WHERE id=:id",
                    id=identifier,
                )
                run(
                    conn,
                    """INSERT INTO procurement_rounds VALUES (:id,:request,:version,
                    CAST(:plan AS jsonb),:now,:member)""",
                    id=round_id,
                    request=identifier,
                    version=r["version"] + 1,
                    plan=plan.model_dump_json(),
                    now=now,
                    member=a["member"],
                )
                for c in selected:
                    stamp, doc, _ = scopes[c.supplier]
                    run(
                        conn,
                        """INSERT INTO bid_inbox(round_id,supplier,existing,scope_hash,agreement_id)
                        VALUES (:id,:org,:existing,:stamp,:doc)""",
                        id=round_id,
                        org=c.supplier,
                        existing=c.existing,
                        stamp=stamp,
                        doc=doc,
                    )

            return command(conn, request, a, "round.open", identifier, r["version"], body, apply)

    @api.post("/rounds/{identifier}/quotes", status_code=201)
    def bid(identifier: UUID, body: Bid, request: Request) -> Receipt:
        with engine.begin() as conn:
            a = actor(conn, request)
            row = invite(conn, a, identifier)

            def apply():
                plan, choice, lane = scope_for(conn, row, a["org"], secret)
                now = clock()
                if not choice or row["declined"] or now >= instant(plan.replies_by):
                    conflict("This invitation has closed or eligibility changed.")
                arrival, expires = instant(body.arrival), instant(body.expires)
                if expires <= now or arrival < now + timedelta(minutes=lane["lead_minutes"]):
                    fail("Check quote expiry and service lead time.", 422)
                if arrival.astimezone(WAT).date() != instant(plan.deadline).astimezone(
                    WAT
                ).date() or not (lane["opens"] <= minute(arrival) <= lane["closes"]):
                    fail("Arrival is outside the service day.", 422)
                if body.delivery_kobo != choice.delivery_kobo or (
                    choice.fixed_kobo and body.unit_kobo != choice.fixed_kobo
                ):
                    conflict("Check the agreed unit rate and service charge.")
                run(
                    conn,
                    """INSERT INTO private_offers VALUES (:id,:round,:org,:revision,:now,:member,
                    :unit_kobo,:delivery_kobo,:additional_kobo,true,true,:arrival,:expires)""",
                    id=uuid4(),
                    round=identifier,
                    org=a["org"],
                    revision=row["version"] + 1,
                    now=now,
                    member=a["member"],
                    unit_kobo=body.unit_kobo,
                    delivery_kobo=body.delivery_kobo,
                    additional_kobo=body.additional_kobo,
                    arrival=arrival,
                    expires=expires,
                )
                run(
                    conn,
                    "UPDATE bid_inbox SET version=version+1 WHERE round_id=:id AND supplier=:org",
                    id=identifier,
                    org=a["org"],
                )

            return command(
                conn, request, a, "quote.submit", identifier, row["version"], body, apply
            )

    @api.post("/rounds/{identifier}/decline")
    def decline(identifier: UUID, body: Consent, request: Request) -> Receipt:
        with engine.begin() as conn:
            a = actor(conn, request)
            row = invite(conn, a, identifier)

            def apply():
                if row["declined"]:
                    conflict("Already declined.")
                run(
                    conn,
                    """UPDATE bid_inbox SET declined=true,version=version+1
                    WHERE round_id=:id AND supplier=:org""",
                    id=identifier,
                    org=a["org"],
                )

            return command(
                conn, request, a, "quote.decline", identifier, row["version"], body, apply
            )

    @api.post("/requests/{identifier}/opening")
    def opening(identifier: UUID, body: Opening, request: Request) -> Receipt:
        from app.bookings import authorised

        with engine.begin() as conn:
            a = actor(conn, request)
            r = current_request(conn, a, identifier)
            if not authorised(conn, a, r["site"]) or not independent(conn, a, r):
                fail("An independent site approver must open sealed offers.", 403)

            def apply():
                if not r["round_id"] or not policy(conn, r["site"])["sealed"]:
                    conflict("No sealed round.")
                if not body.independent:
                    fail("A conflict requires another reviewer.", 403)
                if clock() < instant(r["current_plan"]["replies_by"]):
                    conflict("Offers remain sealed until the deadline.")
                total = run(
                    conn,
                    "SELECT count(DISTINCT supplier) FROM private_offers WHERE round_id=:id",
                    id=r["round_id"],
                ).scalar()
                if total < 2 and len(body.exception.strip()) < 8:
                    conflict("Document the limited competition exception.")
                if not run(
                    conn,
                    """INSERT INTO sealed_openings VALUES (:id,:member,:at,'No conflict',:reason)
                  ON CONFLICT DO NOTHING RETURNING round_id""",
                    id=r["round_id"],
                    member=a["member"],
                    at=clock(),
                    reason=body.exception,
                ).scalar():
                    conflict("Already opened.")

            return command(conn, request, a, "sealed.open", identifier, r["version"], body, apply)

    @api.get("/requests/{identifier}/comparison")
    def comparison(identifier: UUID, request: Request) -> QuoteComparison:
        with engine.begin() as conn:
            a = actor(conn, request)
            r = current_request(conn, a, identifier)
            if not r["round_id"]:
                conflict("Review the draft first.")
            return compare(conn, r, clock(), secret)

    @api.post("/requests/{identifier}/preview")
    def preview(identifier: UUID, body: Preview, request: Request) -> Approval:
        with engine.begin() as conn:
            a = actor(conn, request)
            r = current_request(conn, a, identifier)
            if not can_review(a, site_access(conn, a, r["site"])):
                fail("Only an assigned approver can open the approval preview.", 403)
            if not r["round_id"] or r["version"] != body.request_version:
                conflict("Review the current request.")
            offer = next(
                (
                    o
                    for o in compare(conn, r, clock(), secret).offers
                    if str(o.id) == body.offer and o.revision == body.revision and not o.reason
                ),
                None,
            )
            if not offer:
                conflict("This offer changed or is no longer eligible. Review current offers.")
            audit(conn, a["member"], "approval.preview", offer.id)
            return create_review(conn, a, r, offer)
