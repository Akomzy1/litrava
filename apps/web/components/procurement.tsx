"use client";

import { ArrowRight, Check, MapPin, RefreshCw } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import type { components } from "../lib/api";
import { AskLink } from "./assistant";
import "./procurement.css";

type S = components["schemas"];
type Plan = S["Plan"];
type Desk = S["Desk"];
type Purchase = S["Purchase"];
type Dispatch = S["Dispatch"];
type Offer = S["Offer"];
type Query = <T>(path: string, body?: object, headers?: Record<string, string>) => Promise<T>;
type Run = (work: () => Promise<string>) => void;
type Write = (path: string, body: object, version: number) => Promise<Desk>;
const money = (n: number) => `₦${(n / 100).toLocaleString("en-NG", { maximumFractionDigits: 2 })}`;
const stamp = (v: string) =>
  new Date(v).toLocaleString("en-GB", {
    timeZone: "Africa/Lagos",
    day: "numeric",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
    hourCycle: "h23",
  });
const local = (v: string | number) =>
  new Date(new Date(v).getTime() + 3600000).toISOString().slice(0, 16);
const date = (v: string) => `${v}:00+01:00`;
const kobo = (v: string) => {
  const [base, frac = ""] = v.split(".");
  if (!/^\d+(\.\d{1,2})?$/.test(v)) throw Error("Use naira and up to two decimal places.");
  return Number(base) * 100 + Number(frac.padEnd(2, "0"));
};

function initial(site: string, home: boolean, litres = 600, preferred = false): Plan {
  const day = local(Date.now() + 86400000).slice(0, 10);
  return {
    site,
    litres,
    mode: preferred ? "private" : "marketplace",
    access: "standard",
    recipient: home ? "Household owner" : "Facilities desk",
    frequency: "once",
    preference: "none",
    payment: "prepaid",
    budget_kobo: null,
    budget_unit: null,
    earliest: date(`${day}T12:00`),
    deadline: date(`${day}T15:00`),
    replies_by: date(`${day}T10:00`),
    benchmark: false,
  };
}

function WindowLine({ plan: p }: { plan: Plan | Dispatch }) {
  return (
    <p>
      {stamp(p.earliest)} – {stamp(p.deadline).slice(-5)} WAT · {p.access} access
      <br />
      Replies by {stamp(p.replies_by)} WAT
    </p>
  );
}

function Editor({
  start,
  site,
  review,
  save,
  exit,
}: {
  start: Plan;
  site: string;
  review: (plan: Plan) => void;
  save?: (plan: Plan) => void;
  exit: () => void;
}) {
  const [p, set] = useState(start);
  const [budget, amount] = useState(start.budget_kobo ? String(start.budget_kobo / 100) : "");
  const [period, unit] = useState<"month" | "delivery">(start.budget_unit ?? "delivery");
  function select<K extends keyof Plan>(field: K, label: string, options: Record<string, string>) {
    return (
      <label>
        {label}
        <select
          name={field}
          value={String(p[field])}
          onChange={(e) => set({ ...p, [field]: e.target.value })}
        >
          {Object.entries(options).map(([id, title]) => (
            <option key={id} value={id}>
              {title}
            </option>
          ))}
        </select>
      </label>
    );
  }
  function when(field: "earliest" | "deadline" | "replies_by", label: string) {
    return (
      <label>
        {label} · WAT
        <input
          type="datetime-local"
          name={field}
          required
          value={p[field] ? local(p[field]) : ""}
          onChange={(e) => set({ ...p, [field]: e.target.value ? date(e.target.value) : "" })}
        />
      </label>
    );
  }
  return (
    <form
      className="plan"
      onSubmit={(e) => {
        e.preventDefault();
        const data = {
          ...p,
          budget_kobo: budget ? kobo(budget) : null,
          budget_unit: budget ? period : null,
        };
        if (save && (e.nativeEvent as SubmitEvent).submitter?.id === "keep") save(data);
        else review(data);
      }}
    >
      <span className="kicker">
        <MapPin size={16} /> {site} · saved delivery pin
      </span>
      <h3>Plan one diesel delivery</h3>
      <div className="fields">
        <label>
          Litres of AGO
          <input
            name="litres"
            required
            min="1"
            max="1000000"
            type="number"
            value={p.litres || ""}
            onChange={(e) => set({ ...p, litres: Number(e.target.value) })}
          />
        </label>
        {select("mode", "Who can quote?", {
          marketplace: "Marketplace",
          private: "My supplier only",
          hybrid: "My supplier + marketplace",
        })}
        {select("frequency", "How often do you need diesel?", {
          once: "Just once",
          weekly: "Weekly",
          monthly: "Monthly",
        })}
        {when("replies_by", "Reply deadline")}
        {when("earliest", "Earliest delivery")}
        {when("deadline", "Deliver by")}
        {select("recipient", "Recipient at site", {
          "Site contact": "Site contact",
          "Facilities desk": "Facilities desk",
          "Household owner": "Household owner",
        })}
        {select("access", "Access required", {
          standard: "Standard access",
          compact: "Compact vehicle only",
        })}
        {select("payment", "Required payment terms", {
          prepaid: "Prepaid",
          credit: "Credit required",
        })}
        <label>
          Delivered budget · ₦ (optional)
          <input
            inputMode="decimal"
            pattern="[0-9]+([.][0-9]{1,2})?"
            maxLength={12}
            value={budget}
            placeholder="No limit"
            onChange={(e) => amount(e.target.value)}
          />
        </label>
        <label>
          Budget period
          <select
            value={period}
            onChange={(e) => unit(e.target.value === "month" ? "month" : "delivery")}
          >
            <option value="delivery">Per delivery</option>
            <option value="month">Monthly</option>
          </select>
        </label>
        {select("preference", "Preference (optional)", {
          none: "No preference",
          nearby: "Within 5 km",
          earliest: "Short lead time for this window",
        })}
      </div>
      <label className="tick">
        <input
          type="checkbox"
          checked={p.benchmark}
          onChange={(e) => set({ ...p, benchmark: e.target.checked })}
        />
        Compare against my usual supplier when both quotes qualify
      </label>
      <p>
        Choose a single day between 08:00 and 18:00 WAT. Replies must close before delivery. Only you and
        your authorised team can see this draft.
      </p>
      <div className="actions">
        <button type="submit">
          {save ? "Save & find suppliers" : "Review recipients"} <ArrowRight size={18} />
        </button>
        {save && (
          <button className="light" id="keep" type="submit">
            Save draft only
          </button>
        )}
        <button className="light" type="button" onClick={exit}>
          Leave editor
        </button>
      </div>
    </form>
  );
}

function Review({
  replacement,
  list,
  plan: p,
  site,
  send,
  edit,
  prefer,
}: {
  replacement: boolean;
  list: S["Shortlist"];
  plan: Plan;
  site: string;
  send: (ids: string[]) => void;
  edit: () => void;
  prefer: (id: string | null) => void;
}) {
  const [ids, choose] = useState<string[]>([]);
  const [page, show] = useState(0);
  const [confirmed, confirm] = useState(false);
  const selected = list.options.filter((c) => ids.includes(c.supplier));
  const valid =
    ids.length > 0 &&
    (p.mode !== "private" || ids.length === 1) &&
    (p.mode !== "hybrid" || (ids.length > 1 && selected.some((c) => c.existing)));
  return (
    <article>
      <span className="kicker">
        {replacement ? "Replacement · " : ""}02 / Review · {p.mode} · {site}
      </span>
      <h3>
        {p.litres.toLocaleString()} L of AGO · {p.payment}
      </h3>
      <WindowLine plan={p} />
      <p>
        {p.recipient} · {p.frequency} need ·{" "}
        {p.budget_kobo ? `${money(p.budget_kobo)} per ${p.budget_unit}` : "No budget limit"}
      </p>
      {list.messages.map((m) => (
        <p key={m} className="caution">
          {m}
        </p>
      ))}
      {!list.options.length && (
        <p>
          Keep this draft, revise your requirements or choose another site. Coverage alerts are disabled
          in simulation.
        </p>
      )}
      <div className="quotes">
        {list.options.slice(page, page + 3).map((c) => (
          <article key={c.supplier} className="slip">
            <span className="kicker">
              {c.preferred ? "Preferred" : c.existing ? "Connected" : "Marketplace"}
              {c.agreement ? ` · Terms v${c.agreement}` : ""}
            </span>
            <label className="tick">
              <input
                type="checkbox"
                checked={ids.includes(c.supplier)}
                onChange={(e) => {
                  confirm(false);
                  choose(
                    e.target.checked
                      ? [...(p.mode === "private" ? [] : ids), c.supplier]
                      : ids.filter((id) => id !== c.supplier),
                  );
                }}
              />
              {c.name}
            </label>
            <p>
              {c.minimum_l}–{c.capacity_l} L · {money(c.delivery_kobo)} delivery
              <br />
              {(c.metres / 1000).toFixed(1)} km straight line · {c.lead_minutes} min minimum lead
            </p>
            <p>
              {c.preferred_match ? "Fits your preference. " : ""}
              {c.fixed_kobo ? `${money(c.fixed_kobo)}/L fixed. ` : "Price and "}
              arrival · Awaiting quote
            </p>
            {c.existing && (
              <button
                type="button"
                className="light"
                onClick={() => prefer(c.preferred ? null : c.supplier)}
              >
                {c.preferred ? "Remove preference" : "Set as preferred"}
              </button>
            )}
          </article>
        ))}
      </div>
      <div className="actions">
        {page > 0 && (
          <button type="button" className="light" onClick={() => show(page - 3)}>
            Previous three
          </button>
        )}
        {page + 3 < list.options.length && (
          <button type="button" className="light" onClick={() => show(page + 3)}>
            More suppliers
          </button>
        )}
      </div>
      {list.options.length > 0 && (
        <>
          <p>
            {p.mode === "hybrid"
              ? "Choose a connected supplier and at least one alternative. "
              : p.mode === "private"
                ? "Choose one connected supplier. "
                : ""}
            Only the neighbourhood, litres, access, times and prepaid terms are shared. Your pin, contact
            and budget stay private.
          </p>
          {ids.length > 0 && (
            <label className="tick">
              <input type="checkbox" checked={confirmed} onChange={(e) => confirm(e.target.checked)} />I
              confirm {replacement ? "a replacement" : "one delivery"} request to{" "}
              {selected.map((c) => c.name).join(", ")}. This replaces any earlier round for this request.
            </label>
          )}
        </>
      )}
      <div className="actions">
        {list.options.length > 0 && (
          <button type="button" disabled={!valid || !confirmed} onClick={() => send(ids)}>
            Invite selected suppliers
          </button>
        )}
        <button type="button" className="light" onClick={edit}>
          Edit plan
        </button>
      </div>
    </article>
  );
}

function Reminder({ item }: { item: Purchase }) {
  if (item.plan.frequency === "once") return null;
  const day = new Date(`${local(item.plan.earliest).slice(0, 10)}T00:00:00Z`);
  if (item.plan.frequency === "weekly") day.setUTCDate(day.getUTCDate() + 7);
  else {
    const target = day.getUTCDate();
    day.setUTCMonth(day.getUTCMonth() + 1, 1);
    const last = new Date(Date.UTC(day.getUTCFullYear(), day.getUTCMonth() + 1, 0));
    day.setUTCDate(Math.min(target, last.getUTCDate()));
  }
  day.setUTCDate(day.getUTCDate() - 1);
  const when = day.toISOString().slice(0, 10).replaceAll("-", "");
  const file = [
    "BEGIN:VCALENDAR",
    "VERSION:2.0",
    "PRODID:-//LitravaEnergies//Local simulation//EN",
    "BEGIN:VEVENT",
    `UID:${item.id}-${item.version}@local.invalid`,
    `DTSTAMP:${new Date().toISOString().slice(0, 19).replace(/[-:]/g, "")}Z`,
    `DTSTART;VALUE=DATE:${when}`,
    "SUMMARY:Review next diesel request (simulation)",
    "END:VEVENT",
    "END:VCALENDAR",
    "",
  ].join("\r\n");
  return (
    <a
      className="back"
      download="diesel-reminder.ics"
      href={`data:text/calendar;charset=utf-8,${encodeURIComponent(file)}`}
    >
      Save a calendar reminder for the day before your next delivery
    </a>
  );
}

function Cost({ o }: { o: Offer }) {
  return (
    <>
      <div className="grand">{money(o.total_kobo)}</div>
      <strong>{money(o.delivered_unit_kobo)}/L delivered</strong>
      <p>
        {money(o.unit_kobo)}/L fuel
        <br />
        {money(o.delivery_kobo)} delivery · {money(o.additional_kobo)} other
        <br />
        Taxes included · prepaid
      </p>
      <p>
        Arrival {stamp(o.arrival)} WAT
        <br />
        Expires {stamp(o.expires)} WAT
      </p>
    </>
  );
}
function Compare({
  item,
  review,
  canReview,
}: {
  item: Purchase;
  review: (offer: Offer) => void;
  canReview: boolean;
}) {
  const [order, sort] = useState("total");
  const c = item.comparison;
  if (!c) return null;
  const offers =
    order === "total"
      ? c.offers
      : [...c.offers].sort(
          (a, b) =>
            Number(!!a.reason) - Number(!!b.reason) || Date.parse(a.arrival) - Date.parse(b.arrival),
        );
  return (
    <>
      {c.waiting.length > 0 && (
        <p>
          {Date.now() >= Date.parse(item.plan.replies_by) ? "No reply" : "Awaiting reply"} ·{" "}
          {c.waiting.join(", ")}
        </p>
      )}
      {c.declined.length > 0 && <p>Declined · {c.declined.join(", ")}</p>}
      {!c.best && (
        <p className="caution">
          No eligible offer yet. Refresh to check replies, revise the window or ask your site
          administrator for help.
        </p>
      )}
      {c.thin && (
        <p className="caution">Only one eligible quote after 15 minutes. You can still review it.</p>
      )}
      {c.saving_kobo != null && (
        <p>
          <strong>{money(c.saving_kobo)} less</strong> than your connected supplier for the same
          delivery.
        </p>
      )}
      {offers.length > 1 && (
        <label className="sort">
          Sort offers
          <select value={order} onChange={(e) => sort(e.target.value)}>
            <option value="total">Delivered total</option>
            <option value="arrival">Arrival time</option>
          </select>
        </label>
      )}
      <div className="quotes">
        {offers.map((o) => {
          const best = c.best === o.id;
          return (
            <article key={o.id} className={best ? "slip best" : "slip"}>
              <span className="kicker">
                {o.reason ? "Excluded" : best ? "Recommended · best eligible total" : "Eligible"} · v
                {o.revision}
              </span>
              <h3>{o.name}</h3>
              <Cost o={o} />
              <p>
                {o.existing ? "Existing supplier" : "Marketplace"} ·{" "}
                {o.resolved && o.otif !== null
                  ? `${o.otif}% on time and in full (${o.resolved} resolved)`
                  : "No history"}
                <br />
                Your site · No booking history
              </p>
              {o.reason ? (
                <strong className="caution">{o.reason}</strong>
              ) : (
                canReview && (
                  <button type="button" onClick={() => review(o)}>
                    Preview {o.name}
                  </button>
                )
              )}
            </article>
          );
        })}
      </div>
    </>
  );
}

function Reply({
  row: r,
  reply,
  decline,
}: {
  row: Dispatch;
  reply: (body: S["Bid"]) => void;
  decline: () => void;
}) {
  const [bid, check] = useState<S["Bid"]>();
  const [error, warn] = useState("");
  const [leaving, withdraw] = useState(false);
  return (
    <article className="deal">
      <span className="kicker">Private · {r.neighbourhood} · prepaid</span>
      <h3>{r.litres} L of AGO</h3>
      <WindowLine plan={r} />
      {r.offer && (
        <div className="slip">
          <strong>Your quote · v{r.offer.revision}</strong>
          <Cost o={r.offer} />
          {r.offer.reason}
        </div>
      )}
      {r.reason ? (
        <p>{r.reason}</p>
      ) : (
        <>
          <p>
            Delivery charge · {money(r.delivery_kobo ?? 0)}. Confirm stock and include every tax in your
                prices. Suppliers participate free at launch.
          </p>
          <form
            className="plan"
            hidden={!!bid}
            onSubmit={(e) => {
              e.preventDefault();
              const data = new FormData(e.currentTarget);
              const val = (key: string) => String(data.get(key));
              try {
                warn("");
                check({
                  unit_kobo: kobo(val("rate")),
                  delivery_kobo: r.delivery_kobo ?? 0,
                  additional_kobo: kobo(val("other")),
                  arrival: date(val("arrival")),
                  expires: date(val("expires")),
                  stock: true,
                  tax_included: true,
                });
              } catch {
                warn("Enter prices with up to two decimal places.");
              }
            }}
          >
            <div className="fields">
              <label>
                Fuel price per litre · ₦
                <input
                  name="rate"
                  inputMode="decimal"
                  required
                  maxLength={10}
                  readOnly={!!r.fixed_kobo}
                  defaultValue={
                    r.fixed_kobo ? r.fixed_kobo / 100 : r.offer ? r.offer.unit_kobo / 100 : ""
                  }
                />
              </label>
              <label>
                Additional charges · ₦
                <input
                  name="other"
                  inputMode="decimal"
                  required
                  maxLength={12}
                  defaultValue={(r.offer?.additional_kobo ?? 0) / 100}
                />
              </label>
              <label>
                Arrival · WAT
                <input
                  type="datetime-local"
                  name="arrival"
                  defaultValue={local(r.offer?.arrival ?? r.earliest)}
                  required
                />
              </label>
              <label>
                Quote expires · WAT
                <small>Allow time for review after the reply deadline.</small>
                <input
                  type="datetime-local"
                  name="expires"
                  defaultValue={local(r.offer?.expires ?? r.earliest)}
                  required
                />
              </label>
            </div>
            <label className="tick">
              <input type="checkbox" required />I confirm stock and all taxes are included.
            </label>
            {error && <strong role="alert">{error}</strong>}
            <button type="submit">Review private quote</button>
          </form>
          {bid && (
            <div className="slip">
              <h3>Confirm version {r.version + 1}</h3>
              <p>
                {money(bid.unit_kobo)}/L + {money(bid.delivery_kobo)} delivery +{" "}
                {money(bid.additional_kobo)} other
                <br />
                Arrival {stamp(bid.arrival)} WAT · expires {stamp(bid.expires)} WAT
              </p>
              <div className="actions">
                <button type="button" onClick={() => reply(bid)}>
                  Submit private quote
                </button>
                <button className="light" type="button" onClick={() => check(undefined)}>
                  Edit quote
                </button>
              </div>
            </div>
          )}
          <button className="light" type="button" onClick={() => withdraw(!leaving)}>
            {leaving ? "Keep invitation" : r.offer ? "Withdraw quote" : "Decline invitation"}
          </button>
          {leaving && (
            <button type="button" onClick={decline}>
              Confirm withdrawal
            </button>
          )}
        </>
      )}
    </article>
  );
}

type Editing = { plan: Plan; item?: Purchase; list?: S["Shortlist"] };
export function Procurement({ account, query }: { account: S["Account"]; query: Query }) {
  const [desk, display] = useState<Desk>();
  const [editing, edit] = useState<Editing>();
  const [preview, view] = useState<{ result: S["Approval"]; item: Purchase }>();
  const [notice, say] = useState("");
  const [busy, lock] = useState(false);
  const [error, warn] = useState("");
  const panel = useRef<HTMLDetailsElement>(null);
  const buyer = account.kind !== "supplier";
  const site = account.sites.find((s) => s.id === account.site_id);
  const home = account.kind === "household";
  useEffect(() => {
    const draft = async (event: Event) => {
      if (
        !(event instanceof CustomEvent) ||
        !panel.current ||
        !account.site_id ||
        event.detail?.site !== account.site_id
      )
        return;
      const litres = event.detail?.litres;
      if (!Number.isInteger(litres) || litres < 1 || litres > 1000000) return;
      let latest: Desk;
      try {
        latest = await query<Desk>("procurement");
      } catch {
        warn("Refresh requests to check your suppliers.");
        return;
      }
      if (!panel.current || latest.site !== account.site_id) return;
      display(latest);
      panel.current.open = true;
      edit({
        plan:
          event.detail.plan?.site === account.site_id
            ? event.detail.plan
            : { ...initial(account.site_id, home, litres, latest.private_default),
                ...(event.detail.preferred ? {
                  deadline: date(event.detail.preferred),
                  earliest: new Date(Date.parse(date(event.detail.preferred))-3600000).toISOString(),
                  replies_by: new Date(Date.parse(date(event.detail.preferred))-7200000).toISOString(),
                } : {}) },
      });
      view(undefined);
      say("");
      warn("");
      requestAnimationFrame(() => panel.current?.scrollIntoView({ block: "start" }));
    };
    window.addEventListener("refill-draft", draft);
    return () => window.removeEventListener("refill-draft", draft);
  }, [account.site_id, home, query]);
  function top() {
    requestAnimationFrame(() => panel.current?.scrollIntoView({ block: "start" }));
  }
  function open(next?: Editing) {
    edit(next);
    view(undefined);
    warn("");
    say("");
    top();
  }
  const run: Run = async (work) => {
    if (busy) return;
    lock(true);
    warn("");
    say("");
    view(undefined);
    try {
      say(await work());
    } catch (e) {
      const msg = e instanceof Error ? e.message : "";
      warn(
        !msg || msg.includes("[object")
          ? "Check the amounts, dates and times. Use a single delivery day after the reply deadline."
          : msg,
      );
    } finally {
      lock(false);
      top();
    }
  };
  async function read() {
    const next = await query<Desk>("procurement");
    if (next.site !== account.site_id) throw Error("Your site changed. Reload the workspace.");
    display(next);
    return next;
  }
  const write: Write = async (path, body, version) => {
    const key = crypto.randomUUID();
    try {
      await query(path, body, {
        "Idempotency-Key": key,
        "If-Match": String(version),
      });
    } catch (e) {
      if (e instanceof Error && "status" in e && Number(e.status) < 500) throw e;
      await query(`commands/${key}`).catch(() => {
        throw Error("We could not confirm this change. Refresh and check before trying again.");
      });
    }
    return read();
  };
  function refresh() {
    run(async () => {
      await read();
      return "Updated just now.";
    });
  }
  async function save(plan: Plan) {
    return write("requests", plan, 0);
  }
  function discover(plan: Plan) {
    run(async () => {
      let item = editing?.item;
      if (!item) {
        const updated = await save(plan);
        const drafts = updated.requests.filter(
          (x) => !x.comparison && !desk?.requests.some((y) => y.id === x.id),
        );
        if (drafts.length !== 1) throw Error("Draft saved. Refresh and select it to continue.");
        item = drafts[0];
        edit({ plan, item });
      }
      const list = await query<S["Shortlist"]>("shortlists", plan);
      edit({ plan, item, list });
      return "Review your selection. No invitations sent.";
    });
  }
  return (
    <section className="paper procurement" data-unsaved={!!(preview || editing)}>
      <details
        ref={panel}
        onToggle={(e) => {
          if (e.currentTarget.open && !desk && !busy) refresh();
        }}
      >
        <summary>
          {buyer ? "Diesel requests" : "Private quote inbox"} <span>Simulation</span>
        </summary>
        <fieldset disabled={busy}>
          <div className="headline">
            <span className="kicker">{buyer ? site?.name : "Supplier desk"} / AGO</span>
            {!editing && (
              <button className="light" type="button" onClick={refresh}>
                <RefreshCw size={16} />
                Refresh {buyer ? "requests" : "inbox"}
              </button>
            )}
          </div>
          <div role="status">{busy ? "Checking…" : notice}</div>
          {error && (
            <p className="caution" role="alert">
              {error}
            </p>
          )}
          {preview ? (
            <article className="deal">
              <span className="kicker">
                <Check size={18} /> Approval preview · simulation
              </span>
              <h3>
                {preview.result.offer.name} · {preview.item.plan.litres} L
              </h3>
              <WindowLine plan={preview.item.plan} />
              <Cost o={preview.result.offer} />
              <p>
                {preview.result.centre} · {preview.result.asset} · NGN · Request v{preview.item.version}
              </p>
              <p>
                {preview.result.origin} · no supplier commission. One
                delivery only. No funds move. Every new delivery needs a fresh quote and approval.
              </p>
              <p>
                Recipient · {preview.result.recipient} ·{" "}
                {preview.result.agreement
                  ? `Agreement v${preview.result.agreement}`
                  : "Prepaid quote terms"}
              </p>
              {preview.result.previous_kobo != null && (
                <p className="caution">
                  Replacement · previous total {money(preview.result.previous_kobo)}. New total{" "}
                  {money(preview.result.offer.total_kobo)}. Difference{" "}
                  {money(preview.result.offer.total_kobo - preview.result.previous_kobo)}.
                </p>
              )}
              {preview.result.review_token && preview.result.valid_until ? (
                <form
                  className="plan approval"
                  onSubmit={(e) => {
                    e.preventDefault();
                    run(async () => {
                      const { offer, review_token, previous_kobo } = preview.result;
                      await write(
                        `requests/${preview.item.id}/awards`,
                        {
                          review_token,
                          offer: offer.id,
                          revision: offer.revision,
                          total_kobo: offer.total_kobo,
                          replacement: previous_kobo !== null,
                          confirmed: true,
                        },
                        preview.item.version,
                      );
                      window.dispatchEvent(new Event("booking-changed"));
                      return "Approval recorded. Open Deliveries below. The supplier has five minutes to confirm.";
                    });
                  }}
                >
                  <p>
                    Review valid until {stamp(preview.result.valid_until)} WAT. The supplier has five
                    minutes to confirm.
                  </p>
                  <label className="tick">
                    <input type="checkbox" required />I approve this{" "}
                    {preview.item.replacement ? "replacement " : ""}supplier, total, window and prepaid
                    terms in simulation.
                  </label>
                  <button type="submit">Approve simulated booking</button>
                </form>
              ) : (
                <p>An independent site approver must approve this quote.</p>
              )}
              <Reminder item={preview.item} />
              <button type="button" onClick={refresh}>
                Back to requests
              </button>
            </article>
          ) : editing ? (
            editing.list && editing.item ? (
              <Review
                replacement={editing.item.replacement}
                site={site?.name ?? ""}
                list={editing.list}
                plan={editing.plan}
                edit={() => open({ ...editing, list: undefined })}
                prefer={(supplier) =>
                  run(async () => {
                    await write(
                      "preferences",
                      { supplier, site: account.site_id },
                      desk?.preference_version ?? 0,
                    );
                    edit({ ...editing, list: undefined });
                    return "Preference changed. Review recipients again.";
                  })
                }
                send={(ids) =>
                  run(async () => {
                    const item = editing.item;
                    if (!item) return "";
                    await write(
                      `requests/${item.id}/rounds`,
                      {
                        plan: editing.plan,
                        recipients: ids,
                        review: editing.list?.review,
                        replacement: item.replacement,
                        confirmed: true,
                      },
                      item.version,
                    );
                    edit(undefined);
                    return "Invitations saved in local supplier inboxes.";
                  })
                }
              />
            ) : (
              <Editor
                key={JSON.stringify(editing.plan)}
                site={site?.name ?? ""}
                start={editing.plan}
                exit={() => open()}
                review={discover}
                save={
                  editing.item
                    ? undefined
                    : (plan) =>
                        run(async () => {
                          await save(plan);
                          edit(undefined);
                          return "Draft saved. No invitations sent.";
                        })
                }
              />
            )
          ) : desk && buyer ? (
            <>
              {desk.can_request && (
                <div className="actions">
                  <button
                    type="button"
                    onClick={() =>
                      open({
                        plan: initial(desk.site ?? "", home, 600, desk.private_default),
                      })
                    }
                  >
                    New diesel request <ArrowRight size={18} />
                  </button>
                  {desk.preferred && (
                    <button
                      className="light"
                      type="button"
                      onClick={() =>
                        run(async () => {
                          await write(
                            "preferences",
                            { site: desk.site, supplier: null },
                            desk.preference_version,
                          );
                          return "Preference removed.";
                        })
                      }
                    >
                      Clear site preference
                    </button>
                  )}
                </div>
              )}
              {!desk.requests.length && <p>No requests for this site yet.</p>}
              {desk.requests.map((item) => (
                <article key={item.id} className="deal">
                  {item.comparison && <AskLink record={`quotes/${item.id}`} text="Compare my quotes" />}
                  <span className="kicker">
                    {item.comparison
                      ? Date.now() >= Date.parse(item.plan.replies_by)
                        ? "Replies closed"
                        : "Round open"
                      : item.replacement
                        ? "Closed booking · review replacement"
                        : "Draft"}{" "}
                    · {item.plan.mode} · {item.plan.payment}
                  </span>
                  <h3>{item.plan.litres} L of diesel</h3>
                  <WindowLine plan={item.plan} />
                  {item.comparison?.sealed ? (
                    <div className="plan">
                      <h4>Sealed quotations</h4>
                      <p>
                        Only an independent site approver can open bids after{" "}
                        {stamp(item.plan.replies_by)} WAT.
                      </p>
                      {desk.can_review && (
                        <form
                          className="plan"
                          onSubmit={(e) => {
                            e.preventDefault();
                            const exception = new FormData(e.currentTarget).get("reason");
                            run(async () => {
                              await write(
                                `requests/${item.id}/opening`,
                                {
                                  independent: true,
                                  confirmed: true,
                                  exception,
                                },
                                item.version,
                              );
                              return "Quotation opening recorded.";
                            });
                          }}
                        >
                          <label>
                            Reason for opening with fewer than two bids
                            <input name="reason" maxLength={120} />
                          </label>
                          <label className="tick">
                            <input type="checkbox" required />I have no conflict of interest.
                          </label>
                          <button type="submit">Open sealed bids</button>
                        </form>
                      )}
                    </div>
                  ) : (
                    <Compare
                      item={item}
                      canReview={desk.can_review}
                      review={(offer) =>
                        run(async () => {
                          const result = await query<S["Approval"]>(`requests/${item.id}/preview`, {
                            offer: offer.id,
                            revision: offer.revision,
                            request_version: item.version,
                          });
                          view({ result, item });
                          return "";
                        })
                      }
                    />
                  )}
                  {desk.can_request && (
                    <div className="actions">
                      <button
                        className="light"
                        type="button"
                        onClick={() => open({ item, plan: item.plan })}
                      >
                        {item.comparison
                          ? "Revise & retry"
                          : item.replacement
                            ? "Find a replacement"
                            : "Open draft"}
                      </button>
                      <button
                        className="light"
                        type="button"
                        onClick={() =>
                          open({
                            plan: initial(item.plan.site, home, item.plan.litres, desk.private_default),
                          })
                        }
                      >
                        Copy volume
                      </button>
                      {item.comparison && (
                        <details>
                          <summary>Cancel round</summary>
                          <button
                            type="button"
                            onClick={() =>
                              run(async () => {
                                await write(
                                  `requests/${item.id}/cancel`,
                                  { confirmed: true },
                                  item.version,
                                );
                                return "Round closed. Original draft retained.";
                              })
                            }
                          >
                            Close invitations and discard current offers
                          </button>
                        </details>
                      )}
                    </div>
                  )}
                </article>
              ))}
            </>
          ) : (
            desk && (
              <>
                {!desk.inbox.length && <p>No private invitations yet.</p>}
                <AskLink text="Why can’t I bid?" />
                {desk.inbox.map((r) => (
                  <Reply
                    key={r.round_id + r.version}
                    row={r}
                    reply={(body) =>
                      run(async () => {
                        await write(`rounds/${r.round_id}/quotes`, body, r.version);
                        return "Private quote submitted.";
                      })
                    }
                    decline={() =>
                      run(async () => {
                        await write(`rounds/${r.round_id}/decline`, { confirmed: true }, r.version);
                        return "Invitation closed.";
                      })
                    }
                  />
                ))}
              </>
            )
          )}
        </fieldset>
      </details>
    </section>
  );
}
