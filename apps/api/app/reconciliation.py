"""Bilateral diesel statements. No outside order creation or payment capability."""

import json
from collections import defaultdict
from datetime import timedelta
from typing import Literal
from uuid import uuid4

from fastapi import Request
from pydantic import BaseModel, Field

from app import finance as f
from app import procurement as p
from app.domain.procurement import WAT
from app.identity import Input, Receipt, actor, audit, command, digest
from app.relationships import fail, run


class Selection(Input):
    invoice: str
    snapshot: str = Field(pattern="^[0-9a-f]{64}$")
    confirmed: Literal[True]


class Entry(Selection):
    action: Literal[
        "purchase",
        "drop",
        "line",
        "confirm",
        "difference",
        "reverse",
        "refund",
        "approve",
        "decline",
    ]
    reference: str = Field(pattern="^[A-Z][A-Z0-9-]{2,39}$")
    target: str = Field("", pattern="^[A-Z0-9-]{0,40}$")
    litres: int = Field(0, ge=0, le=1000000)
    rejected: int = Field(0, ge=0, le=1000000)
    rate: int = Field(0, ge=0, le=100000000)
    freight: int = Field(0, ge=0, le=100000000000)
    tax: int = Field(0, ge=0, le=100000000000)
    amount: int = Field(0, ge=0, le=100000000000)


class ReviewLine(BaseModel):
    id: str
    label: str
    detail: list[str]
    options: list[str]


class AccountReview(BaseModel):
    name: str
    version: int
    snapshot: str
    role: str
    rows: list[ReviewLine]
    totals: dict[str, int]
    status: str
    decisions: list[str]


def checksum(x):
    return digest(json.dumps(x, sort_keys=True, default=str, separators=(",", ":")))


def due(start, days):
    while days:
        start += timedelta(days=1)
        if start.weekday() < 5:
            days -= 1
    return start


def role(conn, a):
    if (
        a["site_id"]
        and run(
            conn,
            "SELECT role FROM permitted_grants WHERE member_id=:m AND site_id=:s",
            m=a["member"],
            s=a["site_id"],
        ).scalar()
        == "recipient"
    ):
        return "recipient"
    return f.require_party(conn, a, ["buyer", "finance"])


def groups(conn, a, who):
    rows = run(
        conn,
        f.SQL + f.scope("buyer" if who == "recipient" else who) + " ORDER BY b.id",
        **f.params(a),
    ).mappings()
    grouped = defaultdict(list)
    for row in rows:
        if who == "recipient" and (row["job"] or not row["verified"] or row["history"]):
            continue
        grouped[row["site"], row["supplier"]].append(dict(row))
    return grouped


def money(amount):
    return f"₦{amount / 100:,.2f}"


def statement(conn, who, rows):
    first = rows[0]
    site, seller = first["site"], first["supplier"]
    control = p.policy(conn, site)
    events = [
        dict(e)
        for e in run(
            conn,
            """SELECT * FROM reconciliation_events
        WHERE site=:site AND supplier=:seller ORDER BY revision""",
            site=site,
            seller=seller,
        ).mappings()
    ]
    docs = defaultdict(list)
    decisions = []
    for event in events:
        if event["action"] in ("confirm", "difference"):
            decisions.append(event)
        else:
            docs[event["data"]["invoice"]].append(event)
    statements = []
    pack = []
    totals = dict(
        opening=0,
        billed=0,
        allocated=0,
        credits=0,
        returned=0,
        outstanding=0,
        disputed=0,
        collectible=0,
        advance=0,
        excess=0,
    )
    month = f.today().replace(day=1)
    for row in rows:
        key = str(row["id"])
        linked = docs[key]
        details = []
        allowed = []
        if who == "recipient":
            statements.append(
                ReviewLine(
                    id=key,
                    label=row["reference"],
                    detail=["Record an independent receiving count in whole litres."],
                    options=["drop"],
                )
            )
            continue
        bal = f.totals(conn, row)
        state = f.case_for(row)
        open_case = state and state.get("stage") != "closed"
        activity = [
            dict(e)
            for e in run(
                conn, "SELECT * FROM finance_events WHERE bill=:id ORDER BY revision", id=row["id"]
            ).mappings()
        ]
        delivery = [
            dict(e)
            for e in run(
                conn, "SELECT * FROM booking_events WHERE job=:id ORDER BY version", id=row["id"]
            ).mappings()
        ]
        files = [
            dict(e)
            for e in run(
                conn,
                "SELECT id,checksum,recorded FROM review_files WHERE bill=:id ORDER BY id",
                id=row["id"],
            ).mappings()
        ]
        receipts = [
            dict(e)
            for e in run(
                conn,
                "SELECT id,amount_kobo,cleared,version FROM invoice_transfers WHERE bill=:id ORDER BY id",
                id=row["id"],
            ).mappings()
        ]
        apps = [
            dict(e)
            for e in run(
                conn, "SELECT * FROM applications WHERE bill=:id ORDER BY id", id=row["id"]
            ).mappings()
        ]
        # External documents evidence what happened elsewhere. They cannot create an approval.
        if row["job"]:
            s = row["snapshot"]
            offer = s["offer"]
            details.append(
                f"PO v{s['request_version']} · {s['plan']['litres']:,} L · {money(offer['unit_kobo'])}/L · delivery {money(offer['delivery_kobo'])} · other {money(offer['additional_kobo'])}. Tax included, breakdown unavailable."
            )
            details.append(
                "Invoice matches award."
                if offer["total_kobo"] == bal.original
                else "Invoice differs from approval."
            )
            d = row["details"]
            drops = [event for event in delivery if "drop" in event["data"]]
            for event in drops:
                drop = event["data"]["drop"]
                details.append(
                    f"Supplier ticket {drop['ticket']} · reported {drop['reported_l']} L · "
                    f"accepted {drop['accepted_l']} L · rejected {drop['rejected_l']} L · "
                    f"{drop['evidence']} · {event['occurred_at'].astimezone(WAT):%d %b %Y %H:%M} WAT."
                )
            if not drops or drops[-1]["data"]["drop"]["ticket"] != d.get("ticket"):
                details.append(
                    f"Supplier ticket {d.get('ticket', 'missing')} · reported {d.get('reported_l', 'unknown')} L · accepted {d.get('accepted_l', 'unknown')} L."
                )
            if not d.get("ticket"):
                details.append("Supplier meter evidence missing.")
            if d.get("accepted_l") is None:
                details.append(
                    "Awaiting final receipt." if drops else "Independent receipt missing."
                )
            if d.get("accepted_l") is not None:
                details.append(f"Volume difference {s['plan']['litres'] - d['accepted_l']:,} L.")
        else:
            details.append("Outside record · no platform purchase approval. No new order.")
            if row["history"]:
                details.append("Management only · no payment, credit or reminders.")
            elif row["verified"]:
                for name, party in [("purchase", "buyer"), ("line", "finance")]:
                    if who == party and not any(e["action"] == name for e in linked):
                        allowed.append(name)
                po = next((e["data"] for e in linked if e["action"] == "purchase"), None)
                line = next((e["data"] for e in linked if e["action"] == "line"), None)
                drops = [e["data"] for e in linked if e["action"] == "drop"]
                count = sum(d["litres"] for d in drops)
                details.append(
                    f"{len(drops)} drops · {count:,} L accepted · {sum(d['rejected'] for d in drops):,} L rejected."
                    if drops
                    else "Independent receipts missing."
                )
                if not po:
                    details.append("External PO evidence missing.")
                if not line:
                    details.append("Invoice rate, freight and tax breakdown missing.")
                if line and drops:
                    gap = line["litres"] - count
                    details.append(
                        f"Billed less received · {gap:,} L · {money(gap * line['rate'])} before charges."
                    )
                if line and po:
                    details.append(
                        f"Invoice less PO · {line['litres'] - po['litres']:,} L · rate {money(line['rate'] - po['rate'])}/L · freight {money(line['freight'] - po['freight'])} · tax {money(line['tax'] - po['tax'])}."
                    )
            else:
                details.append("Awaiting buyer verification. Excluded from agreed totals.")
        details.append(
            f"Billed {money(bal.original)} · applied {money(bal.paid)} · credits {money(bal.credits)} · outstanding {money(bal.outstanding)} · {bal.bucket} days."
        )
        if open_case:
            start = next(
                (
                    e["recorded"]
                    for e in reversed(activity)
                    if e["action"] in ("challenge", "quality")
                ),
                None,
            )
            start = start or next(
                (e["occurred_at"] for e in delivery if e["event"] == "Discrepancy opened"),
                row["approved_at"] or p.clock(),
            )
            deadline = due(start.astimezone(WAT), 3)
            stage = "Escalation due" if p.clock() >= deadline else state["stage"]
            details.append(
                f"{stage} · {state['problem']} · {money(bal.disputed)} held · owner {state['owner']} · evidence {state.get('evidence') or 'missing'} · escalate by {deadline:%d %b %Y %H:%M} WAT."
            )
        pending = row["data"].get("pending_adjustment")
        if pending:
            details.append(
                f"Check {pending['action']} {money(pending['amount'])} against {pending['target']} · proposal {pending['reference']}."
            )
            if who == "buyer":
                allowed += ["approve", "decline"]
        elif (
            not open_case
            and row["verified"]
            and not row["history"]
            and row["status"] != "cancelled"
        ):
            if bal.refund:
                if who == "finance":
                    allowed.append("refund")
                details.append("Excess awaiting external resolution · " + money(bal.refund))
            if who == "finance" and bal.credits and not row["data"].get("returned"):
                allowed.append("reverse")
        for x in activity:
            code = x["payload"].get("credit_note")
            if code and code not in row["data"].get("reversed_notes", []):
                details.append(f"Credit note {code} · {money(x['payload']['kobo'])}")
        for e in linked:
            if e["action"] == "drop":
                details.append(
                    f"Receipt {e['reference']} · {e['data']['litres']:,} L accepted · {e['data'].get('rejected', 0):,} L rejected."
                )
            if e["action"] in ("line", "purchase"):
                item = e["data"]
                details.append(
                    f"{e['reference']} · {item['litres']:,} L at {money(item['rate'])}/L · freight {money(item.get('freight', 0))} · tax {money(item.get('tax', 0))}."
                )
            details.append(
                f"{e['action']} · {e['reference']} · {e['party']} · {e['recorded'].astimezone(WAT):%d %b %Y %H:%M} WAT"
            )
        if row["verified"] and row["status"] != "cancelled":
            prior = row["issued"] < month
            totals["opening" if prior else "billed"] += bal.original

            def movement(category, value, at):
                if at.astimezone(WAT).date() < month:
                    totals["opening"] += value if category == "returned" else -value
                else:
                    totals[category] += value

            for e in activity:
                x = e["payload"]
                if e["action"] in ("allocated", "reversed"):
                    movement(
                        "allocated",
                        x["kobo"] if e["action"] == "allocated" else -x["kobo"],
                        e["recorded"],
                    )
                elif e["action"] == "close":
                    movement("credits", x["kobo"], e["recorded"])
                elif e["action"] == "credit reversed":
                    movement("credits", -x["amount"], e["recorded"])
                elif e["action"] == "refund confirmed":
                    movement("returned", x["amount"], e["recorded"])
            if row["payment"] == "cleared":
                movement(
                    "allocated",
                    row["details"]["amount_kobo"],
                    p.instant(row["details"]["cleared_at"]),
                )
            for attr in ("outstanding", "disputed", "collectible"):
                totals[attr] += getattr(bal, attr)
            totals["excess"] += bal.refund
            for transfer in receipts:
                if transfer["cleared"]:
                    totals["advance"] += transfer["amount_kobo"] - int(
                        run(
                            conn,
                            "SELECT coalesce(sum(kobo),0) FROM applications WHERE transfer=:id",
                            id=transfer["id"],
                        ).scalar()
                    )
        pack.append(
            dict(
                invoice=key,
                reference=row["reference"],
                revision=row["version"],
                issued=row["issued"],
                due=row["due"],
                verified=row["verified"],
                po=award(row["snapshot"]),
                approved=row["approved_at"],
                origin=row["origin"],
                source=row["source_ref"],
                linked_history=row["history"],
                files=files,
                events=activity,
                delivery=delivery,
                transfers=receipts,
                allocations=apps,
                summary=details,
                balance=bal.model_dump(),
                source_hash=checksum(row),
            )
        )
        statements.append(
            ReviewLine(id=key, label=row["reference"], detail=details, options=allowed)
        )
    body = dict(
        site=site,
        supplier=seller,
        month=month,
        scope={k: control[k] for k in ("region", "asset", "centre")},
        currency="NGN",
        lines=pack,
        events=[e for e in events if e["action"] not in ("confirm", "difference")],
        totals=totals,
    )
    if who == "recipient":
        body = dict(site=site, ids=[r.id for r in statements])
    snapshot = checksum(body)
    signed = {e["party"]: e["action"] for e in decisions if e["data"]["snapshot"] == snapshot}
    status = (
        "Difference flagged"
        if "difference" in signed.values()
        else "Both confirmed"
        if len(signed) == 2
        else "Awaiting both parties"
        if not signed
        else "Awaiting counterparty"
    )
    if any(not r["verified"] for r in rows):
        status = "Unverified invoices"
    if who == "recipient":
        decisions = []
        status = "Independent count"
    label = first["seller"] if who != "finance" else first["customer"]
    view = AccountReview(
        name=label + " · " + first["location"],
        role=who,
        rows=statements,
        totals=totals if who != "recipient" else {},
        status=status,
        snapshot=snapshot,
        version=len(events) if who != "recipient" else sum(e["action"] == "drop" for e in events),
        decisions=[
            f"{e['party']} · {e['action']} · {e['reference']} · {e['data']['snapshot'][:10]}"
            for e in decisions
        ],
    )
    return view, body, events


def award(snapshot):
    if not snapshot:
        return None
    # Do not include internal budgets, recipient details or losing/previous bids.
    return {
        k: snapshot.get(k)
        for k in (
            "po",
            "maker",
            "approver",
            "request_version",
            "agreement",
            "currency",
            "offer",
            "rule",
        )
    } | {"litres": snapshot["plan"]["litres"]}


def select(conn, a, who, body):
    identifier = f.uid(body.invoice)
    row = f.bill(conn, a, "buyer" if who == "recipient" else who, identifier, lock=False)
    site, supplier = row["site"], row["supplier"]
    f.reference_lock(conn, f"statement/{site}/{supplier}")
    run(
        conn,
        "SELECT id FROM bills WHERE site=:s AND supplier=:p ORDER BY id FOR UPDATE",
        s=site,
        p=supplier,
    )
    rows = groups(conn, a, who)[site, supplier]
    current = next((i for i in rows if i["id"] == identifier), None)
    if not current:
        fail()
    return current, statement(conn, who, rows)


def adjust(conn, a, who, r, body):
    data = r["data"]
    bal = f.totals(conn, r)
    action = body.action
    payload = body.model_dump()
    if action in ("reverse", "refund"):
        if action == "reverse":
            kobo = run(
                conn,
                """SELECT (payload->>'kobo')::bigint FROM finance_events
              WHERE bill=:id AND action='close' AND payload->>'credit_note'=:ref""",
                id=r["id"],
                ref=body.target,
            ).scalar()
            f.check(
                kobo and body.target not in data.get("reversed_notes", []) and kobo <= bal.credits,
                "Choose an unreversed credit on this invoice.",
            )
        else:
            f.check(body.target == r["reference"], "Reference the original invoice.")
            kobo = bal.refund
        f.check(body.amount == kobo and kobo > 0, "Confirm the exact adjustment.")
        data["pending_adjustment"] = dict(
            action=action, amount=kobo, target=body.target, reference=body.reference
        )
        action += " proposed"
    else:
        pending = data.pop("pending_adjustment")
        f.check(pending["reference"] == body.target, "Check the proposal reference.")
        payload.update(amount=pending["amount"], original=pending["target"])
        if action == "approve":
            if pending["action"] == "allocation reversal":
                f.check(
                    who == "buyer"
                    and pending["proposer"] != str(a["member"])
                    and not data.get("returned"),
                    "Independent confirmation required.",
                )
                reversal = run(
                    conn,
                    """
                    INSERT INTO applications(id,transfer,bill,kobo,reverses)
                    SELECT :new_id,transfer,bill,-kobo,id FROM applications
                    WHERE id=:original AND bill=:bill AND transfer=:transfer
                      AND kobo=:amount AND reverses IS NULL
                    ON CONFLICT DO NOTHING RETURNING id""",
                    new_id=uuid4(),
                    original=pending["target"],
                    bill=r["id"],
                    transfer=pending["transfer"],
                    amount=pending["amount"],
                ).scalar()
                f.check(reversal, "This posting has changed or was already reversed.")
                data.pop("settled_at", None)
                payload.update(
                    kobo=pending["amount"],
                    reverses=pending["target"],
                    transfer=pending["transfer"],
                    id=str(reversal),
                )
                action = "reversed"
            elif pending["action"] == "refund":
                f.check(bal.refund == pending["amount"], "Excess changed.")
                data["returned"] = data.get("returned", 0) + bal.refund
                action = "refund confirmed"
            else:
                f.check(bal.credits >= pending["amount"], "Credit changed.")
                data.setdefault("reversed_notes", []).append(pending["target"])
                data["credits"] -= pending["amount"]
                data.pop("settled_at", None)
                action = "credit reversed"
    f.post(conn, r, a, who, action, payload)


def reconciliation(api, engine):
    @api.get("/reconciliation")
    def accounts(request: Request) -> list[AccountReview]:
        with engine.begin() as conn:
            a = actor(conn, request)
            who = role(conn, a)
            return [statement(conn, who, rows)[0] for rows in groups(conn, a, who).values()]

    @api.post("/reconciliation/events")
    def add_entry(body: Entry, request: Request) -> Receipt:
        with engine.begin() as conn:
            a = actor(conn, request)
            who = role(conn, a)
            r, (view, _, events) = select(conn, a, who, body)

            def apply():
                f.check(view.snapshot == body.snapshot, "Review the latest statement.")
                item = next(i for i in view.rows if i.id == body.invoice)
                action = body.action
                if action in ("confirm", "difference"):
                    if who == "recipient":
                        fail("No financial access.", 403)
                    f.check(view.status != "Unverified invoices", "Verify each invoice first.")
                elif action not in item.options:
                    fail("Action unavailable for this role or revision.", 403)
                if action == "drop":
                    f.check(
                        body.litres + body.rejected > 0
                        and not (
                            body.amount or body.rate or body.freight or body.tax or body.target
                        ),
                        "Enter physical counts and a unique receipt only.",
                    )
                if action in ("line", "purchase"):
                    f.check(body.litres and body.rate, "Enter litres and rate.")
                    if action == "line":
                        f.check(
                            body.litres * body.rate + body.freight + body.tax == r["amount_kobo"],
                            "Breakdown does not match invoice.",
                        )
                if action in ("reverse", "refund", "approve", "decline"):
                    adjust(conn, a, who, r, body)
                payload = body.model_dump()
                created = run(
                    conn,
                    """INSERT INTO reconciliation_events
                    VALUES (:id,:site,:seller,:member,:party,:action,:ref,CAST(:data AS jsonb),:at,:revision,:hash)
                    ON CONFLICT DO NOTHING RETURNING id""",
                    id=uuid4(),
                    site=r["site"],
                    seller=r["supplier"],
                    member=a["member"],
                    party=who,
                    action=action,
                    ref=body.reference,
                    data=json.dumps(payload),
                    at=p.clock(),
                    revision=len(events) + 1,
                    hash=checksum(payload),
                ).scalar()
                f.check(created, "Reference already recorded. Refresh and check the evidence.")

            return command(
                conn, request, a, "reconcile." + body.action, r["id"], view.version, body, apply
            )

    @api.post("/reconciliation/export")
    def evidence_pack(body: Selection, request: Request) -> dict[str, str]:
        with engine.begin() as conn:
            a = actor(conn, request)
            who = f.require_party(conn, a, ["buyer", "finance"])
            r, (view, pack, events) = select(conn, a, who, body)
            f.check(view.snapshot == body.snapshot, "Review the latest statement.")
            audit(conn, a["member"], "reconcile.export", r["id"])
            return dict(
                snapshot=view.snapshot,
                statement=json.dumps(pack, default=str, sort_keys=True, separators=(",", ":")),
                decisions=json.dumps(
                    [e for e in events if e["action"] in ("confirm", "difference")], default=str
                ),
            )
