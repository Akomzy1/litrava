"""The actor and blocked-attempt log are real. The channel adapters are simulated."""

from datetime import timedelta
from uuid import uuid4

import pytest
from sqlalchemy import text
from test_access import login

from app.domain.eligibility import SCOPE
from app.domain.release import CHANNELS, probe
from app.identity import audit
from app.seed import key

pytest_plugins = ("test_access",)


@pytest.mark.anyio
async def test_rg_matrix_and_audit(client):
    async with client() as staff:
        await login(staff, 8)
        conn = client.connection
        stored = (
            conn.execute(text("SELECT * FROM policy_decisions WHERE activity='reporting'"))
            .mappings()
            .first()
        )
        assert stored
        initial = dict(stored)
        scope = {field: initial[field] for field in SCOPE}
        moment = initial["decided_at"] + timedelta(seconds=2)
        expire = moment + timedelta(minutes=20)
        blocked = []

        def log(channel, activity, revision):
            audit(
                conn,
                key("reviewer-member"),
                f"release.block.{channel}.{activity}.{revision}",
                initial["id"],
            )
            blocked.append(channel)

        for channel in CHANNELS:

            def check(action, versions=None, when=moment, **overrides):
                result = probe(
                    channel,
                    dict(scope, activity=action, **overrides),
                    versions if versions is not None else [initial],
                    when,
                    log,
                )
                assert not result["live"] and not result["replay"]
                return result["scope_reviewed"]

            assert check("reporting")
            for action in (
                "introductions",
                "ranking",
                "invitation",
                "bid",
                "award",
                "dispatch",
                "billing",
                "subscription",
            ):
                assert not check(action)
                permit = dict(
                    initial,
                    activity=action,
                    outcome="permit",
                    permit_ref="DEMO-OLD",
                    permit_until=expire,
                )
                assert check(action, [permit])
                assert not check(action, [permit], expire)
                assert not check(action, [permit, dict(permit, revision=2, outcome="suspended")])
            for action in ("supplier_billing", "fees", "commission", "matching_fee"):
                assert not check(action, [dict(initial, activity=action)])
            for product in ("LPG", "CNG", "PMS", "Jet A-1", "cards", "finance"):
                assert not check("reporting", product=product)
            narrower = uuid4()
            revised = dict(
                initial, territory=narrower, revision=2, reason="DEMO-RENEW", decided_at=moment
            )
            assert not check("reporting", [initial, revised])
            assert check("reporting", [initial, revised], territory=narrower)
            for field in ("founder", "counsel", "evidence", "reason"):
                assert not check(
                    "reporting", [initial, dict(revised, **{field: None})], territory=narrower
                )
            assert blocked.count(channel) >= 30
        assert initial == dict(stored)
