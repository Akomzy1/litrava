"""Local fictional data only. Seed missing rows or explicitly edit one demo supplier."""
import argparse
import json
from uuid import NAMESPACE_URL, uuid5

from sqlalchemy import text

from app.config import ROOT, settings
from app.db import database


def configure_supplier(conn, supplier, *, update=False):
    change = """UPDATE SET min_l=EXCLUDED.min_l, radius_m=EXCLUDED.radius_m,
        delivery_kobo=EXCLUDED.delivery_kobo, eta_minutes=EXCLUDED.eta_minutes,
        verified=false""" if update else "NOTHING"
    code = supplier["code"]
    if not update:
        conn.execute(text("""
            INSERT INTO demo_suppliers
                (code,name,origin,capacity_l,verified,eligible,discoverable,
                 payment,unit_kobo,otif,resolved)
            VALUES (:code,:name,ST_SetSRID(ST_Point(:x,:y),4326),:capacity_l,:verified,
                    :eligible,:discoverable,:payment,:unit_kobo,:otif,:resolved)
            ON CONFLICT (code) DO NOTHING
        """), {**supplier, "x": supplier["origin"][0], "y": supplier["origin"][1]})
    for rule in supplier["rules"]:
        zone = conn.execute(text("""
            SELECT id FROM service_zones WHERE market=:market AND name=:zone
        """), rule).scalar_one()
        conn.execute(text(f"""
            INSERT INTO demo_delivery_rules
                (supplier,zone_id,min_l,delivery_kobo,radius_m,eta_minutes,verified)
            VALUES (:supplier,:zone_id,:min_l,:delivery_kobo,:radius_m,:eta_minutes,:verified)
            ON CONFLICT (supplier,zone_id) DO {change}
        """), {**rule, "zone_id": zone, "supplier": code,
               "verified": False if update else rule["verified"]})


def seed_coverage(conn):
    data = json.loads((ROOT / "fixtures/lagos.json").read_text(encoding="utf8"))
    conn.execute(text("""
        INSERT INTO markets(code,state,label,phase,preview)
        VALUES (:code,:state,:label,:phase,:preview) ON CONFLICT (code) DO NOTHING
    """), data["markets"])
    for zone in data["zones"]:
        west, south, east, north = zone["bounds"]
        x, y = zone["point"]
        identifier = uuid5(NAMESPACE_URL, f"litrava:zone:{zone['market']}:{zone['name']}")
        conn.execute(text("""
            INSERT INTO service_zones
                (id,name,market,lga,neighbourhood,boundary,sample_point,preview,created_by)
            VALUES (:id,:name,:market,:lga,:neighbourhood,
                    ST_MakeEnvelope(:west,:south,:east,:north,4326),
                    ST_SetSRID(ST_Point(:x,:y),4326),:preview,'coverage-seed')
            ON CONFLICT DO NOTHING
        """), {**zone, "id": identifier, "west": west, "south": south,
               "east": east, "north": north, "x": x, "y": y})
    for supplier in data["suppliers"]:
        configure_supplier(conn, supplier)
    conn.execute(text("""
        INSERT INTO demo_terms(zone_id,supplier,exclusive)
        VALUES ((SELECT id FROM service_zones WHERE market=:market AND name=:zone),
                :supplier,:exclusive)
        ON CONFLICT (zone_id) DO NOTHING
    """), data["terms"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Stage rule edits for one fictional supplier")
    parser.add_argument("code")
    parser.add_argument("file", type=argparse.FileType("r", encoding="utf8"))
    args = parser.parse_args()
    with database(settings(), owner=True).begin() as connection:
        configure_supplier(connection, {"code": args.code, "rules": json.load(args.file)},
                           update=True)
    print("Demo rules staged. Changed zones require independent review.")
