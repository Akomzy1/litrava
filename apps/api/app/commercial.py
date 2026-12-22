"""Buyer capability grants are separate from trading and release permission."""

import json
from datetime import timedelta
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import text

from app import procurement as p
from app.config import ROOT

PLANS = json.loads((ROOT / "fixtures/buyer_policy.json").read_text(encoding="utf8"))["buyerPlans"]


POLICY = json.loads((ROOT / "fixtures/access_policy.json").read_text(encoding="utf8"))
TRIALS = POLICY["trialDays"]
LABELS = {
    "basic": "Free",
    "business": "Business",
    "enterprise": "Enterprise",
    "enterprise_plus": "Enterprise Plus",
}


def supplier_charge(**_legacy):
    return 0


def review_legacy(conn):
    # No fee scheduler exists in M0–6. Aggregate only, never rewrite old postings.
    return dict(
        conn.execute(
            text("""
        SELECT count(*) AS historic_entries, count(*) FILTER(WHERE e.kobo>0) AS flagged,
            count(DISTINCT b.supplier) FILTER(WHERE e.kobo>0) AS affected_suppliers,
            (SELECT count(*) FROM plan_trials) AS archived_trials,
            has_table_privilege('litrava_api','match_entries','INSERT') AS legacy_writer
        FROM match_entries e JOIN bills b ON b.id=e.bill
    """)
        )
        .mappings()
        .one()
    )


def reject(reason="Buyer plan access unavailable.", status=403):
    raise HTTPException(status, reason)


def lock(conn, a):
    if a["kind"] != "buyer":
        reject()
    conn.execute(
        text("SELECT pg_advisory_xact_lock(hashtextextended(:key,17))"),
        {"key": "software/" + str(a["org"])},
    )


def revision(conn, a):
    return conn.scalar(
        text("SELECT coalesce(max(version),0) FROM software_events WHERE organisation=:org"),
        {"org": a["org"]},
    )


def history(conn, a):
    if a["kind"] != "buyer":
        return []
    return (
        conn.execute(
            text("SELECT * FROM software_terms WHERE organisation=:org ORDER BY started,version"),
            {"org": a["org"]},
        )
        .mappings()
        .all()
    )


def resolve(rows, now):
    active = [
        r
        for r in rows
        if r["status"] in ("trial", "pilot", "paid")
        and r.get("confirmed_at")
        and r["confirmed_at"] <= now
        and r["started"] <= now < r["expires"]
    ]
    return active[0] if len(active) == 1 and rights(active[0], now) else None


def current(conn, a, month=None, *, now=None):
    # Reporting months never authorise access. Take time after waiting for the org lock.
    if a["kind"] != "buyer":
        return None
    lock(conn, a)
    rows = history(conn, a)
    return resolve(rows, now or p.clock())


def rights(row, now):
    if (
        not row
        or row["status"] not in ("trial", "pilot", "paid")
        or not (
            row.get("confirmed_at")
            and row["confirmed_at"] <= now
            and row["started"] <= now < row["expires"]
        )
    ):
        return set()
    name = row["plan"]
    if name not in PLANS or name == "basic":
        return set()
    spec = PLANS[name]
    if name == "enterprise_plus":
        if (
            not row.get("contract_ref")
            or row["status"] == "trial"
            or not all(
                isinstance(row.get(k), int) and row[k] > 0 for k in ("site_limit", "seat_limit")
            )
        ):
            return set()
    elif row["status"] == "pilot" or (row.get("site_limit"), row.get("seat_limit")) != (
        spec["sites"],
        spec["users"],
    ):
        return set()
    features = set(spec["capabilities"])
    while "inherits" in spec:
        spec = PLANS[spec["inherits"]]
        features.update(spec["capabilities"])
    return features


def scoped(conn, a, member, site):
    grant = conn.execute(
        text("""
        SELECT m.user_id,g.location_id FROM memberships m
        JOIN permitted_grants g ON g.member_id=m.id AND g.organisation_id=m.organisation_id
        WHERE m.id=:member AND m.organisation_id=:org AND g.site_id=:site
          AND NOT m.invited AND m.revoked_at IS NULL AND EXISTS (
            SELECT 1 FROM permitted_grants WHERE member_id=:actor AND site_id=:site)
    """),
        dict(member=member, org=a["org"], site=site, actor=a["member"]),
    ).first()
    if not grant:
        reject()
    return grant


def record(conn, a, action, term=None, extra=None):
    version = revision(conn, a) + 1
    conn.execute(
        text("""INSERT INTO software_events
        SELECT :org,:version,:actor,:action,:now, jsonb_build_object(
        'term',(SELECT to_jsonb(t) FROM software_terms t WHERE t.id=:id AND t.organisation=:org),
        'detail',CAST(:detail AS jsonb))"""),
        dict(
            org=a["org"],
            version=version,
            actor=a["member"],
            action=action,
            now=p.clock(),
            id=term,
            detail=json.dumps(extra or {}),
        ),
    )
    return version


def schedule(conn, row, now):
    for days in [*POLICY["subscriptionReminderDaysBeforeEnd"], 0]:
        due = row["expires"] - timedelta(days=days)
        if due > max(now, row["started"]):
            conn.execute(
                text("""INSERT INTO software_notices VALUES(:term,:days,:due)
                ON CONFLICT DO NOTHING"""),
                dict(term=row["id"], days=days, due=due),
            )


def issue(conn, a, plan, status, start, end, channel, contract=None):
    lock(conn, a)
    now = p.clock()
    if a["role"] != "admin" or plan not in LABELS or plan == "basic":
        reject()
    grant = scoped(conn, a, a["member"], a["site_id"])
    rows = history(conn, a)
    if status == "trial" and (
        plan not in TRIALS
        or end - start != timedelta(days=TRIALS[plan])
        or any(r["plan"] == plan and r["channel"] in ("trial", "legacy") for r in rows)
    ):
        reject("This trial is unavailable.", 409)
    if status == "pilot" and (
        plan != "enterprise_plus" or any(r["channel"] == "pilot" for r in rows)
    ):
        reject("A pilot requires separate approval.", 409)
    if end <= max(now, start) or any(
        r["status"] in ("paid", "trial", "pilot", "pending")
        and r["started"] < end
        and r["expires"] > start
        for r in rows
    ):
        reject("Check term dates and existing commitments.", 409)
    spec = PLANS[plan]
    if plan == "enterprise_plus":
        if (
            not contract
            or contract.get("org") != a["org"]
            or not contract.get("reference")
            or not (
                0 < contract.get("sites", 0) <= 10000 and 0 < contract.get("users", 0) <= 100000
            )
        ):
            reject("Enterprise Plus needs an agreed scope.")
        spec = contract
    # Retain enabled seats across contiguous renewals. A lower limit constrains additions.
    prior = next(
        (
            r
            for r in reversed(rows)
            if r["expires"] == start
            and r["confirmed_at"]
            and r["status"] in ("paid", "trial", "pilot")
        ),
        None,
    )
    row = (
        conn.execute(
            text("""INSERT INTO software_terms
        (id,organisation,actor,plan,status,started,expires,confirmed_at,version,sites,people,site_limit,seat_limit,contract_ref,channel)
        VALUES(:id,:org,:member,:plan,:status,:start,:end,:confirmed,:version,:sites,:people,:ls,:lp,:ref,:channel) RETURNING *"""),
            dict(
                id=uuid4(),
                org=a["org"],
                member=a["member"],
                plan=plan,
                status=status,
                start=start,
                end=end,
                confirmed=None if status == "pending" else now,
                version=revision(conn, a) + 1,
                sites=prior["sites"] if prior else [grant.location_id],
                people=prior["people"] if prior else [grant.user_id],
                ls=spec["sites"],
                lp=spec["users"],
                ref=spec.get("reference"),
                channel=channel,
            ),
        )
        .mappings()
        .one()
    )
    record(conn, a, status, row["id"])
    if row["confirmed_at"]:
        schedule(conn, row, now)
    return row


def start(conn, a, plan, now, contract=None):
    if plan not in TRIALS:
        reject("Use an agreed fixed-term pilot for Enterprise Plus.")
    return issue(conn, a, plan, "trial", now, now + timedelta(days=TRIALS[plan]), "trial")


def extend(row, grant):
    people = list(dict.fromkeys([*row["people"], grant.user_id]))
    sites = list(dict.fromkeys([*row["sites"], grant.location_id]))
    if len(people) > max(row["seat_limit"], len(row["people"])) or len(sites) > max(
        row["site_limit"], len(row["sites"])
    ):
        reject("Plan limit reached. Basic access is unchanged.", 409)
    return people, sites


def change(conn, a, month, now, member=None, site=None):
    row = current(conn, a)
    if a["role"] != "admin" or not rights(row, p.clock()):
        reject()
    people, sites = row["people"], row["sites"]
    if member and site:
        people, sites = extend(row, scoped(conn, a, member, site))
        action = "enable"
    else:
        action = "end trial" if row["status"] == "trial" else "cancel at end"
    conn.execute(
        text("""UPDATE software_terms SET sites=:sites,people=:people,
        status=CASE WHEN :action='end trial' THEN 'cancelled' ELSE status END,
        cancellation=cancellation OR :action='cancel at end',version=:version
        WHERE organisation=:org AND id=:id"""),
        dict(
            org=a["org"],
            id=row["id"],
            sites=sites,
            people=people,
            action=action,
            version=revision(conn, a) + 1,
        ),
    )
    record(conn, a, action, row["id"])
    if not rights(row, p.clock()):
        reject("Access expired. Refresh your plan.")


def authorise(conn, a, feature, now, version):
    row = current(conn, a)
    if (
        feature not in rights(row, p.clock())
        or version != row["version"]
        or a["role"] not in ("admin", "staff")
    ):
        reject("This check needs an active plan and an authorised seat.")
    grant = scoped(conn, a, a["member"], a["site_id"])
    if grant.user_id not in row["people"] or grant.location_id not in row["sites"]:
        reject()
    if feature not in (
        "reports",
        "invoice_match",
        "advanced_flags",
        "limited_ai",
        "advanced_ai",
        "file_exchange",
    ):
        reject()
    if not rights(row, p.clock()):
        reject()
    return row


if __name__ == "__main__":
    from app.config import settings
    from app.db import database

    with database(settings()).connect() as connection:
        print(json.dumps(review_legacy(connection)))
