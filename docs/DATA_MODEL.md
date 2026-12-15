# Persistence contract

Proposed PostgreSQL model. Implement per milestone. Use UUID keys in production-shaped data, timestamptz, created_by, version on mutable aggregates and restricted deletion. Map fixture aliases to seeded IDs. Scope to both counterparties plus site when shared, otherwise a single organisation. Enforce matching parent/tenant via composite foreign keys. Default to deny on both query and response paths.

| Group | Records and minimum fields | Integrity |
| --- | --- | --- |
| Identity | users, otp_challenges, sessions, organisations(kind), memberships(user,org,role,revoked_at), site_grants, sites(org,zone,private_point), service_zones(boundary,active) | Personal household is an org. Unique active grants. Use SRID 4326 with longitude first and boundary-inclusive coverage. Store only token hashes. |
| Supplier | supplier_profiles(org,opt_in,min_l,max_l), coverage(product,zone), credentials(subject,issuer,number_ref,product,scope,valid_to,status,evidence_id,reviewer) | Separate operator, driver, meter, vehicle and insurer evidence. Missing required data fails eligibility. |
| Policy | decisions(entity,activity,product,customer_type,territory,fee_basis,status,effective_at,expires_or_review_at,conditions,proof,reviewers,revision) | Keep simulated records isolated. Never infer approval from a nullable date. |
| Relationship | invites(direction,contact_digest,token_hash,expiry,status), links(buyer,supplier,origin,consent_both), link_sites, agreement_versions(pair,scope,dates,term_fields,document_hash,state), acceptances(version,party,actor,time) | One active link per pair. Never overwrite an accepted version. Require both parties’ authority. Preserve disconnect history. |
| Request | requests(buyer,site,product,litres,window,budget_kobo,mode,recipient,version), rounds(request,number,deadline), request_suppliers(round,supplier,origin,agreement_version), quotes(round,supplier,version,components,eta,expires_at,state) | Positive litres and nonnegative amounts. Unique revision per supplier and round. One current offer per pair. Capture relationship origin before bidding. |
| Award | approvals(quote_version,actor,terms_hash,total_kobo,time), bookings(request,quote,buyer,supplier,site,state,confirm_by,fee_snapshot), supplier_assignments(booking,supplier,driver,vehicle), milestones | Partial unique index on request for active award/booking. Validate parent keys and current supplier membership. Replacements retain original lineage. |
| Evidence | deliveries(booking,reported_l,accepted_l,recipient,status), files(owner,scope,storage_key,sha256,scan_state), cases(parties,scope,owner,due_at,state), case_events, adjustments | Preserve meter tickets, private notes and release decisions separately. Hash original bytes and append revisions. Never trust an upload as acceptance. |
| Finance | invoices(supplier,buyer,source,external_number,issue_day,due_day,total_kobo,currency), payment_reports, receipts(confirmation_ref), allocations, credit_notes, reversals, disputes, fee_lines, subscriptions | Unique supplier plus invoice number, provider plus receipt reference, one effective fee per qualifying order and version. Balanced append-only adjustments. Never sum unlike currencies. |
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
