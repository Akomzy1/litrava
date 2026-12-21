"""Simulation decisions only. A rehearsal result never grants authority to trade."""

CHECKS = ("identity", "operator", "insurance", "bank", "vehicle", "driver", "meter")
SCOPE = ("entity", "activity", "product", "customer_type", "territory", "fee_basis")


def reviewed(decision, scope, now):
    if scope.get("activity") in ("fees", "supplier_billing", "commission", "matching_fee"):
        return False
    if not decision or any(not scope.get(k) or scope[k] != decision.get(k) for k in SCOPE):
        return False
    if (
        not all(
            decision.get(k)
            for k in (
                "authority",
                "founder",
                "counsel",
                "evidence",
                "conditions",
                "decided_at",
                "review_at",
            )
        )
        or not decision["decided_at"] <= now < decision["review_at"]
    ):
        return False
    if decision["outcome"] == "outside_scope":
        return True
    return bool(
        decision["outcome"] == "permit"
        and decision.get("permit_ref")
        and decision.get("permit_until")
        and now < decision["permit_until"]
    )


def block_reason(area, credentials, now):
    if area["suspended"]:
        return "Supplier suspended"
    if not (area["enabled"] and area["valid_from"] <= now < area["valid_to"]):
        return "Area unavailable or awaiting review"
    for subject in (*CHECKS, "permit"):
        target = area["zone_id"] if subject == "permit" else None
        record = next(
            (
                c
                for c in credentials
                if c["subject"] == subject
                and c["zone_id"] == target
                and c["product"] == area["product"]
                and c["activity"] == area["activity"]
            ),
            None,
        )
        if not record or record["decision"] != "verified" or not record["evidence"]:
            return subject.title() + " needs verification"
        if not record["reviewed_at"] <= now < record["valid_to"]:
            return subject.title() + " expired or not yet valid"
    return None
