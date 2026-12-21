"""Authenticated tenant projections and transactional membership administration."""

import hashlib
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, model_validator
from sqlalchemy import text

from app.assistant import assistant
from app.bookings import bookings
from app.finance import finance
from app.identity import Input, Receipt, actor, authentication, command, protect, require
from app.operations import operations
from app.procurement import procurement
from app.reconciliation import reconciliation
from app.register import Supplier, register, suppliers
from app.relationships import authority, relationships


class Site(BaseModel):
    location_id: UUID
    location: str
    region: str
    asset: str
    centre: str
    id: UUID
    name: str
    role: str
    state: str
    lga: str
    neighbourhood: str


class Staff(BaseModel):
    id: UUID
    name: str
    mobile: str
    version: int
    state: str
    sites: list[Site]


class Account(BaseModel):
    draft_scope: str
    company: str
    kind: str
    role: str
    version: int
    site_id: UUID | None
    sites: list[Site]
    team: list[Staff]
    suppliers: list[Supplier]
    signer: bool


class Change(Input):
    role: Literal["requester", "recipient", "approver", "remove"]
    site_ids: list[str]

    @model_validator(mode="after")
    def valid_scope(self):
        if (self.role == "remove") != (not self.site_ids) or len(set(self.site_ids)) != len(
            self.site_ids
        ):
            raise ValueError("Select the sites to assign.")
        for site in self.site_ids:
            if str(UUID(site)) != site:
                raise ValueError("Invalid site")
        return self


def sites(conn, org, member):
    return [
        Site(**row)
        for row in conn.execute(
            text("""
        SELECT s.id,s.name,g.role,m.state,z.lga,z.neighbourhood,g.region,g.asset,g.centre,
               g.location_id,physical.name AS location FROM permitted_grants g
        JOIN sites physical ON physical.id=g.location_id
        JOIN sites s ON (s.organisation_id,s.id)=(g.organisation_id,g.site_id)
        JOIN service_zones z ON s.zone_id=z.id JOIN markets m ON z.market=m.code
        WHERE g.member_id=:member AND g.organisation_id=:org
        ORDER BY s.name,s.id
        """),
            dict(org=org, member=member),
        ).mappings()
    ]


def staff(conn, a):
    require(a, "buyer", "admin")
    return [
        Staff(**row, sites=sites(conn, a["org"], row["id"]))
        for row in conn.execute(
            text("""
        SELECT m.id,u.display_name AS name,u.mobile,m.version,
        CASE WHEN m.revoked_at IS NOT NULL THEN 'No access'
             WHEN m.invited THEN 'Invited' ELSE 'Active' END AS state
        FROM memberships m JOIN users u ON u.id=m.user_id
        WHERE m.organisation_id=:org AND m.role='staff' ORDER BY u.mobile
    """),
            dict(org=a["org"]),
        ).mappings()
    ]


def router(engine, secret):
    api = APIRouter(prefix="/api/v1", dependencies=[Depends(protect)], tags=["workspace"])
    authentication(api, engine, secret)
    register(api, engine)
    operations(api, engine, secret)
    relationships(api, engine, secret)
    procurement(api, engine, secret)
    bookings(api, engine, secret)
    finance(api, engine)
    assistant(api, engine, secret)
    reconciliation(api, engine)

    @api.get("/me")
    def me(request: Request) -> Account:
        with engine.begin() as conn:
            a = actor(conn, request)
            scope = f"{a['digest']}/{a['version']}/{a['site_id']}"
            return Account(
                draft_scope=hashlib.sha256(scope.encode()).hexdigest(),
                signer=bool(authority(conn, a)),
                company=a["company"],
                kind=a["kind"],
                role=a["role"],
                version=a["version"],
                site_id=a["site_id"],
                sites=sites(conn, a["org"], a["member"]),
                team=staff(conn, a) if a["role"] == "admin" else [],
                suppliers=suppliers(conn, a),
            )

    @api.get("/sites")
    def permitted(request: Request) -> list[Site]:
        with engine.begin() as conn:
            a = actor(conn, request)
            return sites(conn, a["org"], a["member"])

    @api.post("/sites/{site_id}/select")
    def select(site_id: UUID, request: Request, body: Input) -> Receipt:
        with engine.begin() as conn:
            a = actor(conn, request)
            if site_id not in {s.id for s in sites(conn, a["org"], a["member"])}:
                raise HTTPException(404, "Site unavailable.")
            return command(
                conn,
                request,
                a,
                "site.select",
                site_id,
                a["version"],
                body,
                lambda: conn.execute(
                    text("""UPDATE sessions SET site_id=:site,version=version+1
                    WHERE digest=:d"""),
                    dict(site=site_id, d=a["digest"]),
                ),
            )

    @api.post("/members/{member_id}/access")
    def assign(member_id: UUID, body: Change, request: Request) -> Receipt:
        with engine.begin() as conn:
            a = actor(conn, request)
            require(a, "buyer", "admin")
            member = conn.execute(
                text("""SELECT id,version,revoked_at FROM memberships WHERE
                organisation_id=:org AND id=:id AND role='staff' FOR UPDATE"""),
                dict(org=a["org"], id=member_id),
            ).first()
            if not member or not set(body.site_ids) <= {
                str(s.id) for s in sites(conn, a["org"], a["member"])
            }:
                raise HTTPException(404, "Member or site unavailable.")

            def apply():
                remove = body.role == "remove"
                if remove and member.revoked_at:
                    raise HTTPException(409, "Access already removed.")
                conn.execute(
                    text("""UPDATE memberships SET version=version+1,
                    invited=CASE WHEN :remove THEN false ELSE invited OR revoked_at IS NOT NULL END,
                    revoked_at=CASE WHEN :remove THEN now() END WHERE id=:id"""),
                    dict(id=member_id, remove=remove),
                )
                conn.execute(
                    text("UPDATE sessions SET revoked=true WHERE member_id=:id AND NOT revoked"),
                    dict(id=member_id),
                )
                conn.execute(
                    text("DELETE FROM site_grants WHERE member_id=:id"), dict(id=member_id)
                )
                for site in body.site_ids:
                    conn.execute(
                        text("""INSERT INTO site_grants
                        (organisation_id,member_id,site_id,role,created_by)
                        VALUES (:org,:member,:site,:role,:admin)"""),
                        dict(
                            org=a["org"],
                            member=member_id,
                            site=site,
                            role=body.role,
                            admin=a["member"],
                        ),
                    )

            return command(
                conn, request, a, "member." + body.role, member_id, member.version, body, apply
            )

    @api.get("/commands/{key}")
    def lookup(key: UUID, request: Request) -> Receipt:
        with engine.begin() as conn:
            a = actor(conn, request)
            row = (
                conn.execute(
                    text("""SELECT operation,result_version AS version FROM commands
                    WHERE member_id=:member AND key=:key"""),
                    dict(member=a["member"], key=key),
                )
                .mappings()
                .first()
            )
            if not row:
                raise HTTPException(404, "Command unavailable.")
            return Receipt(**row)

    return api
