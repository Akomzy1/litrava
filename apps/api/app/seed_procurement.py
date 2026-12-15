"""Explicitly fictional prior signatures and lanes. No real invitations or offers."""

import hashlib
import json

from sqlalchemy import text

from app.config import ROOT
from app.domain.terms import Terms
from app.seed_access import seed_credentials


def seed_procurement(conn, key):
    def run(sql, **params):
        return conn.execute(text(sql), params)

    data = json.loads((ROOT / "fixtures/coverage.json").read_text(encoding="utf8"))["sites"]
    run(
        """INSERT INTO simulation_zones SELECT id,name<>:paused FROM service_zones
        WHERE market='ng-la' ON CONFLICT DO NOTHING""",
        paused=next(k for k, v in data.items() if not v["enabled_in_demo"]),
    )
    for alias, code in [("tide", "tide"), ("yard", "palm")]:
        run(
            """INSERT INTO supplier_profiles(organisation_id,supplier) VALUES (:org,:code)
            ON CONFLICT DO NOTHING""",
            org=key(alias),
            code=code,
        )
    sellers = {"A": "supplier", "B": "tide", "C": "yard"}
    for seller, alias in sellers.items():
        org = key(alias)
        if not run(
            """INSERT INTO discovery_profiles(supplier,opt_in,compact_access)
            VALUES (:org,true,:compact) ON CONFLICT DO NOTHING RETURNING supplier""",
            org=org,
            compact=seller != "C",
        ).scalar():
            continue
        zones = []
        for name, spec in data.items():
            for offer in spec["offers"]:
                if offer["seller"] != seller:
                    continue
                area = "Lekki" if name == "Lekki Phase 1" else name
                zone = run(
                    """INSERT INTO service_areas
                   SELECT :org,id,2,version,'AGO','supply',sample_point,boundary,9500,
                      :min_l,:max_l,:delivery_kobo,true,now(),now()+interval '1 year'
                   FROM service_zones WHERE name=:area AND market='ng-la'
                   ON CONFLICT DO NOTHING RETURNING zone_id""",
                    org=org,
                    area=area,
                    **offer,
                ).scalar()
                if zone:
                    zones.append(zone)
        if seller == "B":
            zones.append(
                run(
                    """INSERT INTO service_areas
                SELECT :org,id,2,version,'AGO','supply',sample_point,boundary,9500,
                    500,1000,750000,true,now(),now()+interval '1 year'
                FROM service_zones WHERE market='ng-la' AND name='Surulere' RETURNING zone_id""",
                    org=org,
                ).scalar_one()
            )
        seed_credentials(run, key, alias, zones)
        run(
            """INSERT INTO service_windows SELECT organisation_id,zone_id,revision,60,480,1080
            FROM service_areas WHERE organisation_id=:org AND revision=2""",
            org=org,
        )

    # A ready-to-review, fictional hotel account, separate from the M2 clean-start buyer.
    pair = key("hotel-relationship")
    if not run(
        """INSERT INTO relationships(id,buyer,supplier,sender,recipient,accepted_at,created_at,state)
          VALUES (:id,:buyer,:supplier,:actor,:other,now()-interval '1 day',now()-interval '2 days','connected')
          ON CONFLICT DO NOTHING RETURNING id""",
        id=pair,
        buyer=key("hotel"),
        supplier=key("supplier"),
        actor=key("hotel-member"),
        other=key("supplier-member"),
    ).scalar():
        return
    run(
        """INSERT INTO invitation_outbox VALUES (:pair,1,'fixture',:nonce,'already consumed',
        now()-interval '2 days',now()+interval '5 days')""",
        pair=pair,
        nonce=key("hotel-nonce"),
    )
    for alias in ["hotel-main", "hotel-annex"]:
        site = key(alias)
        run(
            """INSERT INTO relationship_sites VALUES (:pair,:buyer,:site)""",
            pair=pair,
            buyer=key("hotel"),
            site=site,
        )
        terms = Terms(
            site=str(site),
            basis="existing",
            start="2026-01-01",
            end="2099-01-01",
            indefinite=False,
            renewal="manual",
            notice_days=30,
            pricing="fresh quote",
            unit_kobo=0,
            delivery_kobo=1800000,
            minimum_l=300,
            payment="prepaid",
            credit_limit_kobo=0,
            exclusive=alias == "hotel-annex",
            exception="none",
            performance="supplier delivery",
            remedy="refund",
            dispute="direct review",
            original="",
            confirmed=True,
        )
        doc = key(alias + "-terms")
        content = json.dumps(terms.model_dump(), sort_keys=True, separators=(",", ":"))
        fingerprint = hashlib.sha256(
            f"AGO/{key('hotel')}/{key('supplier')}/{doc}/1/{content}".encode()
        ).hexdigest()
        run(
            """INSERT INTO term_versions(id,relationship_id,site_id,revision,created_by,terms,fingerprint)
             VALUES (:doc,:pair,:site,1,:member,CAST(:content AS jsonb),:hash)""",
            doc=doc,
            pair=pair,
            site=site,
            member=key("hotel-member"),
            content=content,
            hash=fingerprint,
        )
        for party in ["hotel", "supplier"]:
            run(
                """INSERT INTO term_signatures(document_id,fingerprint,party,signer,authority)
                SELECT :doc,:hash,:org,member_id,authority FROM signing_authorities
                WHERE member_id=:member""",
                doc=doc,
                hash=fingerprint,
                org=key(party),
                member=key(party + "-member"),
            )
        run(
            "INSERT INTO preferences(site,supplier) VALUES (:site,:org)",
            site=site,
            org=key("supplier"),
        )
