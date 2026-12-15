"""NGN simulation arithmetic. An adjustment never moves cash."""

from datetime import date, timedelta
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Input(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")


class ImportBill(Input):
    site: str
    reference: str = Field(pattern="^DEMO-[A-Z0-9]{1,24}$")
    amount_kobo: int = Field(gt=0, le=100000000000)
    issued: str
    due: str
    document: str = Field(pattern="^DEMO-[A-Z0-9]{3,24}$")
    history: str | None = None
    notice_day: str | None = None
    confirmed: Literal[True]


class ReportTransfer(Input):
    invoice: str
    reference: str = Field(pattern="^DEMO-[A-Z0-9]{6,24}$")
    kobo: int = Field(gt=0, le=100000000000)


class Clear(Input):
    transfer: str
    confirmed: Literal[True]


class Allocate(Input):
    invoice: str
    transfer: str
    kobo: int = Field(gt=0, le=100000000000)
    reverses: str | None = None


class ReviewAction(Input):
    action: Literal[
        "verify",
        "challenge",
        "quality",
        "evidence",
        "escalate",
        "independent",
        "propose",
        "accept",
        "reject",
        "close",
    ]
    kobo: int = Field(ge=0, le=100000000000, default=0)
    evidence: str = Field(default="", pattern="^(|DEMO-[A-Z0-9]{3,24})$")
    source: str = Field(default="", pattern="^(|DEMO-[A-Z0-9]{3,24})$")
    remedy: Literal["credit note", "no adjustment", "supplier top-up"] | None = None
    confirmed: Literal[True]


class Reminder(Input):
    site: str
    next_date: str | None
    litres: int = Field(gt=0, le=1000000)


class Subscription(Input):
    plan: Literal["Business", "Contracts"]
    month: str
    kobo: int = Field(gt=0, le=100000000)
    confirmed: Literal[True]


class Export(Input):
    site: str
    month: str
    confirmed: Literal[True]


class Balance(BaseModel):
    original: int
    paid: int
    credits: int
    disputed: int
    outstanding: int
    collectible: int
    refund: int
    late_days: int
    bucket: str


def balance(original, credits, paid, disputed, due, today):
    net = original - credits - paid
    days = max(0, (today - due).days) if net > 0 else 0
    return Balance(
        original=original,
        paid=paid,
        credits=credits,
        disputed=disputed,
        outstanding=max(0, net),
        collectible=max(0, net - disputed),
        refund=max(0, -net),
        late_days=days,
        bucket="current"
        if not days
        else "1–7"
        if days <= 7
        else "8–30"
        if days <= 30
        else "31–60"
        if days <= 60
        else "61+",
    )


def reminder_due(today: date, due: date, notice: str | None):
    if notice:
        return today == date.fromisoformat(notice)
    return today in {due + timedelta(days=n) for n in (-3, 0, 1)}


def fee(
    *,
    orders,
    fee,
    existing,
    dispute,
    accepted_l,
    disclosed,
    award_rate,
    imported=False,
    cancelled=False,
):
    if (
        not (orders and fee and disclosed and award_rate > 0)
        or existing
        or dispute
        or imported
        or cancelled
    ):
        return 0
    return accepted_l * award_rate


def monthly(rows):
    result = dict(
        ordered_l=0,
        accepted_l=0,
        billed_kobo=0,
        settled_kobo=0,
        settled_l=0,
        cases=0,
        disputed_kobo=0,
        collected_kobo=0,
        invoice_count=0,
        paid_on_time=0,
        imported_kobo=0,
    )
    for row in rows:
        if row.cancelled:
            continue
        b = row.balance
        result["ordered_l"] += row.ordered_l
        result["accepted_l"] += row.accepted_l
        if row.open_case:
            result["cases"] += 1
            result["disputed_kobo"] += b.disputed
        if not row.verified:
            continue
        result["invoice_count"] += 1
        result["billed_kobo"] += b.original - b.credits
        result["collected_kobo"] += min(b.paid, b.original - b.credits)
        if row.paid_on_time:
            result["paid_on_time"] += 1
        if row.origin == "imported":
            result["imported_kobo"] += b.original - b.credits
        elif not row.open_case and row.accepted_l and not b.outstanding:
            result["settled_kobo"] += b.original - b.credits
            result["settled_l"] += row.accepted_l
    litres = result["settled_l"]
    result["weighted_kobo"] = (result["settled_kobo"] + litres // 2) // litres if litres else None
    return result
