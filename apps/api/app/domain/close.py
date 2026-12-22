"""Strict diesel history template. Money is integer kobo. A line is one complete PO."""

import calendar
import hashlib
import json
import re
from datetime import date

from fastapi import HTTPException
from pydantic import BaseModel

HEADER = (
    "vendor,terms,po,award,ordered_l,rate_kobo,po_freight,po_tax,receipt,accepted_l,"
    "invoice,billed_l,billed_rate,freight,tax,due,payment,paid_kobo,credit,credit_kobo"
)
COLUMNS = HEADER.split(",")
REF = r"[A-Z][A-Z0-9-]{1,29}"


def require(ok, message, status=409):
    if not ok:
        raise HTTPException(status, message)


def fingerprint(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def period(value):
    require(re.fullmatch(r"20[0-9]{2}-(0[1-9]|1[0-2])", value), "Select a valid month.", 422)
    return date.fromisoformat(value + "-01")


def parse(raw, month):
    lines = raw.removeprefix("\ufeff").strip("\r\n").splitlines()
    sep = "\t" if lines and "\t" in lines[0] else ","
    require(
        2 <= len(lines) <= 6 and lines[0].split(sep) == COLUMNS,
        "Use the diesel template header and one to five complete rows.",
        422,
    )
    rows = []
    for index, line in enumerate(lines[1:], 2):
        cells = line.split(sep)
        msg = f"Row {index} · "
        require(len(cells) == len(COLUMNS), msg + "Check column count.", 422)
        row = {}
        for key, value in zip(COLUMNS, cells, strict=True):
            if key in ("vendor", "terms", "po", "receipt", "invoice", "payment", "credit"):
                require(
                    (key in ("payment", "credit") and value == "-") or re.fullmatch(REF, value),
                    msg + "Use uppercase document references in " + key + ".",
                    422,
                )
            elif key in ("award", "due"):
                try:
                    value = date.fromisoformat(value).isoformat()
                except ValueError:
                    require(False, msg + "Invalid date in " + key + ".", 422)
            else:
                limit = 1000000 if key.endswith("_l") else 10000000 if "rate" in key else 10**13
                require(
                    re.fullmatch(r"[0-9]{1,14}", value) and int(value) <= limit,
                    msg + "Invalid litres or kobo in " + key + ".",
                    422,
                )
                value = int(value)
            row[key] = value
        require(
            row["award"][:7] == month and row["due"] >= row["award"],
            msg + "Check award period and due date.",
            422,
        )
        require(
            all(row[k] > 0 for k in ("ordered_l", "billed_l", "rate_kobo", "billed_rate"))
            and row["accepted_l"] <= row["ordered_l"],
            msg + "Check quantities and rates.",
            422,
        )
        for ref, key in (("credit", "credit_kobo"), ("payment", "paid_kobo")):
            require((row[ref] != "-") == bool(row[key]), msg + "Check " + ref + " evidence.", 422)
        rows.append(row)
    return rows


def identities(row):
    # One allocation per document in this template, even across sites and periods.
    return [
        f"{row['vendor']}/{k}/{row[k]}"
        for k in ("po", "receipt", "invoice", "credit", "payment")
        if row[k] != "-"
    ]


class CloseMatch(BaseModel):
    source: str
    evidence: str
    ordered: int
    accepted: int
    billed: int
    outstanding: int
    disputed: int
    collectible: int
    ageing: str
    benefit: int
    explanation: str


class CloseSummary(BaseModel):
    matches: list[CloseMatch]
    reserved: int
    billed: int
    paid: int
    credited: int
    outstanding: int
    disputed: int
    collectible: int
    overdue: int
    proposed: int
    recognised: int
    net: int | None
    compared: int


def summary(state):
    end = period(state["month"])
    end = end.replace(day=calendar.monthrange(end.year, end.month)[1])
    matches = []
    compared = overdue = 0
    baseline = state.get("baseline")
    for r in state["rows"]:
        ordered = r["ordered_l"] * r["rate_kobo"] + r["po_freight"] + r["po_tax"]
        accepted = r["accepted_l"] * r["rate_kobo"] + r["po_freight"] + r["po_tax"]
        billed = r["billed_l"] * r["billed_rate"] + r["freight"] + r["tax"]
        credit = r["credit_kobo"]
        outstanding = billed - credit - r["paid_kobo"]
        require(outstanding >= 0, "Excess settlement or credit needs manual allocation.")
        variance = billed - accepted
        require(0 <= credit <= max(0, variance), "Applied credit exceeds the evidenced correction.")
        require(variance >= 0, "Underbilling or missing evidence needs review before import.")
        different = [
            k
            for k, v, w in (
                ("rate", r["billed_rate"], r["rate_kobo"]),
                ("quantity", r["billed_l"], r["accepted_l"]),
                ("tax", r["tax"], r["po_tax"]),
                ("freight", r["freight"], r["po_freight"]),
            )
            if v != w
        ]
        require(not different or variance > 0, "Offsetting mismatches require a corrected line.")
        disputed = min(outstanding, variance - credit)
        require(variance - credit == disputed, "Possible overpayment requires a separate case.")
        collectible = outstanding - disputed
        days = (end - date.fromisoformat(r["due"])).days
        ageing = next(
            label
            for limit, label in (
                (0, "Current"),
                (7, "1–7"),
                (30, "8–30"),
                (60, "31–60"),
                (10**6, "61+"),
            )
            if days <= limit
        )
        if days > 0:
            overdue += collectible
        benefit = credit
        why = "Matched · no comparable baseline"
        if different:
            why = "Review " + ", ".join(different) + " · applied credit only"
        elif baseline and baseline["date"] < r["award"] and baseline["terms"] == r["terms"]:
            benefit = (baseline["rate"] - r["rate_kobo"]) * r["accepted_l"]
            compared += 1
            why = "Comparable rate × accepted litres · identical tax and freight basis"
        matches.append(
            CloseMatch(
                source=r["vendor"] + "/" + r["invoice"],
                evidence=" · ".join(
                    r[k]
                    for k in ("terms", "po", "receipt", "invoice", "payment", "credit")
                    if r[k] != "-"
                ),
                ordered=ordered,
                accepted=accepted,
                billed=billed,
                outstanding=outstanding,
                disputed=disputed,
                collectible=collectible,
                ageing=ageing,
                benefit=benefit,
                explanation=why,
            )
        )
    proposed = sum(m.benefit for m in matches) - sum(x["amount"] for x in state["offsets"])
    closed = state["phase"] in ("closed", "reopening")
    realised = proposed if closed else 0
    costs = state.get("costs")
    return CloseSummary(
        matches=matches,
        reserved=sum(m.ordered for m in matches),
        billed=sum(m.billed for m in matches),
        paid=sum(r["paid_kobo"] for r in state["rows"]),
        credited=sum(r["credit_kobo"] for r in state["rows"]),
        outstanding=sum(m.outstanding for m in matches),
        disputed=sum(m.disputed for m in matches),
        collectible=sum(m.collectible for m in matches),
        overdue=overdue,
        proposed=proposed,
        recognised=realised,
        net=realised - sum(costs) if closed and costs is not None else None,
        compared=compared,
    )
