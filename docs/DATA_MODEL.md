# Persistence contract

Proposed PostgreSQL model. Implement per milestone. Use UUID keys in production-shaped data, timestamptz, created_by, version on mutable aggregates and restricted deletion. Map fixture aliases to seeded IDs. Scope to both counterparties plus site when shared, otherwise a single organisation. Enforce matching parent/tenant via composite foreign keys. Default to deny on both query and response paths.

| Group | Records and minimum fields | Integrity |
| --- | --- | --- |
| Identity | users, otp_challenges, sessions, organisations(kind), memberships(user,org,role,revoked_at), site_grants, sites(org,zone,private_point), service_zones(boundary,active) | Personal household is an org. Unique active grants. Use SRID 4326 with longitude first and boundary-inclusive coverage. Store only token hashes. |
| Supplier | supplier_profiles(org,opt_in,min_l,max_l), coverage(product,zone), credentials(subject,issuer,number_ref,product,scope,valid_to,status,evidence_id,reviewer) | Separate operator, driver, meter, vehicle and insurer evidence. Missing required data fails eligibility. |
| Policy | decisions(entity,activity,product,customer_type,territory,fee_basis,status,effective_at,expires_or_review_at,conditions,proof,reviewers,revision) | Keep simulated records isolated. Never infer approval from a nullable date. |
| Relationship | invites(direction,contact_digest,token_hash,expiry,status), links(buyer,supplier,origin,consent_both), link_sites, agreement_versions(pair,scope,dates,term_fields,document_hash,state), acceptances(version,party,actor,time) | One active link per pair. Never overwrite an accepted version. Require both parties’ authority. Preserve disconnect history. |
| Request | requests(buyer,site,product,litres,window,budget_kobo,mode,recipient,version), rounds(request,number,deadline), request_suppliers(round,supplier,origin,agreement_version), quotes(round,supplier,version,components,eta,expires_at,state) | Positive litres and nonnegative amounts. Unique revision per supplier and round. One current offer per pair. Capture relationship origin before bidding. |
| Award | approvals(quote_version,actor,terms_hash,total_kobo,time), bookings(request,quote,buyer,supplier,site,state,confirm_by,terms_snapshot), supplier_assignments(booking,supplier,driver,vehicle), milestones | Partial unique index on request for active award/booking. Validate parent keys and current supplier membership. Replacements retain original lineage. |
| Evidence | deliveries(booking,reported_l,accepted_l,recipient,status), files(owner,scope,storage_key,sha256,scan_state), cases(parties,scope,owner,due_at,state), case_events, adjustments | Preserve meter tickets, private notes and release decisions separately. Hash original bytes and append revisions. Never trust an upload as acceptance. |
| Finance | invoices(supplier,buyer,source,external_number,issue_day,due_day,total_kobo,currency), payment_reports, receipts(confirmation_ref), allocations, credit_notes, reversals, disputes, archived buyer_plans and buyer_plan_events | Unique supplier plus invoice number, provider plus receipt reference, legacy audit snapshots by organisation, trial month and version. Balanced append-only adjustments. Never sum unlike currencies. |
| Chat | threads(owner_user,org,site), messages, citations(record,version), drafts(expiry,input_hash), handoffs(case,approved_summary) | Thread ownership alone does not permit access to cited data. Recheck at read time. |
| Reliability | commands(actor,org,operation,key,request_hash,result_ref), audit_events, outbox(event_id,recipient,channel,attempt,state) | Unique command scope and recipient delivery key. Persist only minimal non-sensitive references. |

## Geographic data

See [coverage](COVERAGE.md) for markets, states, LGAs, neighbourhoods, polygons and sample points. The demonstration uses demo_suppliers, demo_delivery_rules and demo_terms. Confirmed future supplier profiles need separately reviewed product and zone versions, radius in metres, origin, minimum litres, time-specific capacity, delivery fee in kobo, timing evidence, access, review dates and territorial credentials. A site can be covered by several zones. Its stored zone reference is never an exclusive filter.

## Money and time

Use BIGINT kobo in storage. The diesel demo accepts whole litres. Validate bounded inputs and totals within the JSON safe integer range, use integer arithmetic in API and currency formatting only for display. ₦1,270 is 127000 kobo. No interchange of litres and kobo. Reject negatives except explicit signed reversals. Never use binary floats for money. Fractional imports, units, FX, tax and precision require versioned decimal rules before expansion. Store daily cutoffs in Africa/Lagos, convert once to UTC. At expiry the quote is invalid. Treat due dates as local calendar days.

## Migrations and verification

Create extensions and tenancy first, then policy, commercial records, bookings, finance, cases and chat. Index open quotes by round and expiry, credentials by validity, pending confirmations by deadline and invoices by pair and due date. Rehearse migrations on a second disposable database including a previous snapshot, row counts and representative org access. Prefer additive changes, backfill idempotently, verify before switching reads. Never run a destructive rollback against retained financial history.

## Lagos State coverage and aviation

Model versioned coverage areas, supplier-zone assignments and per-zone minimums, capacity, tariffs and validity windows. Reference the buyer site, product and active version in each decision. See [coverage](COVERAGE.md). Keep airport permissions distinct from geographic matching.

For deferred [aviation](AVIATION.md) work, separate operator, aircraft, trip, airport, contract version, uplift, ticket, invoice line, credit note and application. Store evidence and reviewed allocations with stable record IDs. Preserve creditor, native currency and units. Link availability snapshots, approval versions, departmental budgets and partner facilities only in the relevant expansion phase.

## Deferred diesel and fleet analytics

For G1 use versioned site, tank, generator, meter, interval, valuation, movement, stock reconciliation, forecast and approval records. Store original units, provenance, uncertainty, effective times and corrections. A reading never writes an order. For F3 add scoped vehicle assignments, work-hour permissions, maintenance milestones, station observations, allowance periods, claims, human review outcomes and idempotent export batches. Preserve historical links when drivers or vehicles change. Consent withdrawal must stop new collection and any disallowed use.

## Project 1.7 · Scope and controls

Require unique verified buyer/supplier pair plus independent origin events and site consents. Use immutable evidence revisions, statement hashes, case events, linked remedies, period locks and expiring audit grants. Research observations have group, anonymous site, end-use, scenario, route, unit, period, basis and source. Consent versions record purpose, scope, audience, expiry and withdrawal. Keep legal identity outside the analysis store. Store integer kobo and exact decimal quantities.

## 0012_controls

The site_controls table supplies the current region, asset, cost centre, sourcing policy and demonstration ceilings. The permitted_grants view checks the bound scope and delegation expiry. The API role reads policy without updating it. Existing hotel and household quotes use immediate comparison. Sealed openings are tied to their round and reviewer.

link_sources records the direction, actor, purpose, scoped sites and keyed proof. pair_origins preserves the initial attribution on conflict. reconciliation_events is append-only for the application role. It enforces unique references and revisions per site and supplier. Statements are reconstructed from permitted bills, finance and booking history, evidence checksums, confirmed allocations and reconciliation events. Confirmations name the exact digest and remain outside the signed content. No current statement implies a formal period close.

Legacy match_entries, plan_trials and trial_exits are read-only for the API from 0014. No charge scheduler. See [the new contracts](ARCHITECTURE_AND_CONTROLS.md).

## M8 simulation

0015 adds explicit ops_markets grants, private simulation zone ancestry, append-only zone_history and deduplicated coverage_samples. It leaves physical service activation disabled. 0016 preserves the reviewing role in each signed event and separates area review from general operations. The API cannot edit or delete audit entries. See [scope and limitations](M8.md).

0017 adds case_steps (ticket and revision) and command_journal (membership and sequence). The API can append and read. Successful commands link to a preceding HMAC, request, UTC timestamp, role, revision, source and command key. The export verifies command and zone histories. It does not certify records predating these journals. review_files content uses versioned pgcrypto encryption with a dedicated key derived from the local session secret. Downgrade revokes insert grants and preserves encrypted content and history for forward repair. Never run older readers against this database.

## 0018_service_terms · exact expiry

software_terms stores inclusive start, exclusive expiry, confirmation instant, actor, organisation, enabled sites and people, plan, limits, simulation method, contract reference and cancellation state. Simulated invoices and receipts are derived from the scoped term. software_events preserves immutable revisions under an organisation lock. software_notices has unique term and offset keys. The current message is computed on access and cannot mutate a grant. software_reports stores immutable site snapshots with term and actor.

Legacy monthly tables are retained read-only. The migration copies the recorded UTC instants without subtracting time. Initial confirmation requires matching signed-in activation history. Unconfirmed rows, conflicting intervals and invalid limits grant no premium access. Review legacy rows without confirmation before any manual reauthorisation. Downgrade removes software writes while keeping evidence for re-upgrade.

### ENT1 · Local monthly close

Migration 0019_finance_close grants select and insert only on enterprise_closes and enterprise_sources. Per-site monthly revisions bind actor, predecessor, evidence and approval time. Vendor source identities are reserved once within the buyer organisation. No fuel settlement or fee is posted. See the [rehearsal](ENT1.md).

Migration 0020_enterprise_access adds append-only close_audit_grants, close_audit_revocations, private_invite_batches and private_invite_messages. The grant references an existing organisation, site, period and exact close revision. Issuer and viewer membership versions bind continued access. Each simulated contact can appear in the outbox only once per buyer organisation. Site batch outcomes are separate from trading relationships. Portfolio totals derive from verified signed revisions without duplicating the ledger. Workbook bytes never become a stored attachment.

Allocation events reuse enterprise_closes and enterprise_sources. A shared source is reserved once across the buyer organisation. Each sealed revision contains that site's receipt, settlement and credit portions, and when applicable the immutable local cost share, weight and batch reference. No migration or separate ledger is needed beyond 0020. Operations reports derive from software_terms without persisting scenario rates.

Migration 0021_operating_evidence introduces a select-and-insert-only event table for the application role. Each site month has sequential revisions, actor, recording instant, source and computed evidence, linked to the previous seal. The organisation lock serialises duplicate and transfer checks. Transfers append paired local movements within a single transaction. A review appends a decision without revising the original metrics. Board data is derived from authorised operating events and verified signed finance revisions.
