"""One-time, fictional rehearsal records. Never reset a revoked account on reseed."""

from sqlalchemy import text

from app.domain.eligibility import CHECKS


def seed_access(conn, key):
    def run(sql, **params):
        return conn.execute(text(sql), params)

    for alias, kind, name in [
        ("home", "household", "Cedar Home Demo"),
        ("arch", "supplier", "Arch Road Demo"),
        ("ops", "operations", "Verification desk"),
        ("hotel", "buyer", "Harbour Hotel Demo"),
        ("tide", "supplier", "Tide House Demo"),
        ("yard", "supplier", "Palm Yard Demo"),
    ]:
        run(
            """INSERT INTO organisations(id,kind,name,created_by)
             VALUES (:id,:kind,:name,'seed') ON CONFLICT DO NOTHING""",
            id=key(alias),
            kind=kind,
            name=name,
        )

    # Preserve the original M0 site, add a mainland site and a different household.
    run(
        """UPDATE sites SET zone_id=z.id,version=sites.version+1
         FROM service_zones z WHERE sites.id=:site AND sites.zone_id=:legacy
          AND z.name='Lekki' AND z.market='ng-la' AND ST_Covers(z.boundary,sites.private_point)""",
        site=key("buyer-site"),
        legacy=key("lekki"),
    )
    for alias, org, name, zone in [
        ("mainland", "buyer", "Yaba Annex", "Yaba"),
        ("home-site", "home", "Cedar Home", "Ikeja"),
        ("hotel-main", "hotel", "Harbour Hotel", "Lekki"),
        ("hotel-annex", "hotel", "Restricted Annex", "Lekki"),
        ("hotel-epe", "hotel", "Epe Lodge", "Epe"),
        ("hotel-gap", "hotel", "West Lodge", "Badagry"),
        ("hotel-overlap", "hotel", "Border House", "Yaba"),
    ]:
        run(
            """INSERT INTO sites(id,organisation_id,zone_id,name,private_point,created_by)
            SELECT :id,:org,id,:name,CASE WHEN :overlap THEN ST_SetSRID(ST_Point(3.365,6.505),4326) ELSE sample_point END,'seed' FROM service_zones
            WHERE market='ng-la' AND name=:zone ON CONFLICT DO NOTHING""",
            id=key(alias),
            overlap=alias == "hotel-overlap",
            org=key(org),
            name=name,
            zone=zone,
        )

    run(
        """INSERT INTO site_controls(site,region,asset,centre,sealed)
            SELECT s.id,coalesce(z.lga,z.market,'Unmapped'),'Tank '||left(s.id::text,6),'Facilities '||left(s.id::text,6),
              o.kind<>'household' AND o.id<>:hotel
            FROM sites s JOIN service_zones z ON s.zone_id=z.id JOIN organisations o ON o.id=s.organisation_id
            ON CONFLICT DO NOTHING""",
        hotel=key("hotel"),
    )

    # Issue the new partition once. Reseeding must never restore a removed grant.
    laundry = key("hotel-laundry")
    if run(
        """INSERT INTO sites(id,organisation_id,zone_id,name,private_point,created_by)
           SELECT :id,organisation_id,zone_id,'Laundry tank',private_point,'seed'
           FROM sites WHERE id=:main ON CONFLICT DO NOTHING RETURNING id""",
        id=laundry,
        main=key("hotel-main"),
    ).scalar():
        run(
            """INSERT INTO site_controls(site,region,asset,centre,sealed)
               SELECT :id,region,'Tank B','Laundry',sealed FROM site_controls WHERE site=:main""",
            id=laundry,
            main=key("hotel-main"),
        )
        run(
            "INSERT INTO asset_locations VALUES (:id,:org,:main)",
            id=laundry,
            org=key("hotel"),
            main=key("hotel-main"),
        )
        run(
            """INSERT INTO site_grants(organisation_id,member_id,site_id,role,created_by)
               SELECT :org,:admin,:id,'requester',:admin FROM memberships
               WHERE id=:admin AND revoked_at IS NULL AND NOT invited AND role='admin'""",
            org=key("hotel"),
            admin=key("hotel-member"),
            id=laundry,
        )

    for n, (alias, org, role, sites) in enumerate(
        [
            ("buyer", "buyer", "admin", ["buyer-site", "mainland"]),
            ("requester", "buyer", "staff", ["buyer-site"]),
            ("approver", "buyer", "staff", ["mainland"]),
            ("home", "home", "household", ["home-site"]),
            ("supplier", "supplier", "dispatcher", []),
            ("arch", "arch", "dispatcher", []),
            ("finance", "supplier", "finance", []),
            ("reviewer", "ops", "reviewer", []),
            ("recipient", "buyer", "staff", ["buyer-site"]),
            ("guest", "buyer", "staff", []),
            ("tide", "tide", "dispatcher", []),
            ("yard", "yard", "dispatcher", []),
            (
                "hotel",
                "hotel",
                "admin",
                [
                    "hotel-main",
                    "hotel-annex",
                    "hotel-epe",
                    "hotel-gap",
                    "hotel-overlap",
                    "hotel-laundry",
                ],
            ),
            ("tide-finance", "tide", "finance", []),
            ("yard-finance", "yard", "finance", []),
            ("hotel-recipient", "hotel", "staff", ["hotel-main", "hotel-annex"]),
            ("hotel-requester", "hotel", "staff", ["hotel-main", "hotel-annex"]),
            ("area-reviewer", "ops", "zone_reviewer", []),
        ],
        1,
    ):
        user, member = key(alias + "-user"), key(alias + "-member")
        mobile = f"000000000{n:02d}"
        run(
            """INSERT INTO users(id,display_name,alias,created_by,mobile)
            VALUES (:id,:label,:alias,'seed',:mobile)
            ON CONFLICT(id) DO UPDATE SET mobile=excluded.mobile WHERE users.mobile IS NULL""",
            id=user,
            label=alias.title() + " Demo",
            alias=alias + "-demo",
            mobile=mobile,
        )
        created = run(
            """INSERT INTO memberships
            (id,user_id,organisation_id,role,created_by,revoked_at)
            VALUES (:id,:user,:org,:role,'seed',CASE WHEN :guest THEN now() END)
            ON CONFLICT(id) DO UPDATE SET role=excluded.role
            WHERE memberships.role IN ('buyer','supplier') RETURNING id""",
            id=member,
            user=user,
            org=key(org),
            role=role,
            guest=alias == "guest",
        ).scalar()
        if created:
            if org == "ops":
                run("INSERT INTO ops_markets(member,market) VALUES (:member,'ng-la') ON CONFLICT DO NOTHING",member=member)
            for site in sites:
                run(
                    """INSERT INTO site_grants(organisation_id,member_id,site_id,role,created_by)
                    VALUES (:org,:member,:site,:role,:actor) ON CONFLICT DO NOTHING""",
                    org=key(org),
                    member=member,
                    site=key(site),
                    role={
                        "buyer": "requester",
                        "home": "household",
                        "hotel": "requester",
                        "hotel-recipient": "recipient",
                        "hotel-requester": "requester",
                    }.get(alias, alias),
                    actor=key("buyer-member") if org == "buyer" else member,
                )

    for alias, code in [("supplier", "quay"), ("arch", "arch")]:
        org = key(alias)
        if not run(
            """INSERT INTO supplier_profiles(organisation_id,supplier)
              VALUES (:org,:code) ON CONFLICT DO NOTHING RETURNING organisation_id""",
            org=org,
            code=code,
        ).scalar():
            continue
        zones = (
            run(
                """INSERT INTO service_areas
            SELECT :org,z.id,1,z.version,'AGO','supply',s.origin,z.boundary,r.radius_m,
                r.min_l,s.capacity_l,r.delivery_kobo,r.verified,now(),now()+interval '1 year'
            FROM demo_suppliers s JOIN demo_delivery_rules r ON r.supplier=s.code
            JOIN service_zones z ON z.id=r.zone_id WHERE s.code=:code
            RETURNING zone_id""",
                org=org,
                code=code,
            )
            .scalars()
            .all()
        )
        seed_credentials(run, key, alias, zones)
    for activity, outcome in [
        ("reporting", "outside_scope"),
        ("introductions", "pending"),
        ("orders", "permit"),
        ("fees", "denied"),
    ]:
        run(
            """INSERT INTO policy_decisions
           SELECT :id,true,'LitravaEnergies Demo',:activity,'AGO','business',id,'none',
            'Fictional authority',:proof,:outcome,'Simulation only',
            CASE WHEN :permit THEN 'DEMO-P01' END, CASE WHEN :permit THEN now()+interval '90 days' END,
            'Founder Demo', 'Counsel Demo', now(),now()+interval '60 days',1,'Local rehearsal'
            FROM service_zones WHERE name='Lekki' AND market='ng-la' ON CONFLICT DO NOTHING""",
            id=key("policy-" + activity),
            activity=activity,
            proof="fixture://decisions/" + activity,
            outcome=outcome,
            permit=outcome == "permit",
        )


def seed_credentials(run, key, alias, zones):
    org = key(alias)
    for subject, zone in [(s, None) for s in CHECKS] + [("permit", z) for z in zones]:
        identifier = key(f"{alias}:{subject}:{zone}")
        run(
            """INSERT INTO credentials
                (id,organisation_id,subject,issuer,number_ref,zone_id,product,activity)
                VALUES (:id,:org,:subject,:issuer,:ref,:zone,'AGO','supply') ON CONFLICT DO NOTHING""",
            id=identifier,
            org=org,
            subject=subject,
            zone=zone,
            issuer="Demo " + subject + " register",
            ref="DEMO-" + identifier.hex[:10],
        )
        run(
            """INSERT INTO reviews
                (credential_id,version,reviewer,decision,evidence,reason,valid_to)
                VALUES (:id,1,:reviewer,'verified',:proof,'Synthetic issuer check',
                CASE WHEN :expired THEN now()-interval '1 day' ELSE now()+interval '180 days' END) ON CONFLICT DO NOTHING
                """,
            id=identifier,
            reviewer=key("reviewer-member"),
            proof="DEMO-" + identifier.hex[:10],
            expired=alias == "arch" and subject == "insurance",
        )
