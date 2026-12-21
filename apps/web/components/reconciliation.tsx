"use client";
import { useState } from "react";
import type { components } from "../lib/api";
import "./reconciliation.css";

type S = components["schemas"];
type Review = S["AccountReview"];
type Query = <T>(path: string, body?: object, headers?: Record<string, string>) => Promise<T>;
const money = (amount: number) =>
  `₦${(amount / 100).toLocaleString("en-NG", { minimumFractionDigits: 2 })}`;
const actions: Record<string, string> = {
  purchase: "Record outside PO",
  line: "Record invoice breakdown",
  drop: "Record independent drop",
  confirm: "Confirm statement",
  difference: "Flag a difference",
  refund: "Propose recorded refund",
  reverse: "Propose credit reversal",
  approve: "Accept adjustment",
  decline: "Decline adjustment",
};
function EntryForm({ choices, submit }: { choices: string[]; submit: (data: FormData) => void }) {
  const [action, choose] = useState(choices[0]);
  const volume = ["purchase", "line"].includes(action);
  const adjustment = ["reverse", "refund", "approve", "decline"].includes(action);
  return (
    <form
      className="check-form"
      onSubmit={(e) => {
        e.preventDefault();
        submit(new FormData(e.currentTarget));
      }}
    >
      <label>
        Review action
        <select name="action" value={action} onChange={(e) => choose(e.target.value)}>
          {choices.map((c) => (
            <option key={c} value={c}>
              {actions[c]}
            </option>
          ))}
        </select>
      </label>
      <label>
        Unique evidence reference
        <input
          name="reference"
          required
          placeholder="DEMO-001"
          pattern={"[A-Z][A-Z0-9\\-]{2,39}"}
          maxLength={40}
        />
      </label>
      {(volume || action === "drop") && (
        <label>
          {volume ? "Quantity" : "Accepted"} in litres
          <input required type="number" min={volume ? 1 : 0} name="litres" />
        </label>
      )}
      {action === "drop" && (
        <label>
          Rejected litres
          <input required type="number" min={0} name="rejected" defaultValue={0} />
        </label>
      )}
      {volume &&
        ["rate", "freight", "tax"].map((n, i) => (
          <label key={n}>
            {["Unit price per litre", "Delivery fee", "Tax"][i]} in ₦
            <input type="number" name={n} min={i === 0 ? 0.01 : 0} step="0.01" required />
          </label>
        ))}
      {adjustment && (
        <label>
          {action === "reverse" ? "Credit note" : action === "refund" ? "Original invoice" : "Proposal"}{" "}
          reference
          <input name="target" required maxLength={40} />
        </label>
      )}
      {["reverse", "refund"].includes(action) && (
        <label>
          Exact amount in ₦
          <input name="amount" type="number" min="0.01" step="0.01" required />
        </label>
      )}
      <label className="attest">
        <input type="checkbox" required />I checked this evidence. Simulation only. No money moves.
      </label>
      <button type="submit">{actions[action]}</button>
    </form>
  );
}

export function Reconciliation({ query }: { query: Query }) {
  const [views, show] = useState<Review[]>();
  const [message, say] = useState("");
  const [busy, lock] = useState(false);
  async function run(fn: () => Promise<string>) {
    lock(true);
    say("");
    try {
      const note = await fn();
      show(await query<Review[]>("reconciliation"));
      say(note);
    } catch (e) {
      say(
        e instanceof Error && !e.message.includes("object")
          ? e.message
          : "Check the evidence fields and refresh.",
      );
    } finally {
      lock(false);
    }
  }
  function refresh() {
    void run(async () => "");
  }
  function submit(view: Review, invoice: string, fields: FormData) {
    const data: Record<string, unknown> = {
      invoice,
      snapshot: view.snapshot,
      confirmed: true,
    };
    fields.forEach((v, n) => {
      data[n] = ["rate", "freight", "tax", "amount"].includes(n)
        ? Math.round(Number(v) * 100)
        : ["litres", "rejected"].includes(n)
          ? Number(v)
          : v;
    });
    void run(async () => {
      await query("reconciliation/events", data, {
        "If-Match": String(view.version),
        "Idempotency-Key": crypto.randomUUID(),
      });
      return "Evidence recorded. Review the updated statement.";
    });
  }
  function download(view: Review) {
    void run(async () => {
      const pack = await query<Record<string, string>>("reconciliation/export", {
        invoice: view.rows[0].id,
        snapshot: view.snapshot,
        confirmed: true,
      });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(
        new Blob([JSON.stringify(pack, null, 2)], { type: "application/json" }),
      );
      a.download = `litrava-${view.snapshot.slice(0, 12)}.json`;
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 1000);
      return "Evidence pack downloaded. Access recorded.";
    });
  }
  return (
    <details
      className="paper statement-review"
      onToggle={(e) => {
        if (e.currentTarget.open && !views && !busy) refresh();
      }}
    >
      <summary>Receipts &amp; statement review</summary>
      <p>Independent counts and monthly statements by site and supplier. Fictional evidence only.</p>
      <fieldset disabled={busy}>
        <button className="light" type="button" onClick={refresh}>
          Refresh statements
        </button>
        <p role="status">{busy ? "Checking records…" : message}</p>
        {views?.length === 0 && <p>No eligible records for this account.</p>}
        {views?.map((view) => (
          <article key={view.snapshot + view.version}>
            <header>
              <small>
                {view.status} · {view.snapshot.slice(0, 12)}
              </small>
              <h3>{view.name}</h3>
            </header>
            {view.role !== "recipient" && (
              <>
                <p>
                  Current month · WAT · verified invoices only. Advances remain separate until allocated.
                </p>
                <dl>
                  {Object.entries(view.totals).map(([name, value]) => (
                    <div key={name}>
                      <dt>{name}</dt>
                      <dd>{money(value)}</dd>
                    </div>
                  ))}
                </dl>
                {view.decisions.map((entry) => (
                  <p key={entry}>{entry}</p>
                ))}
                {view.status !== "Unverified invoices" && (
                  <EntryForm
                    choices={["confirm", "difference"]}
                    submit={(data) => submit(view, view.rows[0].id, data)}
                  />
                )}
                <button type="button" className="light" onClick={() => download(view)}>
                  Download evidence pack
                </button>
              </>
            )}
            {view.rows.map((row) => (
              <details key={row.id}>
                <summary>{row.label}</summary>
                {row.detail.map((detail) => (
                  <p key={detail}>{detail}</p>
                ))}
                {row.options.length > 0 && (
                  <EntryForm choices={row.options} submit={(data) => submit(view, row.id, data)} />
                )}
              </details>
            ))}
          </article>
        ))}
      </fieldset>
    </details>
  );
}
