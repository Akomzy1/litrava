import json
from dataclasses import replace

import pytest
from alembic import command
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text

from app.config import LOCAL, ROOT, SECRETS, settings
from app.coverage import Search, compare
from app.coverage_config import configure_supplier
from app.db import database, migrations, ready
from app.main import create_app
from app.seed import seed


@pytest.fixture(scope="module")
def isolated():
    config = settings(test=True)
    migration = migrations()
    migration.attributes["test"] = True
    command.upgrade(migration, "head")
    seed(database(config, owner=True))
    return config


def test_idempotent_organisations_and_geometry(isolated):
    owner = database(isolated, owner=True)
    fixture = json.loads((ROOT / "fixtures/lagos.json").read_text(encoding="utf8"))
    assert seed(owner) == seed(owner) == {
        "organisations": 8, "users": 18, "sites": 10, "memberships": 18, "zones": 1 + len(fixture["zones"]),
        "demo_suppliers": len(fixture["suppliers"]),
        "rules": sum(len(s["rules"]) for s in fixture["suppliers"]),
    }
    with owner.connect() as connection:
        assert connection.scalar(text("""
            SELECT count(DISTINCT m.user_id) FROM sites s
            JOIN memberships m USING (organisation_id)
            JOIN service_zones z ON z.id=s.zone_id
            WHERE ST_Covers(z.boundary, s.private_point) AND NOT z.active
        """)) == 11  # Includes separate hotel requester, director and recipient.
        assert connection.scalar(text("""
            SELECT count(DISTINCT organisation_id) FROM memberships
        """)) == 8


def test_restricted_role_and_revision(isolated):
    engine = database(isolated)
    assert not ready(engine, "missing-revision")
    with engine.connect() as conn:
        assert conn.scalar(text("SELECT current_user")) == "litrava_api"
        assert not conn.scalar(text("SELECT has_schema_privilege('public', 'CREATE')"))
        assert not conn.scalar(text("SELECT has_table_privilege('users','SELECT')"))
        assert not conn.scalar(text("SELECT has_table_privilege('alembic_version','UPDATE')"))
        assert not conn.scalar(text("SELECT rolsuper FROM pg_roles WHERE rolname=current_user"))


@pytest.mark.parametrize("key", SECRETS)
def test_missing_secrets_fail_closed(monkeypatch, key):
    monkeypatch.setenv(key, "")
    with pytest.raises(RuntimeError, match=key):
        settings()


@pytest.mark.parametrize("key", LOCAL)
def test_reject_live_and_external_configuration(monkeypatch, key):
    monkeypatch.setenv(key, "live")
    with pytest.raises(RuntimeError, match=key):
        settings()


@pytest.fixture
def anyio_backend():
    return "asyncio"


def local_client(app):
    return AsyncClient(transport=ASGITransport(app=app), base_url="http://127.0.0.1")


@pytest.mark.anyio
async def test_health_and_readiness(isolated):
    async with local_client(create_app(isolated)) as client:
        for endpoint, status in (("health", "ok"), ("ready", "ready")):
            result = await client.get(f"/api/v1/{endpoint}")
            assert result.status_code == 200
            assert result.json() == {"mode": "simulation", "status": status}
            assert result.headers["cache-control"] == "no-store"
            assert result.headers["x-request-id"]


@pytest.mark.anyio
async def test_rejected_database_login_is_sanitised(isolated):
    config = replace(isolated, api_password="wrong-password")
    async with local_client(create_app(config)) as client:
        assert (await client.get("/api/v1/health")).status_code == 200
        response = await client.get("/api/v1/ready")
        assert response.status_code == 503
        assert response.json() == {"mode": "simulation", "status": "unavailable"}


@pytest.mark.anyio
async def test_simulation_only(isolated):
    app = create_app(isolated)
    schema = app.openapi()
    assert {path: set(methods) for path, methods in schema["paths"].items()} == {
        "/api/v1/health": {"get"}, "/api/v1/ready": {"get"},
        "/api/v1/coverage": {"get", "post"},
        "/api/v1/operations": {"get"},
        "/api/v1/operations/audit": {"get"},
        "/api/v1/operations/zones/{identifier}": {"post"},
        "/api/v1/operations/tickets/{identifier}": {"post"},
        **{"/api/v1/"+path:{"get"} for path in (
            "subscriptions/reports/{identifier}","origin-reviews","ask","ask/{identifier}","finance/{month}","files/{identifier}","reports/fee-trial","reports/buyer/{version}/{feature}","bookings","booking-alerts","procurement","requests/{identifier}/comparison","reconciliation","relationships","auth/inbox","me","sites","credentials/{credential_id}/evidence","suppliers/{supplier_id}",
            "suppliers/{supplier_id}/eligibility/{zone_id}","policy/records","commands/{key}")},
        **{"/api/v1/"+path:{"post"} for path in (
            "origin-reviews/{identifier}","subscriptions/downgrade","subscriptions/enable","ask/{identifier}/messages","ask/{identifier}/support","help/{identifier}/events","invoices","cases/{identifier}/events","payment-reports","receipts","allocations","exports","requests/{identifier}/opening","reconciliation/events","reconciliation/export","subscriptions/simulate","refills",
            "requests/{identifier}/awards","bookings/{identifier}/confirm","bookings/{identifier}/cancel",
            "bookings/{identifier}/payment-reports","bookings/{identifier}/receipts","bookings/{identifier}/assignments",
            "bookings/{identifier}/milestones","deliveries/{identifier}/responses",
            "preferences","shortlists","requests","requests/{identifier}/rounds","rounds/{identifier}/quotes",
            "rounds/{identifier}/decline","requests/{identifier}/preview","requests/{identifier}/cancel",
            "invitations","invitations/{identifier}/{action}","links/{identifier}/{action}",
            "agreements/{identifier}/versions","agreements/{identifier}/acceptances",
            "agreements/{identifier}/hold","links/{identifier}/check-terms",
            "history","links/{identifier}/export","links/{identifier}/share","history/{identifier}/respond",
            "logout","auth/challenges","auth/verify","sites/{site_id}/select",
            "members/{member_id}/access","credentials/{credential_id}/reviews")},
        "/api/v1/subscriptions":{"get","post"},
        "/api/v1/enterprise/{month}":{"get","post"},
        "/api/v1/operations/commercial":{"post"},
        "/api/v1/usage/{month}": {"get","post"},
        "/api/v1/usage/{month}/board": {"get"},
        "/api/v1/allocations/{month}":{"get","post"},
        "/api/v1/allocations/{month}/preview":{"post"},
        "/api/v1/portfolio/summary/{month}":{"get"},
        "/api/v1/portfolio/workbook":{"post"},
        "/api/v1/portfolio/invitations":{"get","post"},
        "/api/v1/portfolio/invitations/preview":{"post"},
        "/api/v1/portfolio/grants/{month}":{"get","post"},
        "/api/v1/portfolio/grants/{identifier}/revoke":{"post"},
        "/api/v1/portfolio/room":{"get"},
        "/api/v1/portfolio/room/{identifier}":{"get"},
        "/api/v1/enterprise/{month}/preview":{"post"},
        "/api/v1/enterprise/{month}/evidence":{"get"},
    }
    async with local_client(app) as client:
        for target in ("recommendations", "payments",
                       "messages", "auth/login", "impersonate"):
            assert (await client.post("/api/v1/" + target, json={})).status_code == 404
        assert (await client.post("/api/v1/bookings",json={})).status_code == 405
        assert (await client.post("/api/v1/health")).status_code == 405

def request_for(conn, name, **fields):
    zone = conn.scalar(text("""
        SELECT id FROM service_zones WHERE name=:name AND market='ng-la'
    """), {"name": name})
    defaults = dict(market="ng-la", zone=zone, litres=600, payment="prepaid", within_minutes=180)
    return Search(**{**defaults, **fields})


@pytest.mark.anyio
async def test_catalogue_and_cross_zone_comparisons(isolated):
    async with local_client(create_app(isolated)) as client:
        url = "/api/v1/coverage"
        catalogue = (await client.get(url)).json()
        assert catalogue["mode"] == "simulation"
        zones = {z["name"]: z for z in catalogue["zones"]}
        assert len(zones) >= 21
        assert {z["label"] for z in zones.values()} == {"Lagos State"}
        assert {"Yaba", "Ikeja", "Lagos Island", "Ikoyi", "Epe", "Ibeju-Lekki"} <= zones.keys()

        async def check(area, **changes):
            body = {"market": "ng-la", "litres": 600, "within_minutes": 180,
                    "payment": "prepaid", "zone": zones[area]["id"], **changes}
            response = await client.post(url, json=body)
            assert response.status_code == 200
            assert response.json()["mode"] == "simulation"
            return response.json()

        lekki = (await check("Lekki"))["options"]
        assert [o["total_kobo"] for o in lekki] == [76600000, 77100000]
        assert [o["usual"] for o in lekki] == [False, True]
        assert (await check("Lekki", usual_only=True))["options"] == lekki[1:]
        mainland = (await check("Yaba"))["options"]
        assert [o["total_kobo"] for o in mainland] == [75500000, 75650000]
        assert [o["delivery_kobo"] for o in mainland] == [500000, 1250000]
        island = (await check("Lagos Island"))["options"]
        assert island[0]["supplier"] == mainland[0]["supplier"]
        assert island[0]["delivery_kobo"] == 1600000
        assert island[0]["distance_m"] > mainland[0]["distance_m"]
        assert (await check("Ikeja"))["options"][0]["supplier"] == "Palm Yard Demo"
        for params in ({"litres": 80}, {"litres": 1800}, {"payment": "credit"},
                       {"within_minutes": 30}):
            assert (await check("Lekki", **params))["result"] == "no_eligible"
        assert (await check("Epe"))["result"] == "no_eligible"
        assert (await check("Lekki", market="ng-fct-abj"))["result"] == "unmapped"
        assert (await check("Yaba", zone=None, latitude=0, longitude=0))["result"] == "unmapped"
        for invalid in ({"latitude": 7}, {"longitude": 200, "latitude": 5},
                        {"latitude": 6.51, "longitude": 3.38}, {"litres": -1},
                        {"verified": True}, {"litres": True}):
            assert (await client.post(url, json={"market": "ng-la", "litres": 600,
                "within_minutes": 180, "payment": "prepaid", "zone": zones["Yaba"]["id"],
                **invalid})).status_code == 422


def test_overlap_and_boundary_inclusion(isolated):
    with database(isolated).connect() as conn:
        # Two sellers with conflicting fees in the Yaba and Surulere overlap.
        args = dict(market="ng-la", latitude=6.505, longitude=3.365, litres=600,
                    within_minutes=180, payment="prepaid")
        result = compare(conn, Search(**args))
        assert result.result == "no_eligible"
        assert result.fee_review_required and not result.options
        # Below the second rule's minimum there is only one applicable fee.
        one = compare(conn, Search(**{**args, "litres": 175}))
        assert not one.fee_review_required
        assert [(v.supplier, v.delivery_kobo) for v in one.options] == [
            ("Arch Road Demo", 500000)]
        edge = Search(**{**args, "latitude": 6.51, "longitude": 3.396})
        assert compare(conn, edge).result == "examples"
        assert not conn.scalar(text("SELECT has_table_privilege('sites','SELECT')"))
        assert not conn.scalar(text("SELECT has_table_privilege('demo_terms','UPDATE')"))


def test_matching_fees_deduplicate_without_hiding_independent_options(isolated):
    point = Search(market="ng-la", latitude=6.505, longitude=3.365, litres=600,
                   within_minutes=180, payment="prepaid")
    with database(isolated, owner=True).connect() as conn:
        conn.execute(text("UPDATE demo_delivery_rules SET delivery_kobo=500000 "
                          "WHERE supplier='arch'"))
        partial = compare(conn, point)
        assert partial.result == "examples" and partial.fee_review_required
        assert [(v.supplier, v.delivery_kobo, v.eta_minutes) for v in partial.options] == [
            ("Arch Road Demo", 500000, 65)]
        conn.execute(text("UPDATE demo_delivery_rules SET delivery_kobo=1250000 "
                          "WHERE supplier<>'arch'"))
        resolved = compare(conn, point)
        assert not resolved.fee_review_required
        assert [v.supplier for v in resolved.options] == ["Arch Road Demo", "Palm Yard Demo"]


def test_coverage_changes_are_scoped_and_reversible(isolated):
    with database(isolated, owner=True).connect() as conn:
        query = request_for(conn, "Lekki")
        ikeja = request_for(conn, "Ikeja")
        conn.execute(text("UPDATE service_zones SET preview=false WHERE id=:id"), {"id": query.zone})
        assert compare(conn, query).result == "suspended"
        assert compare(conn, ikeja).result == "examples"
        conn.rollback()
        conn.execute(text("UPDATE demo_terms SET exclusive=true WHERE zone_id=:id"),
                     {"id": query.zone})
        assert [o.supplier for o in compare(conn, query).options] == ["Palm Quay Demo"]
        conn.execute(text("UPDATE demo_suppliers SET eligible=false WHERE code='quay'"))
        assert compare(conn, query).options == []
        conn.rollback()
        for change in ["verified=false", "eligible=false", "discoverable=false",
                       "capacity_l=NULL", "unit_kobo=NULL"]:
            conn.execute(text(f"UPDATE demo_suppliers SET {change} WHERE code='tide'"))
            assert [o.supplier for o in compare(conn, query).options] == ["Palm Quay Demo"]
            conn.rollback()
        for change in ["verified=false", "radius_m=1", "delivery_kobo=NULL", "eta_minutes=NULL"]:
            conn.execute(text(f"UPDATE demo_delivery_rules SET {change} WHERE supplier='tide'"))
            assert [o.supplier for o in compare(conn, query).options] == ["Palm Quay Demo"]
            conn.rollback()
        conn.execute(text("UPDATE demo_delivery_rules SET delivery_kobo=900000 "
                          "WHERE supplier='tide' AND zone_id=:id"), {"id": query.zone})
        conn.execute(text("UPDATE demo_suppliers SET otif=65 WHERE code='tide'"))
        assert compare(conn, query).options[0].supplier == "Palm Quay Demo"
        conn.execute(text("UPDATE demo_suppliers SET resolved=3 WHERE code='tide'"))
        assert compare(conn, query).options[0].supplier == "Tide House Demo"
        conn.rollback()
        configure_supplier(conn, {"code": "tide", "rules": [
            {"zone": "Lekki", "market": "ng-la", "min_l": 800, "delivery_kobo": 80000,
             "eta_minutes": 50, "radius_m": 4500, "verified": True},
            {"zone": "Epe", "market": "ng-la", "min_l": 900, "delivery_kobo": 90000,
             "eta_minutes": 80, "radius_m": 6500}]}, update=True)
        assert conn.scalar(text("SELECT count(*) FROM demo_delivery_rules "
                                "WHERE NOT verified AND supplier='tide'")) == 2
        assert [o.supplier for o in compare(conn, query).options] == ["Palm Quay Demo"]
        conn.rollback()

def test_add_market_without_code_or_live_activation(isolated):
    with database(isolated, owner=True).connect() as conn:
        conn.execute(text("""
            INSERT INTO markets (code, label, state, phase)
            VALUES ('example', 'Demo City', 'Sample State', 3)
        """))
        zone = conn.scalar(text("""
            INSERT INTO service_zones (id,name,market,lga,neighbourhood,sample_point,
                                       boundary,preview,created_by)
            VALUES (gen_random_uuid(),'Sample','example','Test','North',
                    ST_SetSRID(ST_Point(5.2,7.1),4326),
                    ST_MakeEnvelope(5.1,7.0,5.3,7.2,4326),true,'test')
            RETURNING id
        """))
        request = Search(market="example", zone=zone, litres=600, payment="prepaid",
                         within_minutes=120)
        assert compare(conn, request).result == "unmapped"
        conn.execute(text("UPDATE markets SET preview=true WHERE code='example'"))
        assert compare(conn, request).result == "no_eligible"
        assert not conn.scalar(text("SELECT active FROM service_zones WHERE id=:zone"),
                               {"zone": zone})
        conn.rollback()
