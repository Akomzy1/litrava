"use client";

import { useCallback, useEffect, useRef, useState, type ReactNode } from "react";
import { RefreshCw, ArrowRight, Check } from "lucide-react";
import type { components } from "../lib/api";
import "./jobs.css";

type S = components["schemas"];
type Job = S["Job"];
type Query = <T>(path: string, body?: object, headers?: Record<string, string>) => Promise<T>;
type Send = (job: Job, action: string, body: object) => void;
const money = (n: number) => `₦${(n / 100).toLocaleString("en-NG", { maximumFractionDigits: 2 })}`;
const time = (value: string | number) =>
  `${new Date(value).toLocaleString("en-GB", { timeZone: "Africa/Lagos", day: "numeric", month: "short", hour: "2-digit", minute: "2-digit", second: "2-digit", hourCycle: "h23" })} WAT`;
const local = (iso: string, offset = 0) =>
  new Date(Date.parse(iso) + (60 + offset) * 60000).toISOString().slice(0, 16);
const iso = (value: string) => `${value}:00+01:00`;
const labels: Record<string, string> = {
  awaiting_supplier: "Awaiting supplier",
  booked: "Booked",
  in_transit: "In transit",
  awaiting_receipt: "Awaiting receipt",
  disputed: "Discrepancy open",
  delivered: "Delivery accepted",
  cancelled: "Cancelled",
  expired: "Confirmation expired",
};

function Form({
  title,
  children,
  submit,
  button,
}: {
  title: string;
  children?: ReactNode;
  submit: (field: (name: string) => string) => void;
  button: string;
}) {
  return (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        const data = new FormData(e.currentTarget);
        submit((name) => String(data.get(name) ?? ""));
      }}
    >
      <h3>{title}</h3>
      {children}
      <button type="submit">
        {button}
        <ArrowRight size={16} />
      </button>
    </form>
  );
}

function Actions({ j, send }: { j: Job; send: Send }) {
  const can = (key: string) => j.actions.includes(key);
  const d = j.details;
  const ref = `DEMO-${j.id.slice(0, 8).toUpperCase()}`;
  return (
    <div className="jobActions">
      {can("confirm") && (
        <Form
          title="Reconfirm supply"
          button="Confirm booking"
          submit={(v) => send(j, "confirm", { available: true, dispatch_by: iso(v("by")) })}
        >
          <label>
            Dispatch by · WAT
            <input
              name="by"
              required
              type="datetime-local"
              defaultValue={local(j.arrival, -60)}
              max={local(j.arrival)}
            />
          </label>
          <label className="tick">
            <input type="checkbox" required />
            We have the stock and can meet the quoted arrival.
          </label>
        </Form>
      )}
      {can("payment-reports") &&
        (j.payee ? (
          <Form
            title="Report direct payment"
            button="Report simulated transfer"
            submit={(v) =>
              send(j, "payment-reports", {
                reference: v("ref"),
                amount_kobo: j.total_kobo,
                payee: j.payee,
              })
            }
          >
            <p>
              Reviewed demo payee · {j.seller}
              <br />
              <strong>{j.payee}</strong>
            </p>
            <label>
              Fictional transfer reference
              <input required name="ref" defaultValue={ref} pattern="DEMO-[A-Z0-9]{6,24}" />
            </label>
            <label className="tick">
              <input type="checkbox" required />
              Report {money(j.total_kobo ?? 0)} paid directly to the supplier in simulation.
            </label>
            <small>No real transfer. The supplier’s finance team must confirm receipt.</small>
          </Form>
        ) : (
          <p className="caution">Instructions paused. Payee ownership needs independent verification.</p>
        ))}
      {can("received") && (
        <Form
          title="Check the supplier’s records"
          button="Record finance decision"
          submit={(v) => send(j, "receipts", { decision: v("decision") })}
        >
          <p>
            {d.reference} · {money(Number(d.amount_kobo))}
          </p>
          <label>
            Did the simulated funds clear?
            <select name="decision" required defaultValue="">
              <option value="" disabled>
                Choose a decision
              </option>
              <option value="received">Cleared in full</option>
              <option value="contested">Contest this report</option>
            </select>
          </label>
        </Form>
      )}
      {can("assignments") && (
        <Form
          title="Assign your crew"
          button="Assign supplier crew"
          submit={(v) => send(j, "assignments", { team: v("crew") })}
        >
          <label>
            Supplier driver and vehicle
            <select name="crew" required defaultValue="">
              <option value="" disabled>
                Choose crew
              </option>
              <option value="Crew A">Demo driver A · Demo tanker A</option>
              <option value="Crew B">Demo driver B · Demo tanker B</option>
            </select>
          </label>
          <small>Only your company controls the crew. Departure requires confirmed payment.</small>
        </Form>
      )}
      {(can("depart") || can("update")) && (
        <Form
          title="Supplier update"
          button={can("depart") ? "Report departure" : "Update arrival"}
          submit={(v) =>
            send(j, "milestones", { action: can("depart") ? "depart" : "update", eta: iso(v("eta")) })
          }
        >
          <label>
            Estimated arrival · WAT
            <input name="eta" type="datetime-local" required defaultValue={local(String(d.eta))} />
          </label>
        </Form>
      )}
      {can("ticket") && (
        <Form
          title="Delivery evidence"
          button="Submit meter ticket"
          submit={(v) =>
            send(j, "milestones", {
              action: "ticket",
              ticket: v("ticket"),
              reported_l: Number(v("reported")),
            })
          }
        >
          <label>
            Simulated meter ticket
            <input
              name="ticket"
              required
              pattern="METER-[A-Z0-9]{4,20}"
              defaultValue={ref.replace("DEMO", "METER")}
            />
          </label>
          <label>
            Meter reading · litres
            <input name="reported" type="number" min="0" max="1000000" required />
          </label>
          <small>The server records the submission time. Recipient acceptance is separate.</small>
        </Form>
      )}
      {can("responses") && (
        <Form
          title="Check the delivery"
          button="Record accepted litres"
          submit={(v) =>
            send(j, "responses", {
              accepted_l: Number(v("litres")),
              issue: v("issue"),
              evidence: v("proof"),
              confirmed: true,
            })
          }
        >
          <label>
            Accepted litres
            <input name="litres" type="number" min="0" max={j.litres} required />
          </label>
          <label>
            Report a problem
            <select name="issue">
              <option value="none">No other issue</option>
              <option value="quantity">Quantity</option>
              <option value="quality">Quality concern</option>
              <option value="other">Other</option>
            </select>
          </label>
          <label>
            Evidence ID for a discrepancy
            <input name="proof" placeholder="DEMO-SHORT30" pattern="DEMO-[A-Z0-9]{4,20}" />
          </label>
          <label className="tick">
            <input type="checkbox" required />I checked the ticket and confirm my accepted volume.
          </label>
        </Form>
      )}
      {(can("resolved with buyer") || can("accept resolution")) && (
        <Form
          title="Confirm external resolution"
          button="Acknowledge resolution"
          submit={() =>
            send(j, "receipts", {
              decision: can("accept resolution") ? "accept resolution" : "resolved with buyer",
            })
          }
        >
          <label className="tick">
            <input required type="checkbox" />
            The parties resolved this simulated payment directly. No refund is issued here.
          </label>
        </Form>
      )}
      {(can("withdraw") || can("cancel")) && (
        <details className="stopJob">
          <summary>{can("withdraw") ? "Withdraw unbooked request" : "Cancel as supplier"}</summary>
          <Form
            title="Close this booking"
            button="Confirm cancellation"
            submit={(v) =>
              send(j, "cancel", { reason: can("withdraw") ? "buyer withdrawal" : v("reason") })
            }
          >
            {can("cancel") && (
              <label>
                Supplier reason
                <select name="reason">
                  <option>stock unavailable</option>
                  <option>missed dispatch</option>
                  <option>vehicle unavailable</option>
                </select>
              </label>
            )}
            <p>No fee. Any payment must be resolved before a replacement.</p>
          </Form>
        </details>
      )}
    </div>
  );
}

function Booking({ j, send }: { j: Job; send: Send }) {
  const d = j.details;
  const closed = ["cancelled", "expired"].includes(j.status);
  return (
    <article className="job">
      <div className="headline">
        <span className="kicker">
          AGO / {j.id.slice(0, 8)} · v{j.version}
        </span>
        <strong className={j.fee_frozen ? "flag" : "badge"}>{labels[j.status]}</strong>
      </div>
      <h3>
        {j.litres.toLocaleString()} L · {j.seller}
      </h3>
      <p>{[j.location, j.recipient].filter(Boolean).join(" · ")}</p>
      {j.status === "awaiting_supplier" && (
        <p className="caution">
          Supplier must confirm before {time(j.confirm_by)}. After five minutes the approval expires.
        </p>
      )}
      {closed && (
        <p>
          {d.reason}{" "}
          {j.payment && !["unpaid", "resolved"].includes(j.payment)
            ? "Payment resolution required from supplier finance and buyer."
            : "No replacement was invited. The buyer can refresh Diesel requests to review a new round."}
        </p>
      )}
      <div className="jobFacts">
        {j.total_kobo != null && (
          <div>
            Delivered total<strong>{money(j.total_kobo)}</strong>
            {money(j.unit_kobo ?? 0)}/L fuel
          </div>
        )}
        <div>
          Arrival<strong>{time(d.eta ?? j.arrival)}</strong>Due by {time(j.deadline)}
        </div>
        {j.payment && (
          <div>
            Prepayment<strong>{j.payment}</strong>
            {d.invoice ?? "Awaiting booking"}
            {d.due && (
              <>
                <br />
                Due {time(d.due)}
              </>
            )}
          </div>
        )}
        {d.dispatch_by && (
          <div>
            Dispatch by<strong>{time(d.dispatch_by)}</strong>
            {d.vehicle ? `${d.driver} · ${d.vehicle}` : "Awaiting assignment"}
          </div>
        )}
        {d.ticket && (
          <div>
            {d.ticket}
            <strong>{d.reported_l} L reported</strong>
            {time(d.ticket_at)}
          </div>
        )}
        {d.accepted_at && (
          <div>
            {d.receipt ?? "Recipient record"}
            <strong>{d.accepted_l} L accepted</strong>
            {time(d.accepted_at)}
          </div>
        )}
      </div>
      {d.reference && (
        <p>
          Transfer · {d.reference} · {money(Number(d.amount_kobo))} reported {time(d.reported_at)}
          {d.cleared_at ? ` · cleared ${time(d.cleared_at)}` : ""}
        </p>
      )}
      {d.resolution && <p>{d.resolution}</p>}
      {j.fee_frozen && (
        <div className="caution">
          <strong>{j.short_l ? `${j.short_l} L short` : "Delivery under review"} · fee frozen</strong>
          <br />
          Case {j.id.slice(0, 8)} · {d.issue} · {d.evidence}. No automatic refund.
        </div>
      )}
      {j.alerts.length > 0 && (
        <ul aria-label="Local updates">
          {j.alerts.map((note) => (
            <li key={note}>
              <Check size={15} />
              {note}
            </li>
          ))}
        </ul>
      )}
      <Actions j={j} send={send} />
    </article>
  );
}

export function Jobs({ account, query }: { account: S["Account"]; query: Query }) {
  const panel = useRef<HTMLDetailsElement>(null);
  const [jobs, set] = useState<Job[]>([]);
  const [alerts, show] = useState<string[]>([]);
  const [busy, wait] = useState(false);
  const [error, warn] = useState("");
  const [notice, say] = useState("");
  const ops = account.kind === "operations";
  const refresh = useCallback(
    async (message = "Updated just now.") => {
      wait(true);
      warn("");
      say("");
      try {
        if (ops) show(await query<string[]>("booking-alerts"));
        else set(await query<Job[]>("bookings"));
        say(message);
      } catch {
        set([]);
        show([]);
        warn("Could not verify current records. Refresh or sign in again.");
      } finally {
        wait(false);
      }
    },
    [ops, query],
  );
  useEffect(() => {
    function open() {
      const el = panel.current;
      if (!el) return;
      if (el.open) void refresh();
      else el.open = true;
      el.scrollIntoView({ block: "start" });
    }
    window.addEventListener("booking-changed", open);
    return () => window.removeEventListener("booking-changed", open);
  }, [refresh]);
  useEffect(() => {
    if (busy || !panel.current?.open) return;
    const due = jobs
      .filter((j) => j.status === "awaiting_supplier")
      .map((j) => Date.parse(j.confirm_by));
    if (!due.length) return;
    const timer = setTimeout(() => void refresh(), Math.max(1500, Math.min(...due) - Date.now() + 200));
    return () => clearTimeout(timer);
  }, [jobs, busy, refresh]);
  const send: Send = async (job, action, body) => {
    if (busy) return;
    const key = crypto.randomUUID();
    wait(true);
    warn("");
    say("");
    try {
      const route = action === "responses" ? "deliveries" : "bookings";
      await query(`${route}/${job.id}/${action}`, body, {
        "Idempotency-Key": key,
        "If-Match": String(job.version),
      });
      await refresh("Check the updated delivery record below.");
    } catch (e) {
      if (e instanceof Error && "status" in e && Number(e.status) < 500)
        warn(
          e.message.includes("[object")
            ? "Check the form and use fictional references only."
            : e.message,
        );
      else {
        const receipt = await query(`commands/${key}`).catch(() => null);
        await refresh(receipt ? "Change recorded." : "Check current status before retrying.");
      }
    } finally {
      wait(false);
      panel.current?.scrollIntoView({ block: "start" });
    }
  };
  return (
    <section className="paper procurement deliveries">
      <details
        ref={panel}
        onToggle={(e) => {
          if (e.currentTarget.open && !busy) void refresh();
        }}
      >
        <summary>
          {ops ? "Delivery alerts" : "Deliveries"} <span>Local demo</span>
        </summary>
        <fieldset disabled={busy}>
          <div className="headline">
            <p>Independent suppliers arrange delivery. All updates are simulated.</p>
            <button type="button" className="light" onClick={() => void refresh()}>
              <RefreshCw size={16} />
              Refresh deliveries
            </button>
          </div>
          <div role="status">{busy ? "Checking…" : notice}</div>
          {error ? (
            <p className="caution" role="alert">
              {error}
            </p>
          ) : null}
          {ops
            ? alerts.map((note) => <p key={note}>{note}</p>)
            : jobs.map((j) => <Booking key={j.id + j.version} j={j} send={send} />)}
          {!error && !busy && !jobs.length && !alerts.length && (
            <p>No current records for this account and site.</p>
          )}
        </fieldset>
      </details>
    </section>
  );
}
