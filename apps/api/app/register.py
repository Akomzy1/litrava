"""Supplier checks are a simulation preflight for profiles and private quotes."""

from datetime import datetime
from typing import Literal
from uuid import UUID

from fastapi import HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy import text

from app.domain.eligibility import SCOPE, block_reason, reviewed
from app.identity import Input, Receipt, actor, audit, command, require


class Supplier(BaseModel):
    id: UUID
    name: str


class Area(BaseModel):
    zone_id: UUID
    zone: str
    revision: int
    radius_m: int
    min_l: int
    capacity_l: int
    delivery_kobo: int
    reason: str | None


class Decision(BaseModel):
    reviewer: str
    reviewed_at: datetime
    evidence: str
    reason: str
    decision: str
    valid_to: datetime


class Credential(BaseModel):
    id: UUID
    subject: str
    zone: str | None
    issuer: str
    number_ref: str
    version: int
    status: str
    history: list[Decision]


class Profile(Supplier):
    areas: list[Area]
    credentials: list[Credential]


class Review(Input):
    decision: Literal["verified", "denied", "suspended"]
    evidence: str = Field(pattern="^DEMO-[a-f0-9]{10}$")
    reason: Literal["Issuer confirmed", "Record mismatch", "Recheck required"]
    days: int = Field(ge=1, le=365)


class Simulation(BaseModel):
    activity: str
    company: str
    product: str
    customer_type: str
    territory: str
    fee_basis: str
    authority: str
    evidence: str
    outcome: str
    conditions: str
    founder: str | None
    counsel: str | None
    decided_at: datetime
    review_at: datetime | None
    permit_ref: str | None
    permit_until: datetime | None
    revision: int
    reason: str
    rehearsal_passed: bool
    live: Literal[False] = False


class Evidence(BaseModel):
    reference: str
    subject: str
    issuer: str
    company: str
    zone: str | None
    product: str
    activity: str
    simulation: Literal[True] = True


class Check(BaseModel):
    result: Literal["Credentials current"]
    live: Literal[False] = False


def suppliers(conn, a):
    if a["role"] == "zone_reviewer":
        return []
    if a["kind"] == "operations":
        require(a, "operations", "reviewer")
    elif a["kind"] != "supplier" or a["role"] not in ("dispatcher", "finance"):
        return []
    return [
        Supplier(**row)
        for row in conn.execute(
            text("""
        SELECT o.id,o.name FROM organisations o JOIN supplier_profiles p ON o.id=p.organisation_id
        WHERE o.id=:org OR :reviewer ORDER BY o.name
    """),
            dict(org=a["org"], reviewer=a["kind"] == "operations"),
        ).mappings()
    ]


def credential_snapshot(conn, org, through=None):
    now = conn.scalar(text("SELECT now()"))
    rows = (
        conn.execute(
            text("""
        SELECT c.id,c.subject,c.issuer,c.version,c.number_ref,c.product,c.activity,c.zone_id,
            z.name AS zone,r.decision,r.valid_to,r.evidence,r.reviewed_at
        FROM credentials c LEFT JOIN service_zones z ON z.id=c.zone_id
        LEFT JOIN reviews r ON c.id=r.credential_id AND c.version=r.version
        WHERE c.organisation_id=:org ORDER BY c.subject,z.name
    """),
            dict(org=org),
        )
        .mappings()
        .all()
    )
    areas = (
        conn.execute(
            text("""
        SELECT DISTINCT ON (z.id) z.id AS zone_id,z.name AS zone,s.revision,s.radius_m,
           s.min_l,s.capacity_l,s.delivery_kobo,s.product,s.activity,s.valid_from,s.valid_to,
           p.suspended,(z.preview AND m.preview AND e.enabled IS TRUE AND s.verified AND s.zone_version=z.version
           AND s.product='AGO' AND s.activity='supply') AS enabled
        FROM service_areas s JOIN supplier_profiles p USING(organisation_id)
        JOIN service_zones z ON s.zone_id=z.id JOIN markets m ON z.market=m.code
        LEFT JOIN simulation_zones e ON e.zone_id=z.id
        WHERE s.organisation_id=:org AND s.valid_from<=now()
        ORDER BY z.id,s.revision DESC
    """),
            dict(org=org),
        )
        .mappings()
        .all()
    )
    permits = [
        Area(
            **row,
            reason=block_reason(row, rows, now)
            or (block_reason(row, rows, through) if through and through > now else None),
        )
        for row in areas
    ]
    return now, rows, permits


def assess(conn, org, through=None):
    return credential_snapshot(conn, org, through)[2]


def profile(conn, a, org):
    item = next((s for s in suppliers(conn, a) if s.id == org), None)
    if not item:
        raise HTTPException(404, "Supplier unavailable.")
    now, rows, permits = credential_snapshot(conn, org)
    records = []
    if a["role"] != "finance":
        history = {}
        for row in conn.execute(
            text("""
            SELECT r.credential_id,r.reviewed_at,r.evidence,r.reason,r.decision,r.valid_to,
                   u.display_name AS reviewer
            FROM reviews r JOIN credentials c ON c.id=r.credential_id
            JOIN memberships m ON m.id=r.reviewer JOIN users u ON u.id=m.user_id
            WHERE c.organisation_id=:org ORDER BY r.version DESC
        """),
            dict(org=org),
        ).mappings():
            history.setdefault(row["credential_id"], []).append(Decision(**row))
        for row in rows:
            status = row["decision"] or "pending"
            if status == "verified" and row["valid_to"] <= now:
                status = "expired"
            records.append(Credential(**row, status=status, history=history.get(row["id"], [])))
    return Profile(id=item.id, name=item.name, areas=permits, credentials=records)


def register(api, engine):
    @api.get("/credentials/{credential_id}/evidence")
    def evidence(credential_id: UUID, request: Request) -> Evidence:
        # Project a fictional evidence document on demand. No file paths or public object URLs.
        with engine.begin() as conn:
            a = actor(conn, request)
            if a["kind"] == "operations":
                require(a, "operations", "reviewer")
            else:
                require(a, "supplier", "dispatcher")
            row = (
                conn.execute(
                    text("""SELECT c.number_ref AS reference,c.subject,c.issuer,
                  o.name AS company,z.name AS zone,c.product,c.activity
                  FROM credentials c JOIN organisations o ON c.organisation_id=o.id
                  LEFT JOIN service_zones z ON z.id=c.zone_id
                  WHERE c.id=:id AND (:reviewer OR c.organisation_id=:org)"""),
                    dict(id=credential_id, org=a["org"], reviewer=a["kind"] == "operations"),
                )
                .mappings()
                .first()
            )
            if not row:
                raise HTTPException(404, "Evidence unavailable.")
            audit(conn, a["member"], "evidence.read", credential_id)
            return Evidence(**row)

    @api.get("/suppliers/{supplier_id}")
    def supplier(supplier_id: UUID, request: Request) -> Profile:
        with engine.begin() as conn:
            return profile(conn, actor(conn, request), supplier_id)

    @api.get("/suppliers/{supplier_id}/eligibility/{zone_id}")
    def check(supplier_id: UUID, zone_id: UUID, request: Request) -> Check:
        with engine.begin() as conn:
            a = actor(conn, request)
            require(a, "supplier", "dispatcher")
            area = next(
                (x for x in profile(conn, a, supplier_id).areas if x.zone_id == zone_id), None
            )
            if not area:
                raise HTTPException(404, "Area unavailable.")
            if not area.reason:
                return Check(result="Credentials current")
            audit_reason = area.reason
            audit(conn, a["member"], "quote_check.denied", zone_id)
        raise HTTPException(403, audit_reason + ". Ask operations for a review.")

    @api.post("/credentials/{credential_id}/reviews")
    def decide(credential_id: UUID, request: Request, body: Review) -> Receipt:
        with engine.begin() as conn:
            a = actor(conn, request)
            require(a, "operations", "reviewer")
            record = conn.execute(
                text("""SELECT version,number_ref FROM credentials WHERE id=:id
                            FOR UPDATE"""),
                dict(id=credential_id),
            ).first()
            if not record:
                raise HTTPException(404, "Record unavailable.")
            if body.evidence != record.number_ref or (
                (body.decision == "verified") != (body.reason == "Issuer confirmed")
            ):
                raise HTTPException(422, "Check the evidence reference and decision reason.")

            def apply():
                conn.execute(
                    text("UPDATE credentials SET version=version+1 WHERE id=:id"),
                    dict(id=credential_id),
                )
                conn.execute(
                    text("""INSERT INTO reviews
                    (credential_id,version,reviewer,decision,evidence,reason,valid_to)
                    VALUES (:id,:version,:member,:decision,:evidence,:reason,
                            now()+make_interval(days=>:days))"""),
                    dict(
                        id=credential_id,
                        version=record.version + 1,
                        member=a["member"],
                        **body.model_dump(),
                    ),
                )

            return command(
                conn, request, a, "credential.review", credential_id, record.version, body, apply
            )

    @api.get("/policy/records")
    def policies(request: Request) -> list[Simulation]:
        with engine.begin() as conn:
            require(actor(conn, request), "operations", "reviewer")
            rows = conn.execute(
                text("""SELECT d.*,d.entity AS company,z.name AS zone,now() AS instant
                    FROM policy_decisions d JOIN service_zones z ON z.id=d.territory
                    ORDER BY d.activity,d.revision DESC""")
            ).mappings()
            return [
                Simulation.model_validate(
                    {
                        **r,
                        "territory": r["zone"],
                        "rehearsal_passed": reviewed(r, {k: r[k] for k in SCOPE}, r["instant"]),
                    }
                )
                for r in rows
            ]
