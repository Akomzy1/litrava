"""Offline consistency checks for the LitravaEnergies handoff. No external dependencies."""
import csv
import json
import re
from datetime import datetime
from pathlib import Path

root = Path(__file__).resolve().parents[1]

def read(name):
    return (root / name).read_text(encoding="utf-8")

def fixture(name):
    return json.loads(read(f"fixtures/{name}.json"))

def check(test, message):
    if not test:
        raise ValueError(message)

def documents():
    workflow = read("SKILL.md")
    check(workflow.startswith("---\nname: litrava-energies\ndescription: "), "Project workflow metadata")
    folder = ".agents/skills/litrava-energies/"
    check(read(folder + "SKILL.md") == workflow, "Workflow copy differs. Run python tools/sync_skill.py")
    check("$litrava-energies" in read(folder + "agents/openai.yaml"), "Missing workflow shortcut")
    print("PASS  Project workflow, Codex copy and shortcut")

    prd = read("PRD.md")
    check(re.findall(r"^## (\d+)\.", prd, re.M) == [str(i) for i in range(1, 49)], "PRD headings")
    ids = re.findall(r"^(?:\| )?([A-Z]+\d{2})(?:   | \| )", prd, re.M)
    rows = list(csv.DictReader(read("requirements.csv").splitlines()))
    check(len(set(ids)) == len(ids) >= 318 and {row["id"] for row in rows} == set(ids) and len(rows) == len(ids), "requirement mapping")
    check({x for x in ids if x.startswith("LEPA")} == {f"LEPA{i:02d}" for i in range(1,13)}, "Enterprise access IDs")
    rule=fixture("access_policy")
    check(rule["endExclusive"] and rule["fallbackPlan"]=="free" and rule["supplierFeesKobo"]==0 and
          not any(rule[k] for k in ("liveBilling","liveTrials","outboundMessages","autoConvertTrial","requiresCardForTrial")), "Exact expiry simulation defaults")
    areas = fixture("lagos")
    check({m["label"]: m["phase"] for m in areas["markets"] if m["preview"]} ==
          {"Lagos State": 1}, "Initial demonstration market")
    check(len({z["name"] for z in areas["zones"]}) >= 21, "Coverage configuration")
    for row in rows:
        check(row["milestone"] in read("BUILD_PLAN.md"), row["id"])
        check(row["status"] in {"planned","deferred","in_progress","blocked","verified"},row["id"])
        if row["status"] == "verified":
            check(row["test_reference"].strip(), "Missing proof for " + row["id"])
    for path in [*root.glob("*.md"), *(root / "docs").glob("*.md"), root / "fixtures/README.md", root / "contracts/README.md", root / "research/README.md", root / "customer/PRINT.md"]:
        for link in re.findall(r"\]\(([^)]+)\)",path.read_text(encoding="utf-8")):
            if not link.startswith(("#","http","<http")):
                check((path.parent / link.split("#")[0]).is_file(), str(path) + " → " + link)
    for path in [*(root / "fixtures").glob("*.json"), *(root / "contracts").glob("*.json")]:
        json.loads(path.read_text(encoding="utf-8"))
    check("APP_MODE=simulation" in read(".env.example" if (root / ".env.example").is_file() else "local.defaults").splitlines(), "Unsafe mode")
    print(f"PASS  48 PRD sections, {len(ids)} requirement IDs, local links, JSON syntax, simulation default")

def hotel():
    sample = fixture("hotel")
    request, expected = sample["request"], sample["expected"]
    totals, eligible, excluded = {}, [], {}
    for item in sample["offers"]:
        key = item["seller"]
        totals[key] = request["litres"] * item["price_kobo"] + item["delivery_kobo"] + item["additional_kobo"]
        check(datetime.fromisoformat(item["expires"]) > datetime.fromisoformat(sample["now"]), "Quote expired")
        if datetime.fromisoformat(item["eta"]) <= datetime.fromisoformat(request["deadline"]):
            eligible.append(key)
        else:
            excluded[key] = "late"
    check(totals == expected["totals_kobo"] and excluded == expected["excluded"], "Quote computation")
    check(sorted(eligible, key=totals.get) == expected["eligible"], "Ranking")
    check(totals["A"] - totals["B"] == expected["saving_kobo"], "Savings")
    check(request["litres"] - sample["accepted_litres"] == expected["short_litres"], "Shortfall")
    for case in fixture("policy"):
        check(case["expected_fee_kobo"] == 0 and case["accepted_l"] >= 0, case["case"])
    print("PASS  Hotel totals, ranking, shortfall and fee examples")

def ledger():
    doc = fixture("ledger")
    balance = doc["original_kobo"]
    disputed = 0
    seen = set()
    for event in doc["events"]:
        event_key = event["kind"],event["id"]
        if event_key not in seen:
            seen.add(event_key)
            if event["kind"] == "confirmed":
                balance -= event["kobo"]
            elif event["kind"] == "disputed":
                disputed += event["kobo"]
            elif event["kind"] == "credit_resolves_dispute":
                balance -= event["kobo"]
                disputed -= event["kobo"]
        check(balance == event["outstanding"] and balance-disputed == event["collectible"], str(event_key))
    check(balance == disputed == 0, "Final ledger")
    print("PASS  Transfer, duplication, dispute and applied credit arithmetic")

def expansion():
    data = fixture("expansion")
    p, a = data["pms"], data["jet_a1"]
    check(p["vehicles"] * p["monthly_each_kobo"] == p["monthly_total_kobo"], "Fleet fee")
    check(p["closing_full_km"] - p["opening_full_km"] == sum(p["subsequent_fills_l"]) * p["km_per_l"], "Mileage")
    gap = a["invoiced_l"] - sum(a["initial_tickets_l"])
    check(gap * a["price_kobo"] == a["initial_difference_kobo"], "Initial aviation amount")
    check((gap-a["extra_ticket_l"]) * a["price_kobo"] == a["credit_note_kobo"], "Credit")
    check(a["credit_note_kobo"] - a["applied_kobo"] == a["outstanding_credit_kobo"], "Statement")
    print("PASS  Fleet and aviation examples. Application tests are separate.")

def scope():
    coverage = fixture('coverage')
    for case in coverage['cases']:
        zone = coverage['sites'][case['site']]
        eligible = {}
        for offer in zone['offers']:
            if (not zone['enabled_in_demo'] or offer['hour_wat'] > case['deadline']
                    or not offer['min_l'] <= case['litres'] <= offer['max_l']):
                continue
            total = offer['unit_kobo'] * case['litres'] + offer['delivery_kobo']
            key = offer['seller']
            check(key not in eligible or total == eligible[key], 'Conflicting tariff')
            eligible[key] = total
        best = min(eligible, key=eligible.get) if eligible else None
        check((best, len(eligible), eligible.get(best)) ==
              (case['best'], case['count'], case['total_kobo']), str(case))
    data = fixture('expansion')['jet_a1_quotes']
    totals = [q['unit_kobo'] * data['litres'] + q['service_kobo'] for q in data['offers']]
    deferred = [amount + q['deferred_fee_kobo'] for amount,q in zip(totals, data['offers'])]
    check(totals == data['upfront_kobo'] and deferred == data['deferred_case_kobo'], 'Jet A-1 totals')
    check(totals[0]-totals[1] == 5000000 and deferred[1]-deferred[0] == 3000000, 'Fee comparison')
    for term in ['Lagos State', 'Explore Aviation', 'Compare sample offers', 'Review a sample invoice']:
        check(term in read('website/LitravaEnergies_Preview.html'), term)
    print('PASS  Lagos State coverage fixtures, aviation comparisons and preview labels')

def services():
    data = fixture('operations')
    check(data['mode'] == 'simulation', 'Sample mode')
    g = data['generator']
    used = g['opening_l'] - g['closing_l']
    check(used == g['expected_l_per_h'] * g['runtime_h'], 'Generator hours')
    check(used * g['cost_per_l_kobo'] == g['fuel_per_kwh_kobo'] * g['metered_kwh'], 'Metered fuel cost')
    check([(g['closing_l'] - g['reserve_l']) / l - g['lead_days']
           for l in g['daily_l']] == g['review_days'], 'Refill review')
    t = data['station_comparison']
    bills = [s['price_kobo'] * t['litres'] for s in t['stations']]
    trips = [b + s['extra_km'] * t['rate_per_km_kobo'] for b,s in zip(bills,t['stations'])]
    check(trips == [s['trip_kobo'] for s in t['stations']], 'Trip totals')
    check(bills[1]-bills[0]==80000 and trips[0]-trips[1]==25000, 'Station comparison')
    c = data['fuel_card_review']
    check(c['charge_kobo']==c['litres'] * c['unit_kobo'], 'Card debit')
    for case in c['cases']:
        end = case['after_l']
        status = 'insufficient' if end is None else ('supported' if end-c['before_l']==c['litres'] else 'review')
        check(case['outcome']==status, 'Card evidence example')
    html = read('website/LitravaEnergies_Preview.html')
    for phrase in ['Explore Diesel','Explore Fleet','Check a delivery','Estimate generator costs',
                   'Investigate a card charge','Compare two stations']:
        check(phrase in html, phrase)
    print('PASS  Diesel, generator, station detour, fuel card and service menu examples')

if __name__ == "__main__":
    documents()
    hotel()
    ledger()
    expansion()
    scope()
    services()
    import runpy
    for suite in ("enterprise", "gas", "abuja"):
        runpy.run_path(str(root / f"tools/verify_{suite}.py"), run_name="__main__")
