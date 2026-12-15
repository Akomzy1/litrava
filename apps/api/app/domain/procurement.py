"""Pure simulated AGO rules. No transaction or award capability."""

from datetime import datetime, timedelta, timezone
from itertools import groupby
from typing import Literal, Self
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

WAT = timezone(timedelta(hours=1))
Money = int


def instant(value: str) -> datetime:
    t = datetime.fromisoformat(value)
    if t.tzinfo is None:
        raise ValueError("Timestamp must include its offset")
    return t.astimezone(timezone.utc)


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Plan(Strict):
    site: str
    litres: int = Field(ge=1, le=1000000)
    access: Literal["standard", "compact"]
    recipient: Literal["Site contact", "Facilities desk", "Household owner"]
    frequency: Literal["once", "weekly", "monthly"]
    payment: Literal["prepaid", "credit"]
    mode: Literal["private", "marketplace", "hybrid"]
    preference: Literal["none", "nearby", "earliest"]
    budget_kobo: int | None = Field(ge=1, le=100000000000)
    budget_unit: Literal["delivery", "month"] | None
    earliest: str
    deadline: str
    replies_by: str
    benchmark: bool

    @model_validator(mode="after")
    def fields_valid(self) -> Self:
        if str(UUID(self.site)) != self.site:
            raise ValueError("Check the site")
        if self.budget_kobo and not self.budget_unit:
            raise ValueError("Choose the budget period")
        start, end, close = map(instant, (self.earliest, self.deadline, self.replies_by))
        if not close < start < end or start.astimezone(WAT).date() != end.astimezone(WAT).date():
            raise ValueError("Choose a same-day WAT window after the reply deadline")
        return self


class Publish(Strict):
    replacement: bool = False
    plan: Plan
    review: str = Field(pattern="^[a-f0-9]{64}$")
    recipients: list[str] = Field(min_length=1, max_length=12)
    confirmed: Literal[True]


class Bid(Strict):
    unit_kobo: int = Field(ge=1, le=100000000)
    delivery_kobo: int = Field(ge=0, le=100000000000)
    additional_kobo: int = Field(ge=0, le=100000000000)
    arrival: str
    expires: str
    stock: Literal[True]
    tax_included: Literal[True]

    @model_validator(mode="after")
    def valid_dates(self) -> Self:
        if instant(self.expires) > instant(self.arrival):
            raise ValueError("Quote expiry must precede delivery")
        return self


class Offer(BaseModel):
    id: UUID
    supplier: UUID
    name: str
    existing: bool
    revision: int
    submitted_at: datetime
    unit_kobo: int
    delivery_kobo: int
    additional_kobo: int
    total_kobo: int
    delivered_unit_kobo: int
    arrival: datetime
    expires: datetime
    otif: int | None
    resolved: int
    reason: str | None


def reason(plan: Plan, arrival: datetime, expires: datetime, total: int, now: datetime):
    if expires <= now:
        return "Quote expired. Request a fresh offer."
    if arrival < instant(plan.earliest) or arrival > instant(plan.deadline):
        return "Outside the delivery window."
    if plan.budget_kobo and total > plan.budget_kobo:
        return "Over the delivered budget."
    return None


def rank(offers: list[Offer]) -> list[Offer]:
    eligible = sorted((o for o in offers if not o.reason), key=lambda o: o.total_kobo)
    ranked = []
    for _, group in groupby(eligible, key=lambda o: o.total_kobo):
        tied = list(group)
        history = all(o.resolved >= 10 and o.otif is not None for o in tied)
        ranked.extend(
            sorted(
                tied,
                key=lambda o: (-o.otif if history else 0, o.arrival, o.submitted_at, str(o.id)),
            )
        )
    return ranked


def thin_supply(mode: str, count: int, opened: datetime, now: datetime):
    return mode != "private" and count == 1 and now >= opened + timedelta(minutes=15)
