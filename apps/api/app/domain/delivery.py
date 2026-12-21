"""Strict local booking commands. Timestamps are converted to UTC at the boundary."""

from datetime import timedelta
from typing import Literal

from pydantic import Field

from app.domain.procurement import Strict, instant

CONFIRM_TIME = timedelta(minutes=5)
REVIEW_TIME = timedelta(minutes=2)


class Award(Strict):
    review_token: str = Field(pattern=r"^[0-9a-f]{64}$")
    offer: str
    revision: int = Field(ge=1)
    total_kobo: int = Field(gt=0)
    replacement: bool
    confirmed: Literal[True]


class Stock(Strict):
    available: Literal[True]
    dispatch_by: str


class Stop(Strict):
    reason: Literal[
        "buyer withdrawal", "stock unavailable", "missed dispatch", "vehicle unavailable"
    ]


class Assignment(Strict):
    team: Literal["Crew A", "Crew B"]


class Transfer(Strict):
    reference: str = Field(pattern="^DEMO-[A-Z0-9]{6,24}$")
    amount_kobo: int = Field(gt=0, le=200000000000000)
    payee: str


class Reconcile(Strict):
    decision: Literal["received", "contested", "resolved with buyer", "accept resolution"]


class Departure(Strict):
    action: Literal["depart", "update"]
    eta: str


class Ticket(Strict):
    action: Literal["ticket"]
    ticket: str = Field(pattern="^METER-[A-Z0-9]{4,20}$")
    reported_l: int = Field(ge=0, le=1000000)


class Acceptance(Strict):
    final: bool = True
    rejected_l: int = Field(default=0, ge=0, le=1000000)
    accepted_l: int = Field(ge=0, le=1000000)
    issue: Literal["none", "quantity", "quality", "other"]
    evidence: str = Field(pattern="^(|DEMO-[A-Z0-9]{4,20})$")
    confirmed: Literal[True]


def released(status, payment):
    return status in ("cancelled", "expired") and payment in ("unpaid", "resolved")


def due_notices(status, payment, details, now):
    if status == "booked" and now >= instant(details["dispatch_by"]):
        yield "Dispatch deadline missed"
    if payment == "reported" and now >= instant(details["reported_at"]) + timedelta(minutes=15):
        yield "Payment confirmation overdue"
    if status == "awaiting_receipt" and now >= instant(details["ticket_at"]) + timedelta(
        minutes=15
    ):
        yield "Recipient response overdue"


def check_time(value):
    try:
        return instant(value)
    except (ValueError, OverflowError):
        return None
