"""Read-only comparison of fictional coverage. Never reads a tenant or customer site."""
from itertools import groupby
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field, model_validator
from sqlalchemy import text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError


class Zone(BaseModel):
    id: UUID
    name: str
    neighbourhood: str
    lga: str
    market: str
    label: str
    state: str


class Catalogue(BaseModel):
    mode: Literal["simulation"] = "simulation"
    zones: list[Zone]


class Search(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    market: str = Field(min_length=1, max_length=64)
    zone: UUID | None = None
    longitude: float | None = Field(default=None, strict=True, ge=-180, le=180)
    latitude: float | None = Field(default=None, strict=True, ge=-90, le=90)
    litres: int = Field(strict=True, ge=1, le=1000000)
    payment: Literal["prepaid", "credit"]
    within_minutes: int = Field(strict=True, ge=1, le=1440)
    usual_only: bool = Field(default=False, strict=True)

    @model_validator(mode="after")
    def location(self):
        if (self.longitude is None) != (self.latitude is None):
            raise ValueError("Supply both coordinates")
        if (self.zone is None) == (self.longitude is None):
            raise ValueError("Use a sample site or a point")
        return self


class Option(BaseModel):
    supplier: str
    area: str
    distance_m: int
    unit_kobo: int
    delivery_kobo: int
    total_kobo: int
    eta_minutes: int
    usual: bool
    otif: int | None
    resolved: int


class Comparison(BaseModel):
    mode: Literal["simulation"] = "simulation"
    result: Literal["examples", "unmapped", "suspended", "no_eligible"]
    options: list[Option] = []
    fee_review_required: bool = False


CANDIDATES = text("""
    WITH target AS (
        SELECT COALESCE(z.sample_point, ST_SetSRID(ST_Point(:longitude,:latitude),4326)) AS pin,
               t.supplier AS usual, t.exclusive
        FROM markets m
        LEFT JOIN service_zones z ON z.id=:zone AND z.market=m.code AND z.preview AND z.ops_parent IS NULL
        LEFT JOIN demo_terms t ON t.zone_id=z.id
        WHERE m.code=:market AND m.preview
    )
    SELECT d.code, d.name AS supplier, a.name AS area, d.unit_kobo, r.delivery_kobo,
           :litres * d.unit_kobo::bigint + r.delivery_kobo AS total_kobo,
           round(ST_Distance(d.origin::geography,t.pin::geography))::int AS distance_m,
           r.eta_minutes, COALESCE(d.code=t.usual,false) AS usual, d.otif, d.resolved
    FROM target t JOIN service_zones a ON a.market=:market AND a.preview AND a.ops_parent IS NULL
        AND ST_Covers(a.boundary,t.pin)
    JOIN demo_delivery_rules r ON r.zone_id=a.id AND r.verified
    JOIN demo_suppliers d ON d.code=r.supplier
    WHERE d.verified AND d.eligible AND d.discoverable
        AND (:usual_only=false AND NOT COALESCE(t.exclusive,false) OR d.code=t.usual)
        AND ST_DWithin(d.origin::geography,t.pin::geography,r.radius_m)
        AND :litres BETWEEN r.min_l AND d.capacity_l AND d.payment=:payment
        AND r.eta_minutes<=:within_minutes
        AND r.delivery_kobo IS NOT NULL AND d.unit_kobo IS NOT NULL
    ORDER BY total_kobo,r.eta_minutes,d.code,a.id
""")


def compare(conn, search: Search) -> Comparison:
    params = search.model_dump()
    # A named example uses its own configured point. A typed point has no assumed contract.
    if search.zone:
        enabled = conn.scalar(text("""
            SELECT z.preview FROM service_zones z JOIN markets m ON m.code=z.market
            WHERE z.id=:zone AND z.market=:market AND m.preview AND z.ops_parent IS NULL
        """), params)
    else:
        enabled = conn.scalar(text("""
            SELECT bool_or(z.preview) FROM service_zones z JOIN markets m ON m.code=z.market
            WHERE z.market=:market AND m.preview AND z.ops_parent IS NULL
              AND ST_Covers(z.boundary,ST_SetSRID(ST_Point(:longitude,:latitude),4326))
        """), params)
    if enabled is None:
        return Comparison(result="unmapped")
    if not enabled:
        return Comparison(result="suspended")
    rows = conn.execute(CANDIDATES, params).mappings()
    # All matching rules have equal priority. Never quote a disputed fee.
    # SQL already puts the earliest matching time first for equal fees.
    unique = {}
    conflicts = set()
    for row in rows:
        first = unique.setdefault(row.code, row)
        if first.delivery_kobo != row.delivery_kobo:
            conflicts.add(row.code)
    for code in conflicts:
        del unique[code]
    options = []
    for _, tied in groupby(unique.values(), key=lambda item: item.total_kobo):
        group = list(tied)
        history = all(r.resolved >= 10 and r.otif is not None for r in group)
        group.sort(key=lambda r: (-r.otif if history else 0, r.eta_minutes, r.code))
        options.extend(Option.model_validate(item) for item in group)
    return Comparison(
        result="examples" if options else "no_eligible",
        options=options,
        fee_review_required=bool(conflicts),
    )


def router(engine: Engine):
    routes = APIRouter(prefix="/api/v1")

    @routes.get("/coverage")
    def areas() -> Catalogue:
        try:
            with engine.connect() as conn:
                rows = conn.execute(text("""
                    SELECT z.id,z.name,z.neighbourhood,z.lga,z.market,m.label,m.state
                    FROM service_zones z JOIN markets m ON m.code=z.market
                    WHERE m.preview AND z.ops_parent IS NULL AND z.sample_point IS NOT NULL ORDER BY m.phase,m.label,z.name
                """)).mappings()
                return Catalogue(zones=[Zone.model_validate(row) for row in rows])
        except SQLAlchemyError:
            raise HTTPException(503, "Coverage unavailable") from None

    @routes.post("/coverage")
    def coverage(search: Search) -> Comparison:
        try:
            with engine.connect() as conn:
                # Allow the first spatial query to load PostGIS on disk-bound Windows hosts.
                # Only this transaction gets a longer budget. Readiness remains independent.
                conn.execute(text("SET LOCAL statement_timeout = 6000"))
                return compare(conn, search)
        except SQLAlchemyError:
            raise HTTPException(503, "Coverage unavailable") from None

    return routes
