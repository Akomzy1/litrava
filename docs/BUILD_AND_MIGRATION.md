# Local integration plan
M6 was reported complete by the founder. See STATUS.md for the local M7 evidence. Use the actual repository as the base, including later gas and enterprise work. Keep unrelated changes. Do not copy the enclosed PRD over the full PRD. Reconcile requirements by meaning and ID. Record any different local numbering.

| Existing surface | Change required |
|---|---|
| PRD §2, §§7–11 or equivalents | Replace launch revenue, relationship carve-outs, fees at award, partial acceptance and disputes. Keep real supplier delivery charges, taxes, negotiated terms and third-party fees. |
| M04, M05, D02 where present | Keep identities. M04 preserves provenance without pricing effects. M05 verifies zero charge for all awards. D02 prevents every supplier billing action including retries. |
| RG05 and §§46–48 or equivalents | Retain approval gates. Even a historical fee approval cannot authorise supplier billing. Review buyer software and implementation separately. Update reviewer questions. |
| M5/M6, fixtures, examples and tests | Preserve completed scope and historical references. Replace obsolete positive-fee expectations with explicit zero billing and no posting checks. Re-run affected regressions. |
| Agreements, invoices and APIs | Keep supplier fuel invoices distinct. Deprecate legacy fee fields safely at zero for current transactions. Disable fee writes, queue consumers, notifications, export sums and old simulations. |
| Handbook, README, status, build plan, agent instructions, project skill, marketing and guides | Synchronise model, test labels, availability, release notes, FAQ, profile and next action. Rebuild generated outputs from source. Keep historical documents distinctly archived. |
| Requirements and verifiers | Merge requirements_delta.csv once. Respect local schema and any existing work. Add tests for changed requirements before marking verified. Retain consistency checks, deriving counts from unique IDs. |

## M7 acceptance
- Preserve installation hints for supported Android browsers, iOS Add to Home Screen guidance, dismissal, keyboard navigation, labelled controls, focus restoration, readable errors, reduced motion and a usable web fallback.
- Version the public shell and static assets. Never cache private responses, permissions, identifiers, chat, contracts, invoices, bids, receipts, files, enterprise reports, calculator amounts or financial records. Clear obsolete caches on upgrade. Mark stale state and give a safe refresh path. Never drop an open draft silently.
- Offline order draft only with consent. Store just litres and preferred time under the existing allowlist or stricter local policy. No account details. Handle failed storage and expiry. Purge on sign-out, workspace switch or revoked membership. Never restore into an unverified session. Require connection for private actions, including AI, messages, invitations, approvals, uploads, billing, reports and payment confirmations. Never replay them in the background.
- On reconnect, confirm identity, site, role, plan, agreement, price, stock, deadline and version before an explicit submit. If a response is lost, show pending, check status and reuse the same scoped idempotency key for the same payload. A changed payload requires a new confirmation. Protect against double taps, stale service workers, concurrent tabs and access loss.
- Request notification consent in context. Use the existing simulated inbox and allowed fallback channels, honour opt-out and handle denial. No external send. Cover W01–Wxx as defined locally. Document real-device gaps.
- Run regression, accessibility, offline, service worker, cross-organisation and cross-role tests. M7 does not grant M8, M9, enterprise release or live authority. Preserve their existing scope.

## Future operating milestones
ENT1 first demonstrates one finance team closing one month with its existing suppliers. ENT2 adds usage controls. ENT3 expands integration. Keep each phase traceable in the tracker and acceptance cases. A local demonstration is never a customer pilot. Never mark a later feature complete based on a mockup.

## Enterprise v2.1

Use [the term migration notes](DATA_MODEL.md) and [acceptance cases](ACCEPTANCE.md). Inventory buyer_plans by status and inspect existing start, expiry and confirmation evidence before upgrading. Keep monthly snapshots. Run Alembic through 0018_service_terms and recheck application permissions, expired and unknown states, authorised history and the zero supplier balance rule. The reference checker tests the documentation examples only.
