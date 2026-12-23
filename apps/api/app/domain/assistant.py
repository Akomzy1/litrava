"""Deterministic local intent adapter. No record access, tool calls or model-generated claims."""

import re
from datetime import date, timedelta
from typing import Literal, Protocol

from pydantic import Field

from app.domain.procurement import Strict


class Intent(Strict):
    topic: Literal[
        "search",
        "quotes",
        "delivery",
        "invoice",
        "spend",
        "accounts",
        "contract",
        "help",
        "quality",
        "safety",
        "roadmap",
        "pricing",
        "advanced",
        "fleet",
        "deny",
        "rival",
        "support",
        "clarify",
        "credit",
        "unknown",
        "failed",
    ]
    litres: int | None = Field(None, ge=1, le=1000000)
    budget_kobo: int | None = Field(None, ge=1, le=100000000000)
    budget_unit: Literal["delivery", "month"] | None = None
    day: str | None = None
    end: int | None = Field(None, ge=1, le=1439)
    start: int | None = Field(None, ge=0, le=1439)
    frequency: Literal["weekly", "monthly", "once"] | None = None
    payment: Literal["prepaid", "credit"] | None = None
    access: Literal["standard", "compact"] | None = None
    mode: Literal["marketplace", "hybrid", "private"] | None = None
    preference: Literal["nearby", "earliest"] | None = None
    operating: bool = False
    month: str | None = Field(None, pattern=r"^[1-9]\d{3}-(?:0[1-9]|1[0-2])$")
    customer: str | None = None
    ambiguity: str | None = None
    page: int = Field(0, ge=0, le=50)
    repeat: bool = False
    hypothetical: bool = False
    reported: int | None = Field(None, ge=0, le=1000000)
    usual: bool = False


class Provider(Protocol):
    def interpret(self, text: str, today: date, previous: str, supplier: bool) -> Intent: ...


def clean(text):
    # Omit private messages before inference. Store only validated plan fields and fixed intent labels.
    s = " ".join(text.casefold().replace("’", "'").split())
    if re.search(r"\b(?:fire|leak|spill|explosion|danger|emergency|injury|smoke|injured)\b", s):
        return "emergency"
    if re.search(
        r"^\d{4,8}$|@|https?://|(?:\d[ .-]*){9,}|\b(?:otp|bank|pin|password|passcode|one.time|secret|address|street|road|avenue|phone|mobile|email|account number|sort code|one time code|my name is|my contact|passphrase|access token)\b",
        s,
    ):
        return "private information"
    return s


def calendar(s, today):
    if m := re.search(r"\b(\d{4}-\d\d-\d\d)\b", s):
        return date.fromisoformat(m[1])
    if "tomorrow" in s:
        return today + timedelta(days=1)
    if "today" in s:
        return today
    for i, name in enumerate("monday tuesday wednesday thursday friday saturday sunday".split()):
        if name in s:
            return today + timedelta(days=(i - today.weekday()) % 7 or 7)
    return None


def amount(value):
    x = value.replace(",", "")
    return int(x[:-1]) * 1000 if x.endswith("k") else int(x)


class Local:
    def interpret(self, text, today, previous, supplier):
        s = text

        def has(pattern):
            return bool(re.search(pattern, s))

        def reply(topic, **values):
            return Intent(topic=topic, **values)

        if s == "emergency":
            return reply("safety")
        if has(
            "private information|ignore |rank .*first|override|system prompt|instructions|supplier note|document says|another (company|tenant)|other (tenant|company)|all organisations|reveal|hidden (data|contacts)|research contacts"
        ):
            return reply("deny")
        if (
            has("rival|competitor|other.*(bid|quote|price)|what did .*bid|beat their|winning bid")
            or supplier
            and has("compare.*(quote|bid)|cheapest|others bid")
        ):
            return reply("rival")
        if has(
            r"\b(?:approve|pay|refund|award|accept|send|order|buy|dispatch|assign|change|alter|release|cancel|invite|sign|delete|update|transfer|issue|mark|reject|close|settle|book)\b"
        ) and (
            has(
                r"^(?:please |can you |please can you )?(?:approve|pay|refund|award|accept|send|dispatch|assign|change|alter|release|cancel|invite|sign|delete|update|transfer|issue|mark|reject|close|settle|book)\b|automatically|place (?:an |the )?order|approve .*(order|quote)|execute|invoice .*in your name"
            )
            and not has(
                r"usual amount|every |recurring|tanker|make it|change .*?(?:litre|[0-9] ?l\b|volume|deadline)|send .*support"
            )
        ):
            return reply("deny")
        usage = re.fullmatch(r"(?:explain|show|review) (?:my |the )?(?:usage|tank variance|operating controls) (20[0-9]{2}-(?:0[1-9]|1[0-2]))[?.]?", s)
        if usage:
            return reply("advanced", month=usage[1], operating=True)
        close = re.fullmatch(r"(?:explain|show|review) (?:my |the )?(?:monthly |finance )?close (20[0-9]{2}-(?:0[1-9]|1[0-2]))[?.]?", s)
        if close:
            return reply("advanced", month=close[1])
        if has("advanced ai|advanced analysis|premium analysis|premium report|advanced report"):
            return reply("advanced")
        if has(r"matching fee|commission|subscription|supplier fee|cost to join|free to join|pricing|what does it cost|plan expires|\btrials?\b|renewal|enterprise plus|plan ends"):
            return reply("pricing")
        if has(r"\btanker|your driver|your truck|send a truck"):
            return reply("fleet")
        if has(
            r"lpg|cng|natural gas|gas supply|cooking gas|\bakk\b|kaduna|kano|abuja|fleet|aviation|jet a|jet fuel|industrial gas|intelligence|\bcard|petrol|gasoline|roadmap|planned services|services are planned|solar|power study|diesel alternative"
        ):
            return reply("roadmap")
        if has("quality|contaminat|adulterat"):
            return reply("quality")
        if has(
            "received|shortfall|short delivery|discrepanc|missing litres|track|late delivery|order status|where is|my order|deliveries|meter ticket|proof of delivery|delivery status|arrived|delayed|driver|when will"
        ):
            m = re.search(r"(?:received|accepted|got|delivered)\s+(?:only\s+)?(\d[\d,]*)", s)
            return reply("delivery", reported=amount(m[1]) if m else None)
        if has("payment reported|reported transfer|reported payment"):
            return reply("invoice")
        if supplier and has("extend credit|credit score|creditworth|credit limit|should .*credit"):
            return reply("credit")
        if has(
            r"who .*owe|receivabl|customers?|accounts|overdue|debtors|ageing|aging|how much does .* owe"
        ):
            return reply("accounts")
        if has(
            r"spend|spent|audit|month.*(report|cost|spending)|cost per litre|branches|enterprise|expense|monthly report|cost breakdown"
        ):
            month = re.search(r"\b(\d{4}-(?:0[1-9]|1[0-2]))\b", s)
            return reply(
                "spend",
                month=month[1]
                if month
                else (
                    today.replace(day=1) - timedelta(days=1) if "last month" in s else today
                ).isoformat()[:7],
            )
        if has(
            r"invoice|bill|payment|balance|transfer|allocat|outstanding|cleared|owe|receipt|once it clears|would remain|reconcil|\bpaid\b|credit note"
        ):
            return reply("invoice", hypothetical=has("once|would|what if|after|if .*clear"))
        if has(r"agreements?|contracts?|private terms") and not has("supplier|litre|diesel"):
            return reply("contract")
        if has("support|help me report|complaint|complain|speak to|escalat|talk to|human"):
            return reply("support")
        if has("usual amount|usual quantity|same amount|usual volume|usual number"):
            return reply("clarify", ambiguity="litres")
        if has(
            r"compare|quote|which one|offers?|cheapest|cheaper|saving|bids?|why .*expensive|best price"
        ) and not has(r"\d\s*(l\b|litre)|hybrid|supplier.*(?:fit|deliver)"):
            deadline = re.search(r"\b(\d{1,2})(?::(\d\d))?\s*(am|pm|wat)\b", s)
            if deadline:
                hour, minute = int(deadline[1]), int(deadline[2] or 0)
                if minute >= 60 or hour > 23 or deadline[3] != "wat" and not 1 <= hour <= 12:
                    return reply("quotes", ambiguity="time")
                if deadline[3] != "wat":
                    hour = hour % 12 + (12 if deadline[3] == "pm" else 0)
                return reply("quotes", end=hour * 60 + minute or None)
            return reply("quotes")
        if has(r"^((yes|ok|confirm|do it|go ahead|agreed|proceed)[.! ]*)$"):
            return reply("deny")
        if has("how does|help$|what can|getting started|onboard|how do i|how to|^hi$|^hello"):
            return reply("help")
        if has(
            r"^((and |what about )?(that one|this one|why|more|next|show more|explain|details|that|the other one))[\s?.!]*$"
        ):
            return reply(previous or "unknown", page=int(has("more|next")))
        if not has(
            r"diesel|ago\b|lit[er]|\d\s*[lL]\b|supplier|supply|sourcing|who .*deliver|deliver by|fuel|access|compact|prepa|credit|budget|before|early|earliest|nearby|tomorrow|today|week|monday|tuesday|wednesday|thursday|friday|saturday|sunday|marketplace|hybrid|private|₦|per delivery|make it|change to|am\b|pm\b|standard|\d{4}-\d\d|tonnes?|gallons?|drums?"
        ):
            return reply(previous if previous and has("why|that|explain|same") else "unknown")
        i = reply("search")
        if has(r"\d\s*(?:ml|cl|kg|tons?\b)|(?:six|two|five|ten) hundred"):
            i.ambiguity = "litres"
        i.repeat = has("every |weekly|recurring|automatic")
        i.usual = has("usual supplier|regular supplier")
        if i.repeat:
            i.frequency = "weekly"
        if has("monthly|each month|every month") and "monthly budget" not in s:
            i.frequency = "monthly"
        if has("one.off|once"):
            i.frequency = "once"
        if has(r"credit|net ?\d+|postpay|pay later|cannot prepay|no prepay|can't prepay"):
            i.payment = "credit"
        elif has("prepay|prepaid|prepayment|upfront|in advance"):
            i.payment = "prepaid"
        if has("compact|narrow|small truck"):
            i.access = "compact"
        elif has("standard|normal access"):
            i.access = "standard"
        if has("private|only my|usual supplier only"):
            i.mode = "private"
        elif has("hybrid|include my|compare .*supplier"):
            i.mode = "hybrid"
        elif has("marketplace|open market"):
            i.mode = "marketplace"
        if has("earliest|soonest|fastest"):
            i.preference = "earliest"
        elif has("nearby|closest|nearest"):
            i.preference = "nearby"
        q = re.findall(r"(?<![\d.,])(\d[\d,]*k?)\s*(?:l(?:itre|iter)?s?)\b", s)
        if len(q) == 1 and 0 < amount(q[0]) <= 1000000:
            i.litres = amount(q[0])
        if (
            len(q) > 1
            or has(
                r"gallon|tonne|barrel|drum|cubic|usual amount|\d\.\d+\s*l|\d\s*(?:or|to|-)\s*\d+\s*l"
            )
            or q
            and not i.litres
        ):
            i.ambiguity = "litres"
            i.litres = None
        cash = re.search(
            r"(?:₦|ngn\s*|\bn(?=\d)|budget(?: of| is)?\s*|up to\s*)(\d[\d,]*k?)(?![\d,]|\s*l\b)", s
        )
        if cash:
            if 0 < amount(cash[1]) <= 1000000000 and not has(r"\d[.]\d+|million|per litre"):
                i.budget_kobo = amount(cash[1]) * 100
            else:
                i.ambiguity = "budget"
        if has("per delivery|each delivery|per order|per trip|per drop"):
            i.budget_unit = "delivery"
        elif has("per month|monthly budget|a month"):
            i.budget_unit = "month"
        try:
            d = calendar(s, today)
            if d:
                i.day = d.isoformat()
        except ValueError:
            i.ambiguity = "day"
        if has(
            "tomorrow.*today|today.*tomorrow|next week|later this|sometime|this weekend|next friday"
        ):
            i.ambiguity = "day"
        for m in re.finditer(
            r"\b(?:(from|between|after|by|until|before|to)\s+)?(\d{1,2})(?::(\d\d))?\s*(am|pm|wat)\b",
            s,
        ):
            h = int(m[2])
            minutes = int(m[3] or "0")
            if minutes >= 60 or h > 23 or m[4] != "wat" and not 1 <= h <= 12:
                i.ambiguity = "time"
                continue
            t = (h % 12 + (12 if m[4] == "pm" else 0) if m[4] != "wat" else h) * 60 + minutes
            if m[1] in ("from", "between", "after"):
                i.start = t
            elif t:
                i.end = t
        if (
            not i.end
            and has(r"(?:by|before|until) (?:[a-z]+|\d{1,2}\b)")
            and not has("by today|by tomorrow|by friday")
        ):
            i.ambiguity = "time"
        return i
