"""Buyer capability grants are separate from trading and release permission."""
import json
from datetime import datetime, time, timedelta

from fastapi import HTTPException
from sqlalchemy import text

from app.config import ROOT
from app.domain.procurement import WAT

PLANS = json.loads((ROOT / "fixtures/buyer_policy.json").read_text(encoding="utf8"))["buyerPlans"]


def supplier_charge(**_legacy):
    return 0


def review_legacy(conn):
    # No fee scheduler exists in M0–6. Aggregate only, never rewrite old postings.
    return dict(conn.execute(text("""
        SELECT count(*) AS historic_entries, count(*) FILTER(WHERE e.kobo>0) AS flagged,
            count(DISTINCT b.supplier) FILTER(WHERE e.kobo>0) AS affected_suppliers,
            (SELECT count(*) FROM plan_trials) AS archived_trials,
            has_table_privilege('litrava_api','match_entries','INSERT') AS legacy_writer
        FROM match_entries e JOIN bills b ON b.id=e.bill
    """)).mappings().one())


def reject(reason="Buyer plan access unavailable.", status=403):
    raise HTTPException(status, reason)


def current(conn, a, month):
    if a["kind"] != "buyer":
        return None
    return conn.execute(text("""
        SELECT * FROM buyer_plans WHERE organisation=:org AND month=:month FOR UPDATE
    """), dict(org=a["org"], month=month)).mappings().first()


def rights(row, now):
    if not row or row["status"] not in ("trial", "simulated") or not (
        row["started"] <= now < row["expires"]
    ):
        return set()
    name = row["plan"]
    if name not in PLANS or name == "basic":
        return set()
    spec = PLANS[name]
    if name == "enterprise_plus":
        if not row["contract_ref"]:
            return set()
    elif (row["site_limit"], row["seat_limit"]) != (spec["sites"], spec["users"]):
        return set()
    features = set(spec["capabilities"])
    while "inherits" in spec:
        spec = PLANS[spec["inherits"]]
        features.update(spec["capabilities"])
    return features


def scoped(conn, a, member, site):
    grant = conn.execute(text("""
        SELECT m.user_id,g.location_id FROM memberships m
        JOIN permitted_grants g ON g.member_id=m.id AND g.organisation_id=m.organisation_id
        WHERE m.id=:member AND m.organisation_id=:org AND g.site_id=:site
          AND NOT m.invited AND m.revoked_at IS NULL AND EXISTS (
            SELECT 1 FROM permitted_grants WHERE member_id=:actor AND site_id=:site)
    """), dict(member=member, org=a["org"], site=site, actor=a["member"])).first()
    if not grant:
        reject()
    return grant


def snapshot(conn, a, month):
    conn.execute(text("""
        INSERT INTO buyer_plan_events(organisation,month,version,actor,snapshot)
        SELECT organisation,month,version,:actor,to_jsonb(p) FROM buyer_plans p
        WHERE organisation=:org AND month=:month
    """), dict(org=a["org"], month=month, actor=a["member"]))


def start(conn, a, plan, now, contract=None):
    if a["kind"] != "buyer" or a["role"] != "admin" or plan not in PLANS or plan == "basic":
        reject()
    grant = scoped(conn, a, a["member"], a["site_id"])
    month = now.astimezone(WAT).date().replace(day=1)
    end = (month + timedelta(days=32)).replace(day=1)
    spec = PLANS[plan]
    if plan == "enterprise_plus":
        if not contract or contract.get("org") != a["org"] or not contract.get("reference"):
            reject("Enterprise Plus needs an agreed scope.")
        spec = contract
    if not conn.execute(text("""
        INSERT INTO buyer_plans(organisation,month,plan,site_limit,seat_limit,sites,
             people,actor,started,expires,contract_ref)
        VALUES (:org,:month,:plan,:sites,:users,:locations,:people,:member,:now,:expires,:ref)
        ON CONFLICT DO NOTHING RETURNING organisation
    """), dict(org=a["org"], month=month, plan=plan, sites=spec["sites"], users=spec["users"],
              now=now, expires=datetime.combine(end, time(), WAT), member=a["member"],
              locations=[grant.location_id], people=[grant.user_id], ref=spec.get("reference"))).scalar():
        reject("This month already has a trial.", 409)
    snapshot(conn, a, month)


def extend(row, grant):
    people = list(dict.fromkeys([*row["people"], grant.user_id]))
    sites = list(dict.fromkeys([*row["sites"], grant.location_id]))
    if len(people) > row["seat_limit"] or len(sites) > row["site_limit"]:
        reject("Plan limit reached. Basic access is unchanged.", 409)
    return people, sites


def change(conn, a, month, now, member=None, site=None):
    row = current(conn, a, month)
    if a["role"] != "admin" or not rights(row, now):
        reject()
    people, sites, status = row["people"], row["sites"], "cancelled"
    if member and site:
        people, sites = extend(row, scoped(conn, a, member, site))
        status = row["status"]
    conn.execute(text("""
        UPDATE buyer_plans SET sites=:sites,people=:people,
          status=:status,version=version+1 WHERE organisation=:org AND month=:month
    """),dict(org=a["org"],month=month,sites=sites,people=people,status=status))
    snapshot(conn, a, month)


def authorise(conn, a, feature, now, version):
    row = current(conn, a, now.astimezone(WAT).date().replace(day=1))
    if (feature not in rights(row, now) or version != row["version"]
            or a["role"] not in ("admin", "staff")):
        reject()
    grant = scoped(conn, a, a["member"], a["site_id"])
    if grant.user_id not in row["people"] or grant.location_id not in row["sites"]:
        reject()
    if feature not in ("reports", "advanced_flags", "limited_ai", "advanced_ai", "file_exchange"):
        reject()


if __name__ == "__main__":
    from app.config import settings
    from app.db import database

    with database(settings()).connect() as connection:
        print(json.dumps(review_legacy(connection)))
