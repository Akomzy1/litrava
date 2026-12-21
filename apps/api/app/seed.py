"""Insert the synthetic M0 pilot exactly once without overwriting local edits."""

from uuid import NAMESPACE_URL, uuid5

from sqlalchemy import text

from app.config import settings
from app.coverage_config import seed_coverage
from app.db import database
from app.seed_access import seed_access
from app.seed_procurement import seed_procurement


def key(alias: str):
    return uuid5(NAMESPACE_URL, "litrava:simulation:" + alias)


def seed(engine):
    with engine.begin() as conn:
        conn.execute(
            text("""
            INSERT INTO service_zones (id, name, boundary, created_by)
            VALUES (:zone, 'Lekki Phase 1', ST_MakeEnvelope(3.45,6.42,3.51,6.49,4326), 'seed')
            ON CONFLICT (id) DO NOTHING
        """),
            {"zone": key("lekki")},
        )
        for kind, name, point in [
            ("buyer", "Lagoon House Demo", (3.47, 6.45)),
            ("supplier", "Palm Quay Demo", (3.48, 6.46)),
        ]:
            values = {
                "org": key(kind),
                "kind": kind,
                "name": name,
                "user": key(kind + "-user"),
                "member": key(kind + "-member"),
                "site": key(kind + "-site"),
                "zone": key("lekki"),
                "longitude": point[0],
                "latitude": point[1],
            }
            conn.execute(
                text("""
                INSERT INTO organisations (id, name, kind, created_by)
                VALUES (:org, :name, :kind, 'seed') ON CONFLICT (id) DO NOTHING
            """),
                values,
            )
            conn.execute(
                text("""
                INSERT INTO users (id, display_name, alias, created_by)
                VALUES (:user, :name || ' contact', :kind || '-demo', 'seed')
                ON CONFLICT (id) DO NOTHING
            """),
                values,
            )
            conn.execute(
                text("""
                INSERT INTO memberships (id, user_id, organisation_id, role, created_by)
                VALUES (:member, :user, :org, :kind, 'seed') ON CONFLICT (id) DO NOTHING
            """),
                values,
            )
            conn.execute(
                text("""
                INSERT INTO sites (id, organisation_id, zone_id, name, private_point, created_by)
                VALUES (:site, :org, :zone, :name, ST_SetSRID(ST_Point(:longitude,:latitude),4326),
                        'seed') ON CONFLICT (id) DO NOTHING
            """),
                values,
            )
        seed_coverage(conn)
        seed_access(conn, key)
        # Explicit fictional signing authority, independent of dispatch permission.
        conn.execute(
            text("""INSERT INTO signing_authorities(member_id,authority)
            VALUES (:member,:authority) ON CONFLICT DO NOTHING"""),
            [
                {"member": key(alias + "-member"), "authority": title}
                for alias, title in (
                    ("buyer", "Company director"),
                    ("home", "Household owner"),
                    ("supplier", "Supplier director"),
                    ("arch", "Supplier director"),
                    ("hotel", "Hotel director"),
                )
            ],
        )
        seed_procurement(conn, key)
        conn.execute(
            text("""INSERT INTO pair_origins(buyer,supplier,source)
            SELECT buyer,supplier,'existing' FROM relationships WHERE state='connected'
            ON CONFLICT DO NOTHING""")
        )
        # Explicit approval grants for fictional directors, independent of team administration.
        conn.execute(
            text("""INSERT INTO site_approvers(site,member) VALUES (:site,:member)
            ON CONFLICT DO NOTHING"""),
            [
                {"site": key(site), "member": key(org + "-member")}
                for site, org in (
                    ("buyer-site", "buyer"),
                    ("mainland", "buyer"),
                    ("hotel-main", "hotel"),
                    ("hotel-laundry", "hotel"),
                    ("hotel-annex", "hotel"),
                )
            ],
        )
        return (
            conn.execute(
                text("""
            SELECT (SELECT count(*) FROM organisations) AS organisations,
                   (SELECT count(*) FROM users) AS users,
                   (SELECT count(*) FROM memberships) AS memberships,
                   (SELECT count(*) FROM sites) AS sites,
                   (SELECT count(*) FROM service_zones) AS zones,
                   (SELECT count(*) FROM demo_suppliers) AS demo_suppliers,
                   (SELECT count(*) FROM demo_delivery_rules) AS rules
        """)
            )
            .mappings()
            .one()
        )


if __name__ == "__main__":
    print(dict(seed(database(settings(), owner=True))))
