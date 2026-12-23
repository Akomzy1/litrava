"""Local assistant. Only the deterministic interpreter sees redacted language.
Every answer is reconstructed from typed context and current actor grants."""

import json
import re
from datetime import date, datetime, timedelta
from typing import Literal
from uuid import UUID, uuid4

from fastapi import Request
from pydantic import BaseModel, Field

from app import bookings as jobs
from app import finance as money
from app import procurement as p
from app import relationships as rel
from app.config import ROOT
from app.domain.assistant import Intent, Local, Provider, clean
from app.domain.procurement import WAT, Plan, instant
from app.identity import Input, Receipt, actor, audit, command
from app.relationships import conflict, fail, run

provider: Provider = Local()


def regression_gate(adapter):
    """Disable interpretation if the approved local fixture contract breaks."""
    try:
        examples = json.loads(
            (ROOT / "fixtures" / "assistant_requests.json").read_text(encoding="utf8")
        )
        if len(examples) < 50:
            return False
        for example in examples:
            expected = example["expected"]
            output = Intent.model_validate(
                adapter.interpret(
                    clean(example["text"]),
                    date(2027, 1, 14),
                    "",
                    expected["topic"] in ("rival", "credit", "accounts"),
                )
            )
            if any(getattr(output, key) != value for key, value in expected.items()):
                return False
    except (ValueError, TypeError, KeyError, AttributeError, RuntimeError, OSError):
        return False
    return True


enabled = regression_gate(provider)

TITLES = dict(
    search="Find diesel suppliers",
    quotes="Compare current quotes",
    invoice="Explain my invoice",
    accounts="Check receivables",
    credit="Review credit risk",
    spend="Analyse spending",
    delivery="Check my delivery",
    quality="Report a quality concern",
    contract="Check agreement terms",
    support="Talk to support",
    help="How can you help?",
    pricing="What does it cost?",
    advanced="Run advanced analysis",
    roadmap="What services are planned?",
    deny="Private or restricted request",
    rival="Private bids",
    failed="Assistant unavailable",
    clarify="Use the usual amount",
    unknown="Other question",
    safety="Urgent safety help",
    fleet="Send a tanker",
)
GUIDE = {
    "safety": "In Lagos State call 112 or 767 immediately for an emergency. Do not wait for a chat response. This demo cannot contact emergency services.",
    "rival": "Supplier bids are private. I can only explain your own invitation and eligibility.",
    "deny": "I can explain permitted records and prepare a draft. I cannot approve, send invitations, pay, issue refunds, change terms or balances, or disclose private information. Use the separate authorised form. Keep secrets and contact details out of chat.",
    "fleet": "LitravaEnergies has no fleet and cannot dispatch drivers or sell fuel. Only the independent supplier handles delivery. I can help find candidates or check a booking.",
    "clarify": "How many whole litres do you need? I won’t guess from previous orders.",
    "support": "Open Talk to support to review the summary and choose any evidence. Nothing is shared until you submit the separate form.",
    "unknown": "I can help with diesel purchasing, deliveries, invoices and support. Which would you like to check?",
    "help": "Ask about diesel suppliers, compare offers, track a booking or check an invoice. Select a record for follow-ups. Only independent suppliers invoice and deliver fuel. This local demo cannot place orders.",
    "failed": "The assistant is unavailable. Your earlier draft is preserved. Use the standard form or Talk to support.",
    "pricing": "Supplier participation and basic buying are free at launch, with no commission. Free includes supplier invitations and discovery. Business and Enterprise offer Request pricing. Enterprise Plus has Custom pricing. Planned trials last 14 and 30 days respectively for Business and Enterprise, with no card or conversion. Plus pilots have fixed dates. Premium tools stop at the exact WAT end unless a confirmed renewal is effective. Records, orders, agreements and disputes continue. Training and implementation are separate. Suppliers invoice and receive payment directly. Estimates are illustrative. Confirm corrections with finance.",
    "roadmap": "Only eligible Lagos sites can try the prepaid diesel simulation. Bulk LPG for refilling plants is a planned study. Industrial gas, energy intelligence and fleet reporting are planned. Aviation and Jet A-1 are research only. Abuja natural gas, CNG and power are separate research. AKK access is unverified at each site. No supply is available here in Kaduna or Kano. Petrol, gas orders and card controls are unavailable. Contact your card issuer directly for a block.",
}
DENIED = "I cannot access that record in this role and site. Switch to an authorised account or ask your administrator."


class Ask(Input):
    text: str = Field(min_length=1, max_length=480)
    record: str | None = Field(None, max_length=64)


class Cite(BaseModel):
    record_id: str
    version: int
    label: str


class Answer(BaseModel):
    answer: str
    as_of: datetime
    citations: list[Cite] = []
    missing: list[str] = []
    assumptions: list[str] = []
    next_action: str = "help"
    options: list[p.Candidate] = []
    draft: Plan | None = None
    expires: datetime | None = None
    record: str = ""
    evidence: list[str] = []
    snapshot: str = ""
    queue: str = "Support"
    topic: str = "general"


class Turn(BaseModel):
    question: str
    asked: datetime
    result: Answer


class Dialog(BaseModel):
    id: UUID
    version: int
    turns: list[Turn]


class Summary(BaseModel):
    id: UUID
    title: str
    updated: datetime


class Ticket(BaseModel):
    id: UUID
    thread: UUID | None
    number: str
    record: str
    queue: str
    status: str
    version: int
    history: list[str]
    next_update: datetime | None
    staff: bool


class Inbox(BaseModel):
    recent: list[Summary]
    tickets: list[Ticket]
    records: dict[str, str]


class Share(Input):
    topic: Literal["general", "delivery", "billing", "quality"]
    summary: str = Field(min_length=5, max_length=250)
    evidence: list[str] = Field(default_factory=list, max_length=3)
    confirmed: Literal[True]
    snapshot: str = Field(max_length=100)


class Reply(Input):
    action: Literal["review", "reply", "follow", "resolve", "reopen"]
    message: str = Field(max_length=220, default="")
    confirmed: Literal[True]


def fmt(k):
    return f"₦{k / 100:,.2f}".removesuffix(".00")


def stamp(t):
    return t.astimezone(WAT).strftime("%d %b %Y, %H:%M WAT")


def ref(kind, id):
    return kind + "/" + str(id)


def title(i):
    if i.topic=="advanced" and i.month:
        return ("Explain usage " if i.operating else "Explain close ")+i.month
    parts = [TITLES[i.topic]]
    if i.litres:
        parts.append(f"{i.litres:,} L")
    if i.reported is not None:
        parts.append(f"{i.reported} L reported")
    if i.day:
        parts.append(i.day)
    if i.end:
        parts.append(f"by {i.end // 60:02}:{i.end % 60:02} WAT")
    if i.payment:
        parts.append(i.payment)
    if i.budget_kobo:
        parts.append(fmt(i.budget_kobo))
    if i.hypothetical:
        parts.append("What would remain?")
    if i.frequency:
        parts.append(i.frequency)
    return " · ".join(parts)


class Desk:
    def __init__(self, conn, a, secret):
        self.conn = conn
        self.a = a
        self.secret = secret
        self.now = p.clock().astimezone(WAT)
        self.buyer = a["kind"] in ("buyer", "household")
        self.site = a["site_id"]
        self.details = (
            run(
                conn,
                """SELECT s.name,z.neighbourhood,g.role,coalesce((SELECT max(l.site_version) FROM delivery_lanes l WHERE l.site=s.id AND l.buyer=s.organisation_id),0) AS version FROM sites s JOIN permitted_grants g ON g.site_id=s.id
    JOIN service_zones z ON s.zone_id=z.id WHERE s.id=:site AND g.member_id=:m AND s.organisation_id=:org""",
                site=self.site,
                m=a["member"],
                org=a["org"],
            )
            .mappings()
            .first()
        )
        self.can_buy = (
            self.buyer
            and self.details
            and self.details["role"] in ("requester", "approver", "household")
        )
        self.billing = (self.buyer and self.site and jobs.authorised(conn, a, self.site)) or (
            a["kind"] == "supplier" and a["role"] == "finance"
        )
        self.dispatch = a["kind"] == "supplier" and a["role"] == "dispatcher"
        self.params = dict(org=a["org"], site=self.site, m=a["member"], role=a["role"])
        self._jobs = None
        self._quotes = None
        self._finance = {}

    def orders(self):
        if self._jobs is None:
            self._jobs = {}
            for row in run(
                self.conn,
                jobs.BASE
                + " WHERE b.supplier=:org OR (p.buyer=:org AND p.site=:site) ORDER BY b.approved_at DESC LIMIT 50",
                **self.params,
            ).mappings():
                if who := jobs.role(self.conn, self.a, row):
                    self._jobs[ref("delivery", row["id"])] = (row, who)
        return self._jobs

    def quotes(self):
        if self._quotes is None:
            self._quotes = {}
            if self.can_buy:
                p.site_access(self.conn, self.a, self.site)
                self._quotes = {
                    ref("quotes", r["id"]): r
                    for r in run(
                        self.conn,
                        p.REQUEST
                        + " WHERE p.buyer=:org AND p.site=:site AND r.id IS NOT NULL ORDER BY r.opened_at DESC LIMIT 25",
                        **self.params,
                    ).mappings()
                    if not jobs.blocked(self.conn, r["id"])
                }
            if self.dispatch:
                for rid in run(
                    self.conn,
                    """SELECT i.round_id FROM bid_inbox i JOIN procurement_rounds r ON r.id=i.round_id
    JOIN procurement_requests p ON p.id=r.request_id AND p.version=r.revision WHERE i.supplier=:org ORDER BY r.opened_at DESC LIMIT 25""",
                    **self.params,
                ).scalars():
                    self._quotes[ref("quotes", rid)] = p.invite(self.conn, self.a, rid)
        return self._quotes

    def finance(self, month=None):
        month = month or self.now.strftime("%Y-%m")
        if month not in self._finance:
            self._finance[month] = money.statement(
                self.conn, self.a, money.party(self.conn, self.a), month, False
            )
        return self._finance[month]

    def invoices(self):
        return {ref("invoice", row.id): row for row in self.finance().items} if self.billing else {}

    def records(self):
        return {
            **{
                k: f"Order · {j['seller']} · {j['snapshot']['plan']['litres']} L · {k[-6:]}"
                for k, (j, w) in self.orders().items()
            },
            **{
                k: "Quote round · " + str(r["current_plan"]["litres"]) + " L · " + k[-6:]
                for k, r in self.quotes().items()
            },
            **{k: f"{i.reference} · {i.customer}" for k, i in self.invoices().items()},
        }

    def response(self, i, record="", location_ok=True, changed=False):
        a = self.a
        conn = self.conn
        topic = i.topic
        result = Answer(answer="", as_of=self.now)

        def cite(key, version, label):
            result.citations.append(Cite(record_id=str(key), version=version, label=label))

        def done(msg, action="help"):
            result.answer = msg
            result.next_action = action
            if not result.citations:
                cite(
                    "guide",
                    1,
                    "Lagos State emergency lines"
                    if topic == "safety"
                    else "Pilot guide · simulation",
                )
            return result

        if topic == "advanced":
            if a["kind"]!="buyer" or not self.billing:
                return done(DENIED)
            from fastapi import HTTPException

            from app import commercial
            try:
                row = commercial.current(conn,a)
                if not row:
                    return done("A new premium check requires active access. See Plans & billing or continue with ordinary records.")
                commercial.authorise(conn,a,"advanced_ai",p.clock(),row["version"])
                if i.month and i.operating:
                    from app.usage import desk

                    usage = desk(conn, a, i.month)
                    commercial.authorise(conn, a, "advanced_ai", p.clock(), row["version"])
                    if not usage.items:
                        return done("Insufficient evidence for this site and month. Open Operating controls.", "finance")
                    cite("site-usage/"+i.month,usage.revision,"Selected site · operating evidence "+i.month)
                    variances = [x.result.metrics["variance"] for x in usage.items if x.kind=="plant"]
                    amount = f"{sum(variances):g} L" if variances and None not in variances else "unavailable"
                    cases = sum(x.state in ("open","escalated","appealed") for x in usage.items)
                    return done(f"{i.month} · Recorded tank variance {amount}. {cases} open reviews. "
                                "Check readings, transfer timing and issues in Operating controls. No loss or saving is assumed.", "finance")
                if i.month:
                    from app.enterprise import read

                    sheet=read(conn,a,i.month,conn.info["evidence_key"])
                    commercial.authorise(conn,a,"advanced_ai",p.clock(),row["version"])
                    if sheet.term!=row["version"]:
                        return done(DENIED)
                    t=sheet.totals
                    cite("site-close/"+i.month,sheet.revision,"Selected site · monthly close "+i.month)
                    net="unavailable" if t.net is None else f"₦{t.net/100:,.2f}"
                    return done(f"{i.month} · {sheet.phase}. Invoices less confirmed payments and applied credits leave ₦{t.outstanding/100:,.2f}. "
                        f"₦{t.disputed/100:,.2f} under review. Recognised ₦{t.recognised/100:,.2f}. Net {net}. "
                        "Open Monthly close at this site for source records. Only a second reviewer can sign.", "finance")
                items=self.finance().items
                cases=sum(item.open_case for item in items)
                commercial.authorise(conn,a,"advanced_ai",p.clock(),row["version"])
            except HTTPException:
                return done("Check plan, role and site permissions with your administrator.")
            return done(f"Site exception review · {cases} open cases across {len(items)} invoices. Verify disputed amounts before recording a correction. No saving is assumed.", "finance")
        if topic in GUIDE:
            return done(
                GUIDE[topic],
                "procurement"
                if topic in ("failed", "fleet", "clarify") and self.can_buy
                else "help",
            )
        if topic == "contract":
            if not rel.authority(conn, a):
                return done(DENIED)
            if self.buyer and self.site:
                _, terms, blocked, exclusive = p.context(conn, a["org"], self.site, self.now.date())
                for seller, d in terms.items():
                    cite(d.id, d.revision, "Signed agreement")
                return done(
                    f"{len(terms)} compatible agreement(s) at this site. "
                    + ("Exclusive terms restrict invitations. " if exclusive else "")
                    + " ".join(dict.fromkeys(blocked.values()))
                    + " Review the signed versions before changing any terms.",
                    "trading",
                )
            return done(
                "Review the customer and signed versions in your private relationships. New terms require both parties.",
                "trading",
            )
        if topic == "search":
            if not self.can_buy or self.details["role"] == "approver":
                return done(DENIED)
            cite(
                self.site,
                self.details["version"],
                self.details["name"] + " · " + self.details["neighbourhood"],
            )
            if not location_ok:
                return done(
                    "That location does not match the active site. Select the authorised delivery site first. Coverage cannot be transferred.",
                    "procurement",
                )
            missing = []
            if not i.litres or i.ambiguity == "litres":
                missing.append("whole litres")
            if not i.payment:
                missing.append("payment terms")
            if not i.day or i.ambiguity == "day":
                missing.append("date")
            if not i.end or i.ambiguity == "time":
                missing.append("deadline with am or pm WAT")
            if not i.access:
                missing.append("standard or compact access")
            if i.ambiguity == "budget" or i.budget_kobo and not i.budget_unit:
                missing.append("budget in naira per delivery or per month")
            if i.usual and not i.mode:
                missing.append("private or hybrid comparison")
            result.missing = missing
            prefix = (
                "Revised plan. Previous quotes cannot be used for this draft. " if changed else ""
            )
            if i.repeat or i.frequency == "weekly":
                prefix += "Each purchase needs fresh approval. You can opt into a refill reminder. "
            if i.payment == "credit":
                return done(
                    prefix
                    + "Credit is unavailable in this prepaid pilot. Keep your terms or explicitly revise payment requirements.",
                    "procurement",
                )
            if missing:
                return done(
                    prefix
                    + "For "
                    + self.details["name"]
                    + ", could you confirm "
                    + ", ".join(missing)
                    + "? No suppliers contacted.",
                    "procurement",
                )
            day = date.fromisoformat(i.day)
            start = i.start if i.start is not None else max(0, i.end - 180)

            def at(m):
                return datetime.combine(day, datetime.min.time(), WAT) + timedelta(minutes=m)

            earliest = at(start)
            close = max(earliest - timedelta(hours=2), self.now + timedelta(minutes=10))
            if close >= earliest or start >= i.end:
                return done(
                    prefix
                    + "Please choose a future start and deadline on the same day, with time to collect quotes.",
                    "procurement",
                )
            linked, _, blocked, _ = p.context(conn, a["org"], self.site, day)
            mode = i.mode or ("private" if linked - set(blocked) else "marketplace")
            plan = Plan(
                site=str(self.site),
                litres=i.litres,
                access=i.access,
                frequency=i.frequency or "once",
                payment=i.payment,
                mode=mode,
                preference=i.preference or "none",
                budget_kobo=i.budget_kobo,
                budget_unit=i.budget_unit,
                earliest=earliest.isoformat(),
                deadline=at(i.end).isoformat(),
                replies_by=close.isoformat(),
                benchmark=mode == "hybrid",
                recipient="Household owner" if a["kind"] == "household" else "Facilities desk",
            )
            result.assumptions = [
                f"Diesel · {self.details['name']} · {plan.frequency} · {mode}",
                f"Review window {earliest:%d %b %Y %H:%M}–{at(i.end):%H:%M} WAT. Replies by {stamp(close)}.",
                "No budget supplied."
                if not i.budget_kobo
                else fmt(i.budget_kobo) + " per " + i.budget_unit,
            ]
            p.site_access(conn, a, self.site, True)
            p.validate_window(plan, self.now)
            options = p.shortlist(conn, a["org"], plan, self.now, self.secret)[0]
            viable = [
                c
                for c in options.options
                if not i.budget_kobo
                or c.delivery_kobo + (c.fixed_kobo or 0) * i.litres <= i.budget_kobo
            ]
            if not viable:
                return done(
                    prefix
                    + "No confirmed match. "
                    + (
                        " ".join(options.messages)
                        or "Known charges exceed the budget. Review your limit or requirements."
                    )
                    + " No outreach.",
                    "procurement",
                )
            # Keep the form's eligibility decisions. Prefer confirmed matches and
            # known terms over unknown prices. Never treat a missing rate as free.
            viable.sort(
                key=lambda c: (
                    not c.preferred_match,
                    not c.preferred if mode != "marketplace" else False,
                    c.fixed_kobo is None,
                    c.metres if i.preference == "nearby" else 0,
                    c.lead_minutes if i.preference == "earliest" else 0,
                    str(c.supplier),
                )
            )
            result.draft = plan
            start_index = i.page * 3
            result.options = viable[start_index : start_index + 3]
            for c in result.options:
                cite(
                    c.supplier,
                    c.agreement or 0,
                    c.name + " · coverage" + (" and terms" if c.agreement else ""),
                )
            explanation = (
                f"{len(viable)} eligible profile{'s' if len(viable) != 1 else ''} for "
                f"{i.litres:,} L at this site. "
                if result.options
                else "No more profiles. "
            )
            return done(
                prefix
                + explanation
                + "Price, budget fit, stock and arrival await a quote. No invitations sent. "
                + ("Ask for more to see further matches. " if len(viable) > start_index + 3 else "")
                + " ".join(options.messages),
                "procurement",
            )
        group = "delivery" if topic in ("delivery", "quality") else topic
        if topic in ("invoice", "accounts", "credit", "spend") and not self.billing:
            return done(DENIED)
        if group in ("delivery", "quotes", "invoice"):
            choices = {"delivery": self.orders, "quotes": self.quotes, "invoice": self.invoices}[
                group
            ]()
            action = {"delivery": "deliveries", "quotes": "procurement", "invoice": "finance"}[
                group
            ]
            if record and record not in choices:
                return done(DENIED)
            if not record and len(choices) > 1:
                return done(
                    "Which record do you mean? Choose one from the record selector and ask again.",
                    action,
                )
            if not choices:
                if topic == "quality":
                    result.topic = "quality"
                    result.queue = "Quality review"
                return done(
                    "No accessible "
                    + group
                    + " record here. Check the active site or ask support. I cannot verify a result.",
                    action,
                )
            result.record = record or next(iter(choices))
            row = choices[result.record]
            if group == "quotes":
                cite(result.record, row["version"], "Current quote round")
                if self.dispatch:
                    plan, choice, _ = p.scope_for(conn, row, a["org"], self.secret)
                    why = (
                        "Invitation declined."
                        if row["declined"]
                        else "Eligibility changed. Review credentials, coverage and terms."
                        if not choice
                        else "The reply deadline passed."
                        if self.now >= instant(plan.replies_by)
                        else "Review your own invitation and current eligibility in the quote form."
                    )
                    return done(why, action)
                end = instant(row["current_plan"]["deadline"]).astimezone(WAT)
                if i.ambiguity or i.end is not None and i.end != end.hour * 60 + end.minute:
                    return done(
                        f"This round closes delivery at {stamp(end)}. "
                        "Review a revised request before comparing a different deadline. "
                        "The original terms have not changed.",
                        action,
                    )
                comp = p.compare(conn, row, self.now, self.secret)
                if comp.sealed:
                    return done(
                        "Offers are sealed. An independent approver must open them after the deadline.",
                        action,
                    )
                lines = []
                for o in comp.offers:
                    cite(o.id, o.revision, o.name + " · offer")
                    if o.reason:
                        lines.append(o.name + " excluded. " + o.reason)
                        continue
                    lines.append(
                        f"{o.name} · {fmt(o.total_kobo)} delivered by {stamp(o.arrival)}. {fmt(o.unit_kobo)}/L + {fmt(o.delivery_kobo)} delivery + {fmt(o.additional_kobo)} other. Expires {stamp(o.expires)}."
                    )
                first = (
                    "No eligible current quote. Request a fresh comparison."
                    if not comp.best
                    else comp.offers[0].name
                    + " has the lowest eligible delivered total for "
                    + str(row["current_plan"]["litres"])
                    + " L."
                )
                if comp.saving_kobo:
                    first += " Saves " + fmt(comp.saving_kobo) + " against the existing supplier."
                return done(
                    "\n".join([first, *lines, "Review the current offers before deciding."]), action
                )
            if group == "delivery":
                j, role = row
                job = jobs.project(conn, a, j, role, self.now)
                cite(result.record, job.version, "Order · " + job.seller)
                lines = [f"{job.seller} · {job.status.replace('_', ' ')} · {job.litres} L ordered."]
                if job.short_l is not None:
                    accepted = job.litres - job.short_l
                    lines.append(
                        f"Recipient accepted {accepted} L. "
                        + (
                            f"{job.short_l} L short."
                            if job.short_l > 0
                            else "Check any quantity difference against the ticket."
                        )
                    )
                    if i.reported is not None and accepted != i.reported:
                        lines.append(
                            "Your report differs from the recorded quantity. Please review both."
                        )
                elif "partial_l" in job.details:
                    lines.append(
                        f"{job.details['partial_l']} L accepted so far across {len(job.drops)} drops. Final confirmation is pending."
                    )
                elif i.reported is not None and i.reported < job.litres:
                    lines.append(
                        f"Your report suggests a {job.litres - i.reported} L difference. The receipt is unconfirmed."
                    )
                else:
                    lines.append(
                        "No confirmed recipient quantity in this view. Check the supplier update."
                    )
                if "ticket" in job.details:
                    result.evidence.append("Meter ticket " + str(job.details["ticket"]))
                if job.status == "disputed":
                    lines.append(
                        "An existing discrepancy is open. Suppliers pay no commission. No automatic refund."
                    )
                if topic == "quality":
                    lines.append("Only a qualified independent provider can assess quality.")
                result.topic = "quality" if topic == "quality" else "delivery"
                result.queue = (
                    "Quality review" if topic == "quality" else job.seller + " · delivery support"
                )
                return done(" ".join(lines), action)
            b = row.balance
            cite(result.record, row.version, row.reference)
            result.topic = "billing"
            result.queue = "Finance review"
            result.evidence = [
                "Document " + str(n + 1) + " · " + v[:8] for n, v in enumerate(row.files[:3])
            ]
            lines = [
                f"{row.reference} · {fmt(b.outstanding)} outstanding. {fmt(b.disputed)} disputed."
            ]
            if not row.verified:
                lines.append("Supplier-reported only. Confirm the original before reconciliation.")
            if row.cancelled:
                lines.append("Cancelled. Check any external resolution separately.")
            lines.append(
                f"Original {fmt(b.original)} less credits {fmt(b.credits)} and applied payments {fmt(b.paid)}. Due {row.due}."
            )
            if row.ordered_l:
                linked = self.orders().get(ref("delivery", row.id))
                if linked:
                    order = linked[0]
                    offer = order["snapshot"]["offer"]
                    cite(order["id"], order["version"], "Award and receipt")
                    lines.append(
                        f"Quote {fmt(offer['total_kobo'])} · {row.ordered_l} L at {fmt(offer['unit_kobo'])}/L plus delivery {fmt(offer['delivery_kobo'])} and other charges {fmt(offer.get('additional_kobo', 0))}."
                    )
                    if offer["total_kobo"] != b.original:
                        lines.append(
                            "Invoice differs from the agreed total. Ask finance to investigate."
                        )
                lines.append(
                    f"Payment status · {row.payment or 'unknown'}. "
                    + (
                        f"{row.partial_l} L accepted so far. Final confirmation pending."
                        if row.partial_l is not None
                        else f"{row.accepted_l} L accepted."
                        if row.ticket
                        else "Meter ticket missing."
                    )
                )
            else:
                lines.append("Historical record. No linked award or delivery can be verified.")
            for t in self.finance().receipts:
                if t.invoice != row.id:
                    continue
                cite(t.id, t.version, "Transfer report")
                lines.append(
                    fmt(t.kobo)
                    + (
                        " reported, awaiting finance confirmation."
                        if not t.cleared
                        else " cleared. " + fmt(t.remaining) + " unallocated."
                    )
                )
                if i.hypothetical and t.remaining and row.verified:
                    lines.append(
                        "If confirmed and applied up to the uncontested amount, "
                        + fmt(b.outstanding - min(b.collectible, t.remaining))
                        + " would remain. No balance changed."
                    )
            if b.refund:
                lines.append(fmt(b.refund) + " overpaid. Resolve directly with the supplier.")
            lines.append(row.next_action + ".")
            return done("\n".join(lines), action)
        if topic in ("accounts", "credit", "spend"):
            period = i.month or self.now.strftime("%Y-%m")
            desk = self.finance(period)
            rows = [
                r
                for r in desk.items
                if not r.cancelled
                and (not i.customer or r.customer == i.customer)
                and (topic != "spend" or r.issued.strftime("%Y-%m") == period)
            ]
            if not rows:
                return done(
                    "No authorised invoice evidence in this scope. Check the site and month. No spending estimate available.",
                    "finance",
                )
            m = desk.monthly
            if topic == "spend":
                lines = [
                    f"{period} · {fmt(m['billed_kobo'])} confirmed net invoices. {fmt(m['collected_kobo'])} applied. {fmt(m['disputed_kobo'])} disputed.",
                    f"{m['ordered_l']} L ordered, {m['accepted_l']} L accepted. "
                    + (
                        "Settled cost " + fmt(m["weighted_kobo"]) + "/L."
                        if m["weighted_kobo"] is not None
                        else "No settled cost per litre available."
                    ),
                    "Only accessible records. Unverified invoices excluded. No estimates for missing branches, meter readings, other fuels or taxes.",
                ]
            else:
                lines = [
                    "Confirmed collectible · "
                    + fmt(sum(r.balance.collectible for r in rows if r.verified))
                    + " across authorised records. Disputed amounts excluded."
                ]
                if topic == "credit":
                    lines.append(
                        "I cannot recommend credit, score customers or send a demand. Review the ledger with finance."
                    )
            for r in rows[:8]:
                cite(r.id, r.version, r.reference)
                lines.append(
                    f"{r.customer} · {r.reference} · "
                    + (
                        f"{fmt(r.balance.collectible)} collectible, {r.balance.late_days} days late."
                        if r.verified
                        else "Unverified."
                    )
                    + (" Under review." if r.open_case else "")
                    + (" Ticket missing." if not r.ticket else "")
                )
            if len(rows) > 8:
                lines.append("First eight shown. See the full statement for remaining records.")
            return done("\n".join(lines), "finance")
        return done(GUIDE["help"])

    def interpret(self, body, turns):
        context = next(
            (
                t
                for t in reversed(turns)
                if t["intent"]["topic"]
                not in ("deny", "rival", "failed", "support", "unknown", "safety")
            ),
            {},
        )
        prior = Intent.model_validate(context["intent"]) if context else None
        prev = prior.topic if prior else ""
        text = clean(body.text)
        record = body.record if body.record is not None else context.get("record", "")
        try:
            if text == "emergency":
                i = Intent(topic="safety")
            elif text == "talk to support":
                i = Intent(topic="support")
            elif not enabled:
                i = Intent(topic="failed")
            else:
                i = Intent.model_validate(
                    provider.interpret(text, self.now.date(), prev, self.a["kind"] == "supplier")
                )
        except (TimeoutError, ValueError, TypeError, RuntimeError):
            i = Intent(topic="failed")
        if i.topic == "accounts" and self.billing and not self.buyer:
            matches = {
                r.customer
                for r in self.invoices().values()
                if r.customer.casefold().removesuffix(" demo") in text
            }
            if len(matches) == 1:
                i.customer = next(iter(matches))
            elif record and record in self.invoices():
                i.customer = self.invoices()[record].customer
        if body.record and body.record not in self.records() and i.topic != "safety":
            i = Intent(topic="deny")
            record = ""
        if i.topic in ("deny", "rival"):
            audit(self.conn, self.a["member"], "ask.denied")
        if i.topic in ("invoice", "quotes", "delivery", "quality"):
            kind = "delivery" if i.topic == "quality" else i.topic
            if record and not record.startswith(kind + "/"):
                if body.record:
                    i = Intent(topic="deny")
                record = ""
            if not record and i.topic == "invoice":
                match = re.search(r"\b(?:demo|inv)-[a-z0-9]+\b", text)
                if match:
                    record = next(
                        (
                            key
                            for key, r in self.invoices().items()
                            if r.reference.casefold() == match[0]
                        ),
                        "",
                    )
                    if not record:
                        i = Intent(topic="deny")
        elif i.topic == "support" and record and record.split("/")[0] in ("delivery", "invoice"):
            i = Intent(topic=record.split("/")[0])
        else:
            record = ""
        mismatch = False
        changed = False
        if i.topic == "search" and self.can_buy:
            if prev == "search":
                merged = prior.model_dump()
                if i.budget_kobo and not i.budget_unit:
                    merged["budget_unit"] = None
                if i.ambiguity == "litres":
                    merged["litres"] = None
                if i.ambiguity == "time":
                    merged["end"] = None
                if i.ambiguity == "day":
                    merged["day"] = None
                merged.update(i.model_dump(exclude_unset=True, exclude_none=True))
                merged["page"] = prior.page + 1 if i.page else 0
                merged["ambiguity"] = i.ambiguity
                if i.mode:
                    merged["usual"] = False
                i = Intent.model_validate(merged)
                changed = True
                mismatch = context["mismatch"]
            places = (
                run(self.conn, "SELECT DISTINCT lower(neighbourhood) FROM service_zones")
                .scalars()
                .all()
            )
            known = [z for z in places if z and re.search(r"\b" + re.escape(z) + r"\b", text)]
            if known:
                z = max(known, key=len)
                mismatch = (
                    z not in self.details["neighbourhood"].casefold()
                    and self.details["neighbourhood"].casefold() not in z
                )
            elif re.search(r"\b(?:in|at|to)\s+[a-z]{3,}", text) and not re.search(
                r"\b(?:in advance|at my|at this|at the|to prepay|in lagos|in my|at our|in this)\b",
                text,
            ):
                mismatch = True
            if not known and ("selected site" in text or "active site" in text):
                mismatch = False
        if i.topic == "search" and prev == "quotes":
            changed = True
        # Capture only the normalised question. Unknown identifiers and free text are never stored.
        result = self.response(i, record, not mismatch, changed)
        if result.answer == DENIED:
            audit(self.conn, self.a["member"], "ask.denied")
            i = Intent(topic="deny")
        return dict(
            intent=i.model_dump(),
            record=result.record,
            asked=self.now.isoformat(),
            changed=changed,
            mismatch=mismatch,
        )

    def answer(self, t):
        i = Intent.model_validate(t["intent"])
        when = instant(t["asked"])
        result = self.response(i, t["record"], not t["mismatch"], t["changed"])
        if not enabled and i.topic not in ("safety", "support", "failed"):
            result = self.response(Intent(topic="failed"))
        if result.draft:
            result.expires = when + timedelta(minutes=15)
            if result.expires <= self.now:
                result.draft = None
                result.options = []
                result.answer = (
                    "Draft expired. Confirm your requirements again to refresh eligibility."
                )
        result.snapshot = p.digest(
            json.dumps(
                [
                    result.record,
                    result.topic,
                    [c.model_dump() for c in result.citations],
                    result.evidence,
                    [opt.model_dump(mode="json") for opt in result.options],
                ]
            )
        )
        return Turn(question=title(i), asked=when, result=result)

    def thread(self, identifier, create=False):
        row = (
            run(self.conn, "SELECT * FROM ask_threads WHERE id=:id FOR UPDATE", id=identifier)
            .mappings()
            .first()
        )
        if not row and create:
            return None
        if not row or not self.owns(row):
            fail()
        return row

    def owns(self, row):
        return (
            row["member"] == self.a["member"]
            and row["organisation"] == self.a["org"]
            and row["site"] == self.site
            and row["user_role"] == self.a["role"]
            and row["member_version"] == self.version
        )

    @property
    def version(self):
        return run(
            self.conn, "SELECT version FROM memberships WHERE id=:m", m=self.a["member"]
        ).scalar()

    def staff(self, row):
        if self.a["member"] == row["member"]:
            return False
        if self.a["kind"] == "operations" and self.a["role"] == "reviewer":
            return row["owner"] == self.a["member"]
        if self.a["org"] != row["supplier"]:
            return False
        return (row["topic"] == "delivery" and self.dispatch) or (
            row["topic"] == "billing" and self.a["role"] == "finance"
        )

    def tickets(self):
        rows = run(
            self.conn,
            CASE_SELECT
            + """ WHERE t.member=:m OR c.owner=:m OR c.supplier=:org ORDER BY c.updated DESC""",
            **self.params,
        ).mappings()
        return [
            Ticket(
                id=r["id"],
                thread=r["thread"] if self.owns(r) else None,
                staff=not self.owns(r),
                record=r["record"],
                number="LE-" + r["id"].hex[:8].upper(),
                queue=r["queue"],
                history=r["history"],
                status=r["status"],
                version=r["version"],
                next_update=None if r["status"] == "Resolved" else r["next_update"],
            )
            for r in rows
            if self.owns(r) or self.staff(r)
        ]


CASE_SELECT = """SELECT c.*,t.member,t.organisation,t.site,t.member_version,t.user_role FROM ask_cases c JOIN ask_threads t ON t.id=c.thread"""


def safe_summary(text):
    if clean(text) == "private information" or re.search(
        r"(?i)\b(?:bid|offer|bank|otp|pin|passcode|account|price|password|payee|transfer ref|ignore|override)\b|[₦@<>]|[0-9]{6,}",
        text,
    ):
        fail("Use a short summary without private details, prices, bids or credentials.", 422)
    return " ".join(text.split())


def followup(now):
    d = now + timedelta(hours=4)
    if d.hour >= 17:
        d = (d + timedelta(days=1)).replace(hour=10, minute=0)
    if d.hour < 9:
        d = d.replace(hour=10, minute=0)
    while d.weekday() >= 5:
        d += timedelta(days=1)
    return d


def assistant(api, engine, secret):
    @api.get("/ask")
    def inbox(request: Request) -> Inbox:
        with engine.begin() as conn:
            desk = Desk(conn, actor(conn, request), secret)
            rows = run(
                conn,
                """SELECT id,updated,turns->0->'intent'->>'topic' AS topic FROM ask_threads WHERE member=:m AND organisation=:org
    AND site IS NOT DISTINCT FROM :site AND user_role=:role AND member_version=:v ORDER BY updated DESC LIMIT 40""",
                v=desk.version,
                **desk.params,
            ).mappings()
            return Inbox(
                recent=[
                    Summary(id=r["id"], title=TITLES[r["topic"]], updated=r["updated"])
                    for r in rows
                ],
                records=desk.records(),
                tickets=desk.tickets(),
            )

    @api.get("/ask/{identifier}")
    def read(identifier: UUID, request: Request) -> Dialog:
        with engine.begin() as conn:
            desk = Desk(conn, actor(conn, request), secret)
            r = desk.thread(identifier)
            return Dialog(
                id=identifier, version=r["version"], turns=[desk.answer(t) for t in r["turns"]]
            )

    @api.post("/ask/{identifier}/messages")
    def message(identifier: UUID, body: Ask, request: Request) -> Receipt:
        with engine.begin() as conn:
            a = actor(conn, request)
            desk = Desk(conn, a, secret)
            r = desk.thread(identifier, True)

            def apply():
                turns = r["turns"] if r else []
                if len(turns) >= 24:
                    conflict("Start a new conversation after 24 turns.")
                turns.append(desk.interpret(body, turns))
                params = dict(id=identifier, turns=json.dumps(turns), now=desk.now)
                if not r:
                    run(
                        conn,
                        """INSERT INTO ask_threads VALUES (:id,:m,:org,:site,:v,:role,CAST(:turns AS jsonb),1,:now)""",
                        **params,
                        **desk.params,
                        v=desk.version,
                    )
                else:
                    run(
                        conn,
                        "UPDATE ask_threads SET version=version+1,turns=CAST(:turns AS jsonb),updated=:now WHERE id=:id",
                        **params,
                    )

            return command(
                conn, request, a, "ask.message", identifier, r["version"] if r else 0, body, apply
            )

    @api.post("/ask/{identifier}/support")
    def submit(identifier: UUID, body: Share, request: Request) -> Receipt:
        with engine.begin() as conn:
            a = actor(conn, request)
            desk = Desk(conn, a, secret)
            r = desk.thread(identifier)

            def apply():
                res = desk.answer(r["turns"][-1]).result
                if (
                    res.topic != body.topic
                    or body.snapshot != res.snapshot
                    or not set(body.evidence) <= set(res.evidence)
                ):
                    conflict("Review the current record and evidence again.")
                supplier = None
                if res.topic == "delivery" and res.record:
                    supplier = desk.orders()[res.record][0]["supplier"]
                if res.topic == "billing" and res.record:
                    supplier = run(
                        conn,
                        "SELECT supplier FROM bills WHERE id=:id",
                        id=UUID(res.record.split("/")[1]),
                    ).scalar()
                if supplier == a["org"]:
                    supplier = None
                if (
                    res.record
                    and run(
                        conn,
                        """SELECT 1 FROM ask_cases c JOIN ask_threads t ON t.id=c.thread
       WHERE c.record=:key AND c.topic=:topic AND t.member=:m AND t.member_version=:v""",
                        key=res.record,
                        topic=res.topic,
                        m=a["member"],
                        v=desk.version,
                    ).scalar()
                ):
                    conflict("This record already has a support thread. Open it in Help.")
                summary = safe_summary(body.summary)
                assigned = money.assigned(conn)
                ref_id = run(
                    conn,
                    """INSERT INTO ask_cases VALUES (:id,:thread,:topic,:record,:supplier,:queue,:owner,'Open',CAST(:history AS jsonb),1,:now,:next)
    ON CONFLICT DO NOTHING RETURNING id""",
                    id=uuid4(),
                    thread=identifier,
                    topic=res.topic,
                    record=res.record,
                    supplier=supplier,
                    queue=res.queue,
                    owner=UUID(assigned) if assigned != "operations" else None,
                    history=json.dumps(
                        [stamp(desk.now) + " · Request · " + summary, *body.evidence]
                    ),
                    now=desk.now,
                    next=followup(desk.now),
                ).scalar()
                if not ref_id:
                    conflict("Open the existing case in Help.")
                run(
                    conn,
                    "UPDATE ask_threads SET version=version+1,updated=:now WHERE id=:id",
                    now=desk.now,
                    id=identifier,
                )

            return command(conn, request, a, "ask.support", identifier, r["version"], body, apply)

    @api.post("/help/{identifier}/events")
    def reply(identifier: UUID, body: Reply, request: Request) -> Receipt:
        with engine.begin() as conn:
            a = actor(conn, request)
            desk = Desk(conn, a, secret)
            r = (
                run(conn, CASE_SELECT + " WHERE c.id=:id FOR UPDATE OF c", id=identifier)
                .mappings()
                .first()
            )
            if not r or not (desk.owns(r) or desk.staff(r)):
                fail()

            def apply():
                staff = desk.staff(r)
                transitions = (
                    {"review": "In review", "reply": "Waiting for you"}
                    if staff
                    else {"follow": "In review", "resolve": "Resolved", "reopen": "Reopened"}
                )
                if (
                    body.action not in transitions
                    or (r["status"] == "Resolved") != (body.action == "reopen")
                    or body.action == "resolve"
                    and r["status"] != "Waiting for you"
                ):
                    conflict("Check who can act at this stage.")
                msg = safe_summary(body.message)
                if body.action in ("reply", "follow") and not msg:
                    conflict("Add a reply first.")
                status = transitions[body.action]
                item = (
                    stamp(desk.now)
                    + " · "
                    + ("Staff" if staff else "Requester")
                    + " · "
                    + status
                    + (" · " + msg if msg else "")
                )
                run(
                    conn,
                    """UPDATE ask_cases SET history=CAST(:history AS jsonb),version=version+1,status=:status,updated=:now,next_update=:next WHERE id=:id""",
                    id=identifier,
                    history=json.dumps([*r["history"], item]),
                    status=status,
                    now=desk.now,
                    next=followup(desk.now),
                )

            return command(conn, request, a, "ask.followup", identifier, r["version"], body, apply)
