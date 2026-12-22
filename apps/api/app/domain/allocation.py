"""Exact integer apportionment for a documented single order and multiple receipts."""

from app.domain.close import HEADER, parse, require, summary


def apportion(total, weights):
    """Largest remainder. The caller supplies a stable destination order."""
    denominator = sum(weights)
    if not denominator:
        require(total == 0, "No eligible quantity to allocate this amount.")
        return [0] * len(weights)
    result = [total * w // denominator for w in weights]
    ranked = sorted(range(len(weights)), key=lambda i: -(total * weights[i] % denominator))
    for i in ranked[: total - sum(result)]:
        result[i] += 1
    return result


def portions(source, drops, costs, month):
    weights = [d.weight for d in drops]
    shares = [None] * len(drops)
    if costs is not None:
        require(all(0 <= x <= 10**13 for x in costs), "Check documented cost amounts.", 422)
        shares = [list(row) for row in zip(*(apportion(x, weights) for x in costs), strict=True)]
    if not source:
        require(
            costs is not None
            and all(not (d.ordered or d.accepted or d.billed or d.receipt) for d in drops),
            "Provide the order row or allocate costs without delivery details.",
            422,
        )
        return [None] * len(drops), shares
    require("\n" not in source and "\r" not in source, "Use one aggregate order line.", 422)
    base = parse(HEADER + "\n" + source, month)[0]
    require(
        base["receipt"] == "MULTI"
        and len({d.receipt for d in drops}) == len(drops)
        and all(
            d.receipt
            and d.receipt != "MULTI"
            and d.ordered
            and d.billed
            and d.accepted <= d.ordered
            for d in drops
        ),
        "Use MULTI on the order and distinct destination receipts with valid litres.",
        422,
    )
    units = [d.ordered for d in drops]
    require(
        sum(units) == base["ordered_l"]
        and sum(d.accepted for d in drops) == base["accepted_l"]
        and sum(d.billed for d in drops) == base["billed_l"],
        "Ordered, accepted and billed litres must each match their control total.",
    )
    rows = [
        dict(
            base,
            receipt=d.receipt,
            ordered_l=d.ordered,
            accepted_l=d.accepted,
            billed_l=d.billed,
            credit_kobo=0,
            paid_kobo=0,
        )
        for d in drops
    ]
    for key in ("po_freight", "po_tax", "freight", "tax"):
        for r, value in zip(rows, apportion(base[key], units), strict=True):
            r[key] = value
    # Unresolved variances cannot receive settlement. Credits cannot exceed the variance.
    matches = summary(dict(rows=rows, month=month, phase="open", offsets=[])).matches
    for field, amounts in (
        ("credit", [m.disputed for m in matches]),
        ("payment", [m.collectible for m in matches]),
    ):
        key = "credit_kobo" if field == "credit" else "paid_kobo"
        require(base[key] <= sum(amounts), "Review overpayment or excess credit before allocation.")
        for r, value in zip(rows, apportion(base[key], amounts), strict=True):
            r[key] = value
            if not value:
                r[field] = "-"
    return rows, shares
