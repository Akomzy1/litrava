# Enterprise pricing and access · v2.1

The [master product spec](../PRD.md), [commercial policy](COMMERCIAL_MODEL.md) and [access controls](ARCHITECTURE_AND_CONTROLS.md) govern the simulation. See [verification evidence](../STATUS.md). No new deployment, payment provider, live enrolment, card data or messaging channel is part of this change.

## Review the two surfaces

1. Start the three loopback services using [local setup](LOCAL.md). Apply the additive migration to the local demo before opening the workspace.
2. Visit [Pricing](http://127.0.0.1:4500/#pricing). Compare the four plans, open the private savings calculator, then use Escape. Check Pricing from the footer and the mobile menu. Future actions do not collect contact or payment details.
3. Visit the [workspace](http://127.0.0.1:3000/workspace). Use the fictional mobile number `00000000013`, Request code and Open local inbox. Verify the local code, then select Harbour Hotel. In Plans & billing, open Invoice reconciliation, view the sample and Continue Free.
4. In a fresh simulation, open Explore a plan. Review the Business trial, dates and limits. Confirm only in simulation. Save a site review before ending the simulated trial under Manage current term. Download the retained review and check that a new premium review requires active access. A trial cannot be claimed again for that plan. Use a fresh rollback database session for repeatable demonstrations.
5. Use the [injected clock tests](TESTS.md) for exact boundaries. No machine clock changes are needed. A transfer awaiting confirmation grants no access. A confirmed renewal must already be effective. Supplier activity stays free.

## Boundaries

Reports are site snapshots. A missing estimate or unrecorded cost is explicitly unknown. The simulation supports a retained review generated during the term. Automated end-of-trial production reporting, contracted invoicing, independent payment verification, reminder delivery and integration with external systems remain gated. Local scheduled work is exercised explicitly. Delivery of a reminder is never an access condition. No plan removes prior purchase approvals, site restrictions or supplier qualification checks.


See the [local rehearsal](ENT1.md).
