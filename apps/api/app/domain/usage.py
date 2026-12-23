"""Buyer operating evidence only. Integer litres and kobo, never financial postings."""

from calendar import monthrange
from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.domain.close import require

Code = Annotated[str, Field(pattern=r"^[A-Z][A-Z0-9-]{1,23}$")]
Quantity = Annotated[int, Field(ge=0, le=10**7)]
Positive = Annotated[int, Field(gt=0, le=10**7)]


class UsageEvidence(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    reference: Code
    owner: Code

    @field_validator("*")
    @classmethod
    def aliases_only(cls, value, info):
        if (
            isinstance(value, str)
            and info.field_name not in ("when", "destination")
            and sum(c.isdigit() for c in value) > 8
        ):
            raise ValueError("Use fictional aliases only.")
        return value


class Plant(UsageEvidence):
    kind: Literal["plant"]
    tank: Code
    generator: Code
    opening: Quantity | None
    received: Quantity | None
    issues: Quantity | None
    closing: Quantity | None
    tolerance: Quantity
    reserve: Quantity
    lead: Quantity
    fuel: Quantity | None
    hours: Quantity | None
    output: Quantity | None
    rate: Positive | None
    limit: Positive | None
    meter: Quantity | None
    service: Quantity | None
    dip_verified: bool
    allocation_verified: bool
    output_verified: bool
    meter_reset: bool


class Swipe(UsageEvidence):
    kind: Literal["card"]
    token: str = Field(pattern=r"^DEMO-[A-Z]{2}-[0-9]{4}$")
    vehicle: Code
    driver: Code
    shift: Code
    station: Code
    when: str = Field(pattern=r"^20[0-9]{2}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}$")
    quantity: Positive
    capacity: Positive
    spend: int = Field(gt=0, le=10**11)
    ceiling: int = Field(gt=0, le=10**11)
    start: Quantity | None
    end: Quantity | None
    receipt: Code | None
    proof: Code | None
    full_interval: bool
    exception: Literal["none", "cash", "override", "reset"]


class Movement(UsageEvidence):
    kind: Literal["transfer"]
    destination: str = Field(pattern="^[0-9a-f-]{36}$")
    tank: Code
    receiving: Code
    amount: Positive
    dispatch: Code
    acceptance: Code


class UsageReview(UsageEvidence):
    kind: Literal["review"]
    target: Code
    step: Literal["escalate", "resolve", "appeal"]
    reason: Literal[
        "measurement",
        "timing",
        "missing record",
        "maintenance",
        "confirmed adjustment",
        "other evidence",
    ]


class UsageResult(BaseModel):
    flags: list[str]
    metrics: dict[str, float | None]
    notes: list[str]


def plant(x, month, movements, prior=None):
    days = monthrange(int(month[:4]), int(month[5:]))[1]
    incoming = sum(m["amount"] for m in movements if m["direction"] == "in")
    outgoing = sum(m["amount"] for m in movements if m["direction"] == "out")
    flags = []
    m = dict(
        transfer_in=incoming,
        transfer_out=outgoing,
        expected=None,
        variance=None,
        litres_hour=None,
        kobo_kwh=None,
        cover_days=None,
        review_days=None,
        service_hours=None,
    )
    notes = [
        "Stock uses accepted receipts and authorised issues. Transfers are movements, not consumption.",
        "Fuel cost uses the entered inventory rate. Excludes capital and non-fuel costs.",
    ]
    if x.dip_verified and None not in (x.opening, x.received, x.issues, x.closing):
        m["expected"] = x.opening + x.received + incoming - outgoing - x.issues
        m["variance"] = m["expected"] - x.closing
        if abs(m["variance"]) > x.tolerance:
            flags.append(
                "Stock outside tolerance. Check dip accuracy, transfer timing and issue records."
            )
        if prior is not None and x.opening != prior:
            flags.append("Opening differs from the preceding closing dip.")
        if x.issues and abs(m["variance"]) <= x.tolerance and (prior is None or prior == x.opening):
            cover = max(0, x.closing - x.reserve) * days / x.issues
            m.update(cover_days=round(cover, 2), review_days=round(max(0, cover - x.lead), 2))
            if cover <= x.lead:
                flags.append("Review replenishment timing with procurement.")
        else:
            notes.append("Forecast withheld until usage and stock reconcile.")
    else:
        flags.append("Missing or unreliable stock evidence. Verify measurements.")
    if x.fuel is not None and x.issues is not None:
        require(x.fuel <= x.issues, "Generator usage exceeds authorised issues.", 422)
    supported = (
        x.allocation_verified and x.issues is not None and x.fuel is not None and not x.meter_reset
    )
    require(x.hours is None or x.hours <= days * 24, "Runtime exceeds the period.", 422)
    if supported and x.hours and x.fuel:
        m["litres_hour"] = round(x.fuel / x.hours, 2)
        if x.limit and x.fuel > x.limit * x.hours:
            flags.append("Consumption above the documented limit. Review load and service records.")
    else:
        flags.append("Runtime or fuel allocation needs verification.")
    if supported and x.fuel and x.hours and x.output_verified and x.output and x.rate:
        m["kobo_kwh"] = round(x.rate * x.fuel / x.output, 2)
    else:
        notes.append(
            "Cost per kWh unavailable without aligned fuel cost, hours and metered output."
        )
    if x.meter is not None and x.service is not None and not x.meter_reset:
        require(x.hours is None or x.meter >= x.hours, "Check the cumulative hour meter.", 422)
        m["service_hours"] = x.service - x.meter
        if x.service <= x.meter:
            flags.append("Maintenance due. Check the service log.")
    else:
        flags.append("Verify the hour meter and service schedule.")
    return UsageResult(metrics=m, flags=flags, notes=notes)


def swipe(x, month, earlier):
    try:
        at = datetime.fromisoformat(x.when)
    except ValueError:
        require(False, "Check the transaction time.", 422)
    require(x.when[:7] == month, "Use the statement month in Lagos.", 422)
    flags = []
    if not x.receipt or not x.proof or x.receipt == x.proof:
        flags.append("Check the receipt against independent vehicle evidence.")
    if x.quantity > x.capacity:
        flags.append("Recorded litres exceed tank capacity.")
    if x.spend > x.ceiling:
        flags.append("Statement amount exceeds the approved limit.")
    if x.exception != "none":
        flags.append("Review " + x.exception + " against the authorised issue.")
    if x.exception == "override" and any(
        a["exception"] == "override" and a["driver"] == x.driver for a in earlier
    ):
        flags.append("Repeated override for this driver.")
    if any(
        a["token"] == x.token
        and abs((at - datetime.fromisoformat(a["when"])).total_seconds()) <= 900
        for a in earlier
    ):
        flags.append("Nearby swipes on the same token. Check for a repeated charge.")
    distance = None
    if x.start is not None and x.end is not None and x.end > x.start and x.exception != "reset":
        distance = x.end - x.start
        if any(
            a["vehicle"] == x.vehicle
            and a["start"] is not None
            and a["end"] is not None
            and max(a["start"], x.start) < min(a["end"], x.end)
            for a in earlier
        ):
            flags.append("Overlapping mileage interval.")
    else:
        flags.append("Odometer distance is missing, non-positive or reset.")
    if not x.full_interval:
        flags.append("Incomplete refill interval. Reconcile missing or partial fills.")
    metrics = dict(distance_km=distance, km_litre=None, litres_100km=None, kobo_km=None)
    if not flags:
        metrics.update(
            km_litre=round(distance / x.quantity, 2),
            litres_100km=round(100 * x.quantity / distance, 2),
            kobo_km=round(x.spend / distance, 2),
        )
    return UsageResult(
        metrics=metrics,
        flags=flags,
        notes=[
            "A swipe alone cannot prove receipt. Review shift, station, time and independent records."
        ],
    )
