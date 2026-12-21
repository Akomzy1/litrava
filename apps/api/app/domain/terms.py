"""Commercial rehearsal only. A passing clause check cannot enable an order."""

from datetime import date
from typing import Literal, Self
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator


class StrictInput(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


ORIGINALS = {
    "DEMO AGO / Existing terms / Payment is due 30 days after delivery. Prepayment is not permitted.": "net30",
    "DEMO AGO / Existing terms / Prepayment to the independent supplier is required.": "prepaid",
    "DEMO AGO / Unsupported terms / LitravaEnergies is named as the carrier.": "platform",
}


class Terms(StrictInput):
    site: str
    basis: Literal["existing", "new", "standard", "attachment"]
    start: str
    end: str
    indefinite: bool
    renewal: Literal["manual", "review"]
    notice_days: int = Field(ge=0, le=365)
    pricing: Literal["fresh quote", "fixed", "reference formula"]
    unit_kobo: int = Field(ge=0, le=100000000)
    delivery_kobo: int = Field(ge=0, le=100000000000)
    minimum_l: int = Field(ge=1, le=1000000)
    payment: Literal["prepaid", "net15", "net30", "net45", "net60", "net90", "custom", "either"]
    due_days: int = Field(0, ge=0, le=365)
    formula: str = Field("", max_length=100, pattern=r"^[A-Za-z0-9 +*/.()%_-]*$")
    deposit_kobo: int = Field(0, ge=0, le=100000000000)
    penalty_kobo: int = Field(0, ge=0, le=100000000000)
    rebate_kobo: int = Field(0, ge=0, le=100000000000)
    credit_limit_kobo: int = Field(ge=0, le=100000000000)
    exclusive: bool
    exception: Literal["none", "written release required"]
    performance: Literal["supplier delivery", "platform supply", "verification waiver"]
    remedy: Literal["replacement", "refund"]
    dispute: Literal["direct review", "mediation"]
    original: str = Field(max_length=300)
    confirmed: Literal[True]

    @model_validator(mode="after")
    def valid(self) -> Self:
        if str(UUID(self.site)) != self.site or date.fromisoformat(
            self.start
        ) >= date.fromisoformat(self.end):
            raise ValueError("Invalid site or dates")
        if (self.pricing == "fixed") != (self.unit_kobo > 0):
            raise ValueError("Only fixed terms have a positive unit price")
        if self.payment == "prepaid" and self.credit_limit_kobo:
            raise ValueError("No credit for prepaid terms")
        if (self.payment == "custom") != bool(self.due_days):
            raise ValueError("Specify days only for a custom due rule")
        if self.formula and self.pricing != "reference formula":
            raise ValueError("Select reference formula first")
        if self.basis == "standard" and (
            self.deposit_kobo or self.penalty_kobo or self.rebate_kobo
        ):
            raise ValueError("Use negotiated terms for adjustments")
        if self.basis == "attachment":
            if self.original.rstrip("\r\n") not in ORIGINALS:
                raise ValueError("Use an approved synthetic text fixture")
        elif self.original:
            raise ValueError("Unexpected attachment")
        if self.basis == "standard" and (
            self.payment != "prepaid" or self.exclusive or self.pricing != "fresh quote"
        ):
            raise ValueError("Standard terms require non-exclusive prepaid quotes")
        return self


class Trial(StrictInput):
    site: str
    mode: Literal["private", "marketplace", "backup"]
    litres: int = Field(ge=1, le=1000000)


def restriction(t: Terms, today: date):
    if today < date.fromisoformat(t.start):
        return "Effective date is in the future. Wait until the agreed start."
    if today >= date.fromisoformat(t.end):
        return (
            "Review due. Confirm a new version."
            if t.indefinite
            else "Agreement expired. Review renewal."
        )
    source = ORIGINALS.get(t.original.rstrip("\r\n"))
    if source == "platform" or t.performance == "platform supply":
        return "Physical supply clause names the platform. The independent supplier must supply and deliver."
    if t.performance == "verification waiver":
        return "Mandatory verification cannot be waived. Refer the clause for review."
    if source and source != t.payment:
        return (
            "Payment clauses conflict with the original. Correct the summary and confirm it again."
        )
    if t.payment == "custom" or t.payment.startswith("net") and t.payment != "net30":
        days = t.due_days or int(t.payment[3:])
        return f"Net {days} terms are records only. A bilateral prepaid amendment is required."
    if t.deposit_kobo or t.penalty_kobo or t.rebate_kobo:
        return "Negotiated adjustments are records only. Review a new version before ordering."
    if t.payment == "net30":
        return "Net 30 requires credit. Keep the original due date. Both parties must agree any prepaid amendment."
    if t.pricing == "reference formula":
        return "Price formula has no current agreed reference. Confirm the reference before proceeding."
    return None


def trial_reason(t: Terms, today: date, trial: Trial):
    if t.exclusive and trial.mode != "private":
        return "Exclusivity prevents marketplace and backup requests. Obtain a verified release or amend the clause."
    if reason := restriction(t, today):
        return reason
    if trial.litres < t.minimum_l:
        return f"Minimum volume is {t.minimum_l:,} L. Review the quantity."
    return None
