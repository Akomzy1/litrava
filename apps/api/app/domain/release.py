"""Exercise a documented decision without ever enabling a live channel."""

from app.domain.eligibility import reviewed

CHANNELS = ("pwa", "assistant", "api", "operations", "scheduler")
ALWAYS_BLOCKED = ("supplier_billing", "matching_fee", "commission", "fees")


def probe(channel, scope, versions, now, observe):
    # First resolve the latest decision for this entity and activity. Narrower
    # revisions of that decision supersede the old footprint in this drill.
    if channel not in CHANNELS:
        raise ValueError("Unknown local adapter")
    record = max(versions, key=lambda r: r["revision"], default=None)
    cleared = bool(
        record
        and record.get("simulation")
        and record.get("reason")
        and scope["activity"] not in ALWAYS_BLOCKED
        and reviewed(record, scope, now)
    )
    if not cleared:
        observe(channel, scope["activity"], record and record["revision"])
    return dict(
        scope_reviewed=cleared,
        live=False,
        replay=False,
        explanation="Rehearsal only. No live permissions."
        if cleared
        else "Blocked. Obtain a current, signed decision for this exact scope.",
    )
