"use client";

import { AskLink } from "./assistant";
import { useRef, useState, type ReactNode } from "react";
import { RefreshCw, ArrowRight, FileText } from "lucide-react";
import type { components } from "../lib/api";
import "./finance.css";

type S = components["schemas"];
type Desk = S["Statement"];
type Bill = S["BillView"];
type Query = <T>(path: string, body?: object, headers?: Record<string, string>) => Promise<T>;
type Post = (path: string, data: object, version: number) => void;
type Fields = (key: string) => string;
const money = (amount: number | null | undefined) =>
  amount == null ? "—" : `₦${(amount / 100).toLocaleString("en-NG", { maximumFractionDigits: 2 })}`;
const dateNow = () => new Date(Date.now() + 3600000).toISOString().slice(0, 10);
const kobo = (v: string) => {
  const [whole, fraction = ""] = v.split(".");
  return Number(whole || 0) * 100 + Number(fraction.padEnd(2, "0"));
};
function Price({
  label,
  initial,
  optional = false,
}: {
  label: string;
  initial?: number;
  optional?: boolean;
}) {
  return (
    <label>
      {label} · ₦
      <input
        name="amount"
        maxLength={12}
        inputMode="decimal"
        pattern="[0-9]+([.][0-9]{1,2})?"
        required={!optional}
        defaultValue={initial == null ? "" : initial / 100}
      />
    </label>
  );
}
function Confirm({
  button,
  children,
  submit,
}: {
  button: string;
  children: ReactNode;
  submit: (get: Fields) => void;
}) {
  return (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        const data = new FormData(e.currentTarget);
        submit((key) => String(data.get(key) ?? "").trim());
      }}
    >
      {children}
      <button type="submit">
        {button}
        <ArrowRight size={16} />
      </button>
    </form>
  );
}

function NewInvoice({ desk: d, post }: { desk: Desk; post: Post }) {
  const [prior, choose] = useState("");
  const old = d.history.find((r) => `${r.id}/${r.site}` === prior);
  if (!Object.keys(d.sites).length)
    return <p>Link a verified customer and agree the delivery sites before importing records.</p>;
  return (
    <details>
      <summary>Import historical invoice</summary>
      <p>
        Only share a fictional supplier record with its authorised buyer. It stays unverified until the buyer
        confirms the original.
      </p>
      {d.history.length > 0 && (
        <label>
          Shared record
          <select value={prior} onChange={(e) => choose(e.target.value)}>
            <option value="">Enter a historical record</option>
            {d.history.map((r) => (
              <option key={r.id + r.site} value={`${r.id}/${r.site}`}>
                {r.reference} · {d.sites[r.site]}
              </option>
            ))}
          </select>
        </label>
      )}
      <Confirm
        key={prior}
        button="Import for buyer review"
        submit={(v) =>
          post(
            "invoices",
            {
              site: old?.site ?? v("site"),
              history: old?.id ?? null,
              reference: v("ref"),
              amount_kobo: kobo(v("amount")),
              issued: v("issued"),
              due: v("due"),
              document: v("doc"),
              notice_day: v("notice") || null,
              confirmed: true,
            },
            0,
          )
        }
      >
        <label>
          Customer and site
          <select name="site" defaultValue={old?.site ?? ""} required disabled={!!old}>
            <option value="" disabled>
              Choose a site
            </option>
            {Object.entries(d.sites).map(([id, title]) => (
              <option key={id} value={id}>
                {title}
              </option>
            ))}
          </select>
        </label>
        <label>
          Invoice number
          <input
            readOnly={!!old}
            name="ref"
            required
            pattern="DEMO-[A-Z0-9]{1,24}"
            placeholder="DEMO-199"
            defaultValue={old?.reference}
          />
        </label>
        <Price label="Original amount" initial={old?.amount} />
        <label>
          Issue date
          <input
            type="date"
            name="issued"
            max={dateNow()}
            required
            defaultValue={old && old.due < dateNow() ? old.due : dateNow()}
          />
        </label>
        <label>
          Due date
          <input type="date" name="due" readOnly={!!old} defaultValue={old?.due ?? dateNow()} required />
        </label>
        <label>
          Agreed reminder date (optional)
          <input type="date" name="notice" />
        </label>
        <label>
          Original demo document ID
          <input name="doc" required pattern="DEMO-[A-Z0-9]{3,24}" placeholder="DEMO-ORIGINAL" />
        </label>
        <label className="tick">
          <input type="checkbox" required />I checked the supplier, buyer and original record.
        </label>
      </Confirm>
    </details>
  );
}
const titles: Record<string, string> = {
  verify: "Confirm original invoice",
  challenge: "Dispute an amount",
  quality: "Raise a quality concern",
  evidence: "Attach evidence",
  escalate: "Escalate review",
  independent: "Record independent review",
  propose: "Propose a remedy",
  accept: "Agree to remedy",
  reject: "Disagree and escalate",
  close: "Close with agreed remedy",
  report: "Report a transfer",
};

function Step({ item: r, action, post }: { item: Bill; action: string; post: Post }) {
  const proposal = action === "propose";
  const title = titles[action];
  const [remedy, setRemedy] = useState("credit note");
  const amount =
    action === "report" ||
    action === "challenge" ||
    action === "quality" ||
    (proposal && remedy === "credit note");
  return (
    <details>
      <summary>{title}</summary>
      <Confirm
        button={
          action === "close"
            ? "Confirm closure"
            : action === "verify"
              ? "Verify invoice"
              : action === "report"
                ? "Submit payment report"
                : title
        }
        submit={(v) => {
          if (action === "report") {
            post(
              "payment-reports",
              {
                invoice: r.id,
                reference: v("transfer"),
                kobo: kobo(v("amount")),
              },
              r.version,
            );
            return;
          }
          post(
            `cases/${r.id}/events`,
            {
              action,
              confirmed: true,
              kobo: kobo(v("amount")),
              source: v("source"),
              evidence: v("proof"),
              remedy: proposal ? remedy : null,
            },
            r.version,
          );
        }}
      >
        {proposal && (
          <label>
            Remedy
            <select value={remedy} onChange={(e) => setRemedy(e.target.value)}>
              <option value="credit note">Credit note</option>
              <option value="no adjustment">No adjustment</option>
              {r.problem === "quantity" && (
                <option value="supplier top-up">Supplier top-up already evidenced</option>
              )}
            </select>
          </label>
        )}
        {amount && (
          <Price
            label={
              action === "report" ? "Reported payment" : proposal ? "Proposed credit" : "Amount in question"
            }
            initial={proposal ? r.balance.disputed : undefined}
          />
        )}
        {action === "report" && (
          <label>
            Transfer reference
            <input required name="transfer" pattern="DEMO-[A-Z0-9]{6,24}" placeholder="DEMO-FIRST1" />
          </label>
        )}
        {["quality", "independent"].includes(action) && (
          <label>
            Supplier source reference
            <input
              required
              name="source"
              defaultValue={r.source ?? ""}
              pattern="DEMO-[A-Z0-9]{3,24}"
              placeholder="DEMO-BATCH1"
            />
          </label>
        )}
        {!["accept", "verify", "report"].includes(action) && (
          <label>
            {action === "independent" ? "Qualified provider’s report ID" : "Supporting evidence ID"}
            <input name="proof" required pattern="DEMO-[A-Z0-9]{3,24}" placeholder="DEMO-REVIEW" />
          </label>
        )}
        {action === "verify" && (
          <p>Review the original in Evidence and history before confirming {money(r.balance.original)}.</p>
        )}
        {action === "report" && (
          <p>Receipts affect the balance only after supplier finance confirms and allocates the payment.</p>
        )}
        {action === "close" && (
          <p>Both parties accepted this version. This records the outcome without moving funds.</p>
        )}
        <label className="tick">
          <input required type="checkbox" />I reviewed {r.reference} and this simulated change.
        </label>
      </Confirm>
    </details>
  );
}

function Invoice({ item: r, post, query }: { item: Bill; post: Post; query: Query }) {
  const b = r.balance;
  const [proof, display] = useState("");
  return (
    <article className="invoice">
      <AskLink record={`invoice/${r.id}`} text="Explain my invoice" />
      <div className="headline">
        <span className="kicker">
          {r.reference} · {r.origin} · v{r.version}
        </span>
        <strong className={r.open_case ? "warning" : "statusTag"}>
          {r.open_case
            ? "Under review"
            : r.cancelled
              ? "Cancelled"
              : r.verified
                ? "Confirmed"
                : "Supplier reported"}
        </strong>
      </div>
      <h3>
        {r.seller} / {r.location}
      </h3>
      <p>
        {r.customer} · issued {r.issued} · due {r.due} · {b.late_days} days late
      </p>
      <div className="figures">
        <div>
          Original<strong>{money(b.original)}</strong>
        </div>
        <div>
          Credits<strong>{money(b.credits)}</strong>
        </div>
        <div>
          Applied payments<strong>{money(b.paid)}</strong>
        </div>
        <div>
          Outstanding<strong>{money(b.outstanding)}</strong>
        </div>
        <div>
          Disputed<strong>{money(b.disputed)}</strong>
        </div>
        <div>
          Collectible
          <strong>{r.verified ? money(b.collectible) : "Unverified"}</strong>
        </div>
      </div>
      {r.credit_note && <p>Approved credit note · {r.credit_note}</p>}
      {b.refund > 0 && (
        <p className="warning">
          {money(b.refund)} overpayment · review directly with the supplier. No automatic refund.
        </p>
      )}
      {!!r.ordered_l && (
        <p>
          {r.ordered_l} L ordered ·{" "}
          {r.partial_l != null
            ? `${r.partial_l} L so far, awaiting final count`
            : `${r.accepted_l} L accepted`}{" "}
          · {r.ticket ?? "Awaiting meter ticket"} · payment {r.payment}
        </p>
      )}
      {r.notices.map((n) => (
        <p key={n} className="advice">
          {n} · local only
        </p>
      ))}
      <p>
        <strong>{r.next_action}</strong> · {r.owner}
      </p>
      {r.stage && (
        <div className="casePanel">
          <strong>
            {r.problem} · {r.stage}
          </strong>
          <p>Evidence · {r.evidence}</p>
          {r.problem === "quality" && (
            <p>
              Only a qualified independent provider can assess quality. {r.source} ·{" "}
              {r.independent ?? "Awaiting report"}
            </p>
          )}
          {r.remedy && (
            <p>
              {r.remedy} · {money(r.proposal)}
            </p>
          )}
          {r.open_case && <p>The disputed portion is excluded from follow-up. No supplier charge applies.</p>}
        </div>
      )}
      <details>
        <summary>Evidence and history</summary>
        <p>Fictional records only. Each original is checked against its saved SHA-256 digest.</p>
        {r.files.map((id, i) => (
          <button
            type="button"
            className="line"
            key={id}
            onClick={async () => {
              display("Checking access…");
              try {
                const doc = await query<Record<string, string>>(`files/${id}`);
                display(
                  `${Object.entries(JSON.parse(doc.content))
                    .filter(([, v]) => v != null)
                    .map(([k, v]) => `${k.replaceAll("_", " ")} · ${String(v)}`)
                    .join("\n")}\nSHA-256 · ${doc.checksum}`,
                );
              } catch {
                display("Evidence unavailable. Refresh your account.");
              }
            }}
          >
            <FileText size={16} />
            View evidence {i + 1}
          </button>
        ))}
        {proof && <pre>{proof}</pre>}
        <ol>
          {r.events.map((v) => (
            <li key={v}>{v}</li>
          ))}
        </ol>
      </details>
      {r.actions.map((action) => (
        <Step key={action} item={r} action={action} post={post} />
      ))}
      {Object.entries(r.applications).map(([id, kobo]) => (
        <details key={id}>
          <summary>Propose allocation reversal · {money(kobo)}</summary>
          <Confirm
            button="Request buyer approval"
            submit={() =>
              post(
                "allocations",
                {
                  invoice: r.id,
                  transfer: r.posted_to[id],
                  kobo,
                  reverses: id,
                },
                r.version,
              )
            }
          >
            <label className="tick">
              <input type="checkbox" required />
              Ask the buyer to review this posting under Receipts &amp; statement review. The balance stays
              unchanged until approval.
            </label>
          </Confirm>
        </details>
      ))}
    </article>
  );
}

function Receipts({ desk: d, post }: { desk: Desk; post: Post }) {
  return (
    <>
      {!d.receipts.length && (
        <p>No historical payment reports yet. Booked prepayments appear under Deliveries.</p>
      )}
      {d.receipts.map((t) => (
        <article className="invoice" key={t.id + t.version + t.remaining}>
          <span className="kicker">
            {t.reference} · {t.cleared ? "Cleared" : "Reported"}
          </span>
          <h3>{money(t.kobo)}</h3>
          <p>
            {d.items.find((i) => i.id === t.invoice)?.reference} ·{" "}
            {t.cleared ? `${money(t.remaining)} unallocated` : "Awaiting supplier finance"}
          </p>
          {d.role === "finance" &&
            (!t.cleared ? (
              <Confirm
                button="Confirm cleared receipt"
                submit={() => post("receipts", { transfer: t.id, confirmed: true }, t.version)}
              >
                <label className="tick">
                  <input type="checkbox" required />I checked the fictional supplier statement for{" "}
                  {money(t.kobo)}.
                </label>
              </Confirm>
            ) : (
              t.remaining > 0 && (
                <Confirm
                  button="Apply payment"
                  submit={(v) => {
                    const r = d.items.find((i) => i.id === v("invoice"));
                    if (r)
                      post(
                        "allocations",
                        {
                          invoice: r.id,
                          transfer: t.id,
                          kobo: kobo(v("amount")),
                        },
                        r.version,
                      );
                  }}
                >
                  <label>
                    Allocate to invoice
                    <select name="invoice" required defaultValue="">
                      <option disabled value="">
                        Choose the matching record
                      </option>
                      {d.items
                        .filter((i) => t.eligible.includes(i.id))
                        .map((i) => (
                          <option key={i.id} value={i.id}>
                            {i.reference} · {i.location} · {money(i.balance.collectible)}
                          </option>
                        ))}
                    </select>
                  </label>
                  <Price label="Amount to apply" />
                </Confirm>
              )
            ))}
        </article>
      ))}
    </>
  );
}
function Reports({ d, account, post, query }: { d: Desk; account: S["Account"]; post: Post; query: Query }) {
  const m = d.monthly;
  const [result, tell] = useState("");
  const sites = new Map(d.items.map((i) => [i.site, i.location]));
  return (
    <>
      <article className="invoice">
        {d.role === "reviewer" && <h3>Pilot scorecard · simulation</h3>}
        <span className="kicker">Invoice month · WAT · {d.month}</span>
        <div className="figures">
          <div>
            Ordered<strong>{m.ordered_l} L</strong>
          </div>
          <div>
            Accepted<strong>{m.accepted_l} L</strong>
          </div>
          <div>
            Confirmed bills, net<strong>{money(m.billed_kobo)}</strong>
          </div>
          <div>
            Settled deliveries<strong>{money(m.settled_kobo)}</strong>
          </div>
          <div>
            Weighted cost / L<strong>{money(m.weighted_kobo)}</strong>
          </div>
          <div>
            Open cases<strong>{m.cases}</strong>
          </div>
          <div>
            Disputed value<strong>{money(m.disputed_kobo)}</strong>
          </div>
          <div>
            Imported bills<strong>{money(m.imported_kobo)}</strong>
          </div>
          <div>
            Paid by due date
            <strong>
              {m.paid_on_time} / {m.invoice_count}
            </strong>
          </div>
        </div>
        <p>
          Weighted cost uses settled delivery bills and accepted litres. Open cases and imported balances stay
          outside this calculation.
        </p>
        <h3>Collectible today</h3>
        <p>All invoice months · excludes disputes and unverified amounts.</p>
        <div className="figures">
          {Object.entries(d.ageing).map(([k, v]) => (
            <div key={k}>
              {k === "current" ? "Current" : `${k} days`}
              <strong>{money(v)}</strong>
            </div>
          ))}
        </div>
        {d.role !== "reviewer" && (account.site_id || sites.size > 0) && (
          <Confirm
            button="Download redacted CSV"
            submit={async (v) => {
              try {
                const data = await query<{ csv: string }>("exports", {
                  site: account.site_id ?? v("site"),
                  month: d.month,
                  confirmed: true,
                });
                const url = URL.createObjectURL(new Blob([data.csv], { type: "text/csv;charset=utf-8" }));
                const link = document.createElement("a");
                link.href = url;
                link.download = `simulation-${d.month}.csv`;
                link.click();
                setTimeout(() => URL.revokeObjectURL(url), 1000);
                tell("Redacted site export prepared.");
              } catch {
                tell("Export unavailable. Refresh to check your site permissions.");
              }
            }}
          >
            {!account.site_id && (
              <label>
                Site
                <select name="site" required defaultValue="">
                  <option disabled value="">
                    Choose an authorised site
                  </option>
                  {Array.from(sites.entries()).map(([id, title]) => (
                    <option key={id} value={id}>
                      {title}
                    </option>
                  ))}
                </select>
              </label>
            )}
            <small>Invoice rows in integer kobo. No names, references, contacts or evidence.</small>
          </Confirm>
        )}
        <p role="status">{result}</p>
      </article>
      <article className="invoice">
        <h3>Buyer software · simulation</h3>
        <p>Suppliers and basic buyers participate free. No commission, fees or automatic renewal.
        Independent suppliers invoice for fuel. Optional buyer software and training stay separate.</p>
        {account.role === "admin" && d.plan_usage && <>
          <details>
            <summary>Enable a buyer seat or site</summary>
            <Confirm button="Enable for this trial" submit={v => post("subscriptions/enable",{
              member: v("member"), site: account.site_id, month: d.month, confirmed:true
            }, d.plan_version)}>
              <label>Existing team member at this site
                <select name="member" required defaultValue="">
                  <option value="">Choose an authorised person</option>
                  {account.team.filter(t=>t.state==="Active" && t.sites.some(s=>s.id===account.site_id))
                    .map(t=><option key={t.id} value={t.id}>{t.name}</option>)}
                </select>
              </label>
              <label className="tick"><input type="checkbox" required />
                Enable this person and physical site within the simulated plan. Existing roles still apply.
              </label>
            </Confirm>
          </details>
          <p>{d.plan_name} · {d.plan_usage} · simulated until month end</p>
          <button type="button" className="light" onClick={async () => {
            try {
              const r = await query<Record<string, number>>(`reports/buyer/${d.plan_version}/reports`);
              tell(`This site · ${r.cases} cases · ${money(r.disputed_kobo)} under review. No savings assumed.`);
            } catch { tell("Refresh to check plan and site access."); }
          }}>Check site exceptions</button>
        </>}
        {d.trial_ended && (
          <p>Free participation · trial ended for this month. The original record is retained.</p>
        )}
        {account.role === "admin" && d.plan_usage &&
          d.month === dateNow().slice(0, 7) && (
            <details>
              <summary>Return to free participation</summary>
              <Confirm
                button="End trial"
                submit={() => post("subscriptions/downgrade", { month: d.month, confirmed: true }, d.plan_version)}
              >
                <label className="tick">
                  <input type="checkbox" required />
                  End this organisation’s simulated trial. Evidence, statements, corrections, disputes and
                  authorised exports remain available.
                </label>
              </Confirm>
            </details>
          )}
        {account.role === "admin" && !d.plan_version &&
          d.month === dateNow().slice(0, 7) && (
            <details>
              <summary>Simulate a subscription</summary>
              <Confirm
                button="Record trial only"
                submit={(v) =>
                  post(
                    "subscriptions",
                    {
                      plan: v("plan"),
                      month: d.month,
                      confirmed: true,
                    },
                    0,
                  )
                }
              >
                <label>
                  Demo plan
                  <select name="plan">
                    <option>Business</option>
                    <option>Enterprise</option>
                  </select>
                </label>
                <p>Business covers 3 sites and 10 buyer users. Enterprise covers 15 and 50.
                  Enterprise Plus requires contracted limits. Start with this site and your seat.</p>
                <label className="tick">
                  <input type="checkbox" required />
                  Record one fictional month. No collection or automatic renewal.
                </label>
              </Confirm>
            </details>
          )}
      </article>
    </>
  );
}

function Refill({ d, post, site }: { d: Desk; post: Post; site: string }) {
  return (
    <article className="invoice">
      <h3>Next refill</h3>
      {d.refill_date && (
        <>
          <p>
            {d.refill_date <= dateNow() ? "Reminder due" : "Scheduled"} · {d.refill_date} · {d.refill_litres}{" "}
            L
          </p>
          <div className="actions">
            <button
              type="button"
              onClick={() =>
                window.dispatchEvent(
                  new CustomEvent("refill-draft", {
                    detail: { site, litres: d.refill_litres },
                  }),
                )
              }
            >
              Start fresh draft
            </button>
            <button
              type="button"
              className="light"
              onClick={() =>
                post("refills", { site, litres: d.refill_litres, next_date: null }, d.reminder_version)
              }
            >
              Stop reminder
            </button>
          </div>
        </>
      )}
      <Confirm
        button={d.refill_date ? "Change reminder" : "Save reminder"}
        submit={(v) =>
          post("refills", { site, litres: Number(v("litres")), next_date: v("day") }, d.reminder_version)
        }
      >
        <label>
          Reminder date · WAT
          <input type="date" name="day" required min={dateNow()} defaultValue={d.refill_date ?? dateNow()} />
        </label>
        <label>
          Litres
          <input type="number" required name="litres" min="1" max="1000000" defaultValue={d.refill_litres} />
        </label>
        <small>In-app only. Start a new draft yourself and review fresh quotes before approval.</small>
      </Confirm>
    </article>
  );
}

export function Finance({ account, query }: { account: S["Account"]; query: Query }) {
  const [desk, set] = useState<Desk>();
  const [tab, select] = useState("Invoices");
  const [month, period] = useState(dateNow().slice(0, 7));
  const [error, warn] = useState("");
  const [busy, lock] = useState(false);
  const [message, say] = useState("");
  const top = useRef<HTMLDetailsElement>(null);
  const reviewer = account.kind === "operations";
  async function read(value: string) {
    const next = await query<Desk>(`finance/${value}`);
    set(next);
    period(value);
  }
  async function reload(value: string) {
    lock(true);
    warn("");
    say("");
    try {
      await read(value);
    } catch {
      set(undefined);
      warn("Financial records unavailable. Check your assigned role and site.");
    } finally {
      lock(false);
    }
  }
  const post: Post = async (path, body, version) => {
    if (busy) return;
    const key = crypto.randomUUID();
    warn("");
    say("");
    lock(true);
    try {
      try {
        await query(path, body, {
          "If-Match": String(version),
          "Idempotency-Key": key,
        });
      } catch (e) {
        if (e instanceof Error && "status" in e && Number(e.status) < 500) throw e;
        await query(`commands/${key}`).catch(() => {
          throw Error("Refresh and check the latest record before trying again.");
        });
      }
      await read(month);
      say("Recorded in simulation. Review the updated figures.");
    } catch (e) {
      warn(
        e instanceof Error && "status" in e && e.status === 422
          ? "Check the dates, amounts and DEMO references."
          : e instanceof Error
            ? e.message
            : "Refresh before retrying.",
      );
    } finally {
      lock(false);
      top.current?.scrollIntoView({ block: "start" });
    }
  };
  return (
    <section className="paper finance">
      <details
        ref={top}
        onToggle={(e) => {
          if (e.target === e.currentTarget && e.currentTarget.open && !busy) void reload(month);
        }}
      >
        <summary>
          {reviewer ? "Case review" : "Finance & reports"}
          <span>Local demo</span>
        </summary>
        <fieldset disabled={busy}>
          <div className="headline">
            <p>Fictional records · NGN · No funds move</p>
            <button type="button" className="light" onClick={() => void reload(month)}>
              <RefreshCw size={16} />
              Refresh records
            </button>
          </div>
          {error && (
            <p role="alert" className="warning">
              {error}
            </p>
          )}
          <div role="status">{busy ? "Checking records…" : message}</div>
          {desk && (
            <>
              {
                <div className="actions">
                  {[
                    "Invoices",
                    ...(reviewer ? [] : ["Receipts"]),
                    "Reports",
                    ...(desk.can_draft ? ["Refill reminder"] : []),
                  ].map((name) => (
                    <button
                      type="button"
                      key={name}
                      className={name === tab ? "" : "light"}
                      aria-pressed={name === tab}
                      onClick={() => {
                        select(name);
                        say("");
                        warn("");
                      }}
                    >
                      {name}
                    </button>
                  ))}
                </div>
              }
              {tab === "Invoices" && (
                <>
                  {desk.role === "finance" && <NewInvoice desk={desk} post={post} />}
                  {desk.can_draft && desk.refill_date && desk.refill_date <= dateNow() && (
                    <button type="button" className="line" onClick={() => select("Refill reminder")}>
                      Refill reminder due · {desk.refill_litres} L
                      <ArrowRight size={16} />
                    </button>
                  )}
                  {!desk.items.length && (
                    <p>{reviewer ? "No cases for review." : "No invoices for this account and site."}</p>
                  )}
                  {desk.items.map((r) => (
                    <Invoice key={r.id + r.version + r.stage} item={r} query={query} post={post} />
                  ))}
                </>
              )}
              {tab === "Receipts" && <Receipts desk={desk} post={post} />}
              {tab === "Reports" && (
                <>
                  <label>
                    Reporting month
                    <input
                      type="month"
                      value={month}
                      onChange={(e) => {
                        if (e.target.value) void reload(e.target.value);
                      }}
                    />
                  </label>
                  <Reports key={month} d={desk} post={post} account={account} query={query} />
                </>
              )}
              {tab === "Refill reminder" && desk.can_draft && (
                <Refill key={desk.reminder_version} d={desk} post={post} site={account.site_id ?? ""} />
              )}
            </>
          )}
        </fieldset>
      </details>
    </section>
  );
}
