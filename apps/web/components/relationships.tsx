import { ArrowUpRight, FileCheck2, LockKeyhole } from "lucide-react";
import { useState } from "react";
import type { components } from "../lib/api";
import { AskLink } from "./assistant";
import type { Action } from "./register";
import "./relationships.css";

type Schema = components["schemas"];
type Account = Schema["Account"];
type Link = Schema["Link"];
type Terms = Schema["Terms"];
type Item = Schema["Item"];
type Ledger = Schema["Ledger"];
type Props = { account: Account; ledger: Ledger; act: Action };
const confirmed = { confirmed: true } as const;
const money = (value: number) =>
  `₦${(value / 100).toLocaleString("en-NG", { maximumFractionDigits: 2 })}`;
const when = (stamp: string) =>
  `${new Date(stamp).toLocaleString("en-GB", { timeZone: "Africa/Lagos", dateStyle: "medium", timeStyle: "short" })} WAT`;
const label = (link: Link, id: string) => link.sites.find((s) => s.id === id)?.label;
const siteLabel = (account: Account, id: string) =>
  account.sites.find((s) => s.id === id)?.neighbourhood;
const signed = (d: Schema["Document"], account: Account) =>
  d.signatures.some((s) => s.party === account.company);

function Contact({ supplier }: { supplier: boolean }) {
  const examples = supplier
    ? [
        ["Lagoon House Demo", "00000000001"],
        ["Cedar Home Demo", "00000000004"],
      ]
    : [
        ["Palm Quay Demo", "00000000005"],
        ["Arch Road Demo", "00000000006"],
      ];
  const [index, setIndex] = useState(0);
  return (
    <>
      <label>
        Fictional {supplier ? "customer" : "supplier"}
        <select value={index} onChange={(e) => setIndex(Number(e.target.value))}>
          {examples.map(([name], i) => (
            <option key={name} value={i}>
              {name}
            </option>
          ))}
        </select>
      </label>
      <input type="hidden" name="name" value={examples[index][0]} />
      <label>
        Authorised mobile
        <input readOnly name="mobile" value={examples[index][1]} />
      </label>
    </>
  );
}

function SiteChoices({ account }: { account: Account }) {
  return (
    <fieldset>
      <legend>Sites to connect</legend>
      {account.sites.map((s) => (
        <label key={s.id} className="tick">
          <input name="sites" type="checkbox" defaultChecked={s.id === account.site_id} value={s.id} />
          {s.neighbourhood} · {s.name}
        </label>
      ))}
    </fieldset>
  );
}

function Invite({ account, act }: { account: Account; act: Action }) {
  const supplier = account.kind === "supplier";
  const [proposal, setProposal] = useState<Schema["Invitation"]>();
  const [error, setError] = useState("");
  return (
    <details className="invite">
      <summary>{supplier ? "Invite my customer" : "Invite my supplier"}</summary>
      {!proposal ? (
        <form
          onSubmit={(e) => {
            e.preventDefault();
            const fields = new FormData(e.currentTarget);
            const sites = fields.getAll("sites").map(String);
            if (!supplier && !sites.length) {
              setError("Select a site before continuing.");
              return;
            }
            setError("");
            setProposal({
              name: String(fields.get("name")),
              mobile: String(fields.get("mobile")),
              sites,
              ...confirmed,
            });
          }}
        >
          <Contact supplier={supplier} />
          {!supplier && <SiteChoices account={account} />}
          {error && <p role="alert">{error}</p>}
          <button type="submit">
            Review invitation <ArrowUpRight size={16} aria-hidden />
          </button>
        </form>
      ) : (
        <form
          onSubmit={(e) => {
            e.preventDefault();
            act(
              "invitations",
              proposal,
              0,
              "Invitation saved in the local outbox. Nothing was sent externally.",
            );
            setProposal(undefined);
          }}
        >
          <h3>
            {account.company} → {proposal.name}
          </h3>
          <p>
            {proposal.mobile} ·{" "}
            {supplier
              ? "Buyer chooses sites"
              : proposal.sites.map((id) => siteLabel(account, id)).join(", ")}
          </p>
          <p>
            Connect an existing trading relationship privately for diesel. The invitation expires after
            seven days. No invoice, rate or agreement is included.
          </p>
          <label className="tick">
            <input required type="checkbox" />I represent the sender and confirm we already trade
            together.
          </label>
          <button type="submit">Confirm local invitation</button>
          <button className="light" type="button" onClick={() => setProposal(undefined)}>
            Back to details
          </button>
        </form>
      )}
    </details>
  );
}

function InvitationRow({ account, link, act }: { account: Account; link: Link; act: Action }) {
  const path = `invitations/${link.id}`;
  const name = account.kind === "supplier" ? link.buyer : link.supplier;
  const [error, setError] = useState("");
  return (
    <article className="exchange">
      <span className="kicker">
        {link.outgoing ? "Local outbox" : "Local inbox"} · {link.state}
      </span>
      <h3>{name}</h3>
      <p>
        {link.source} · {link.directions.join(" / ")}
      </p>
      <p>
        {link.outgoing ? account.company : name} → {link.outgoing ? name : account.company}
      </p>
      <p>
        Existing private diesel relationship ·{" "}
        {link.sites.map((x) => x.label).join(", ") || "Buyer chooses sites"}
      </p>
      {link.state === "invited" && <p>Expires {when(link.expires_at)}</p>}
      {link.state === "invited" && link.outgoing && (
        <div className="row-actions">
          <button
            type="button"
            onClick={() =>
              act(
                `${path}/resend`,
                confirmed,
                link.version,
                "New local invitation issued. The old invitation is invalid.",
              )
            }
          >
            Replace invitation
          </button>
          <button
            className="light"
            type="button"
            onClick={() => act(`${path}/revoke`, confirmed, link.version, "Invitation revoked.")}
          >
            Revoke
          </button>
        </div>
      )}
      {link.proof && (
        <form
          onSubmit={(e) => {
            e.preventDefault();
            const sites = new FormData(e.currentTarget).getAll("sites").map(String);
            if (account.kind !== "supplier" && !sites.length) {
              setError("Choose at least one site.");
              return;
            }
            act(
              `${path}/respond`,
              { ...confirmed, choice: "accept", proof: link.proof, sites },
              link.version,
              "Consent saved. See the connection status for verification.",
            );
          }}
        >
          <p>
            Acceptance confirms the relationship only. Agreement terms, credit and prior invoices are
            separate.
          </p>
          {account.kind !== "supplier" && <SiteChoices account={account} />}
          <label className="tick">
            <input required type="checkbox" />I represent {account.company} and confirm we trade
            together.
          </label>
          {error && <p role="alert">{error}</p>}
          <button type="submit">Accept invitation</button>
          <button
            type="button"
            className="light"
            onClick={() =>
              act(
                `${path}/respond`,
                {
                  ...confirmed,
                  choice: "decline",
                  proof: link.proof,
                  sites: [],
                },
                link.version,
                "Invitation declined.",
              )
            }
          >
            Decline
          </button>
        </form>
      )}
      {link.state === "checking" && (
        <>
          <p>Consent recorded. Check supplier verification and site coverage before connecting.</p>
          <div className="row-actions">
            <button
              type="button"
              disabled={link.supplier_review && account.kind !== "supplier"}
              onClick={() => act(`links/${link.id}/recheck`, confirmed, link.version, "Checks passed.")}
            >
              {link.supplier_review
                ? account.kind === "supplier"
                  ? "Confirm selected sites"
                  : "Awaiting supplier review"
                : "Recheck eligibility"}
            </button>
            <button
              className="light"
              type="button"
              onClick={() =>
                act(`links/${link.id}/disconnect`, confirmed, link.version, "Connection closed.")
              }
            >
              Disconnect
            </button>
          </div>
        </>
      )}
    </article>
  );
}

function Clauses({ terms: t }: { terms: Terms }) {
  return (
    <div className="clauses">
      <p>
        <strong>Diesel · AGO</strong> · {t.basis} · {t.start} to {t.end} (
        {t.indefinite ? "review" : "expiry"})
      </p>
      <p>
        Renewal by {t.renewal} · {t.notice_days} days’ notice · Both signatures required for changes.
      </p>
      <p>
        {t.payment.startsWith("net")
          ? `Net ${t.payment.slice(3)} after delivery`
          : t.payment === "custom"
            ? `${t.due_days} days after delivery`
            : t.payment === "either"
              ? "Prepayment or Net 30 permitted"
              : "Prepaid to supplier"}{" "}
        · Credit limit {money(t.credit_limit_kobo)}
      </p>
      <p>
        Deposit {money(t.deposit_kobo ?? 0)} · Penalty {money(t.penalty_kobo ?? 0)} · Rebate{" "}
        {money(t.rebate_kobo ?? 0)}
        {t.formula && <> · Formula {t.formula}</>}
      </p>
      <p>
        {t.minimum_l.toLocaleString("en-NG")} L minimum ·{" "}
        {t.pricing === "fixed" ? `${money(t.unit_kobo)}/L` : t.pricing} · Delivery{" "}
        {money(t.delivery_kobo)}
      </p>
      <p>
        {t.exclusive ? `Exclusive · Exception rules — ${t.exception}` : "Non-exclusive"} ·{" "}
        {t.performance}
      </p>
      <p>
        Remedy by {t.remedy} · Disputes via {t.dispute} and platform support.
      </p>
      {t.original && <blockquote>{t.original}</blockquote>}
    </div>
  );
}

function Options({
  name,
  title,
  values,
  initial,
}: {
  name: string;
  title: string;
  values: string[];
  initial?: string;
}) {
  return (
    <label>
      {title}
      <select name={name} defaultValue={initial}>
        {values.map((v) => (
          <option value={v} key={v}>
            {v === "net30" ? "Net 30" : v === "either" ? "Prepaid or Net 30" : v}
          </option>
        ))}
      </select>
    </label>
  );
}

function Editor({ link, day, act }: { link: Link; day: string; act: Action }) {
  const available = link.sites.filter((s) => s.covered);
  const [site, setSite] = useState(available[0]?.id);
  const [review, setReview] = useState<Terms>();
  const [error, setError] = useState("");
  const prior = link.documents.find((d) => d.terms.site === site)?.terms;
  const [basis, setBasis] = useState(prior?.basis ?? "existing");
  if (!available.length) return <p>Check supplier coverage before adding terms.</p>;
  const next = new Date(day);
  next.setUTCFullYear(next.getUTCFullYear() + 1);
  return (
    <details>
      <summary>{link.documents.length ? "Propose a new version" : "Add an agreement"}</summary>
      <form
        className="contract-form"
        hidden={!!review}
        key={site}
        onSubmit={async (e) => {
          e.preventDefault();
          const data = new FormData(e.currentTarget);
          const read = (k: string) => String(data.get(k) ?? "");
          const file = data.get("attachment");
          let original = "";
          if (basis === "attachment") {
            if (!(file instanceof File) || file.size > 300 || !file.name.endsWith(".txt")) {
              setError("Choose a small fictional .txt file from fixtures/m2.");
              return;
            }
            original = await file.text();
          }
          const t = {
            ...confirmed,
            site,
            basis,
            start: read("start"),
            end: read("end"),
            indefinite: data.has("indefinite"),
            renewal: read("renewal"),
            notice_days: Number(read("notice")),
            payment: read("payment"),
            due_days: Number(read("days")),
            formula: read("formula"),
            deposit_kobo: Math.round(Number(read("deposit")) * 100),
            rebate_kobo: Math.round(Number(read("rebate")) * 100),
            penalty_kobo: Math.round(Number(read("penalty")) * 100),
            pricing: read("pricing"),
            unit_kobo: Math.round(Number(read("unit")) * 100),
            delivery_kobo: Math.round(Number(read("fee")) * 100),
            minimum_l: Number(read("minimum")),
            credit_limit_kobo: Math.round(Number(read("limit")) * 100),
            exclusive: data.has("exclusive"),
            exception: read("exception"),
            performance: read("performance"),
            remedy: read("remedy"),
            dispute: read("dispute"),
            original,
          } as Terms;
          if (t.end <= t.start) {
            setError("Choose an end or review date after the start.");
            return;
          }
          if ((t.pricing === "fixed") !== t.unit_kobo > 0) {
            setError("Only a fixed price needs a positive unit rate.");
            return;
          }
          if (t.payment === "prepaid" && t.credit_limit_kobo) {
            setError("Set the credit limit to zero for prepayment.");
            return;
          }
          if (
            basis === "standard" &&
            (t.payment !== "prepaid" || t.exclusive || t.pricing !== "fresh quote")
          ) {
            setError("Standard terms require prepaid, non-exclusive fresh quotes.");
            return;
          }
          setError("");
          setReview(t);
        }}
      >
        <label>
          Agreement site
          <select
            value={site}
            onChange={(e) => {
              setSite(e.target.value);
              setBasis(
                link.documents.find((d) => d.terms.site === e.target.value)?.terms.basis ?? "existing",
              );
            }}
          >
            {available.map((s) => (
              <option value={s.id} key={s.id}>
                {s.label}
              </option>
            ))}
          </select>
        </label>
        <label>
          Agreement source
          <select value={basis} onChange={(e) => setBasis(e.target.value as Terms["basis"])}>
            <option value="existing">Enter existing terms</option>
            <option value="new">New private terms</option>
            <option value="standard">Standard terms</option>
            <option value="attachment">Attach original</option>
          </select>
        </label>
        {basis === "attachment" && (
          <label className="wide">
            Fictional file from fixtures/m2 only
            <input type="file" required accept=".txt" name="attachment" />
          </label>
        )}
        <label>
          Effective date
          <input type="date" required name="start" defaultValue={prior?.start ?? day} />
        </label>
        <label>
          Expiry or review date
          <input
            type="date"
            required
            name="end"
            defaultValue={prior?.end ?? next.toISOString().slice(0, 10)}
          />
        </label>
        <label className="tick wide">
          <input name="indefinite" type="checkbox" defaultChecked={prior?.indefinite} />
          Indefinite with a mandatory review date
        </label>
        <Options name="renewal" title="Renewal" values={["manual", "review"]} initial={prior?.renewal} />
        <label>
          Notice in days
          <input
            name="notice"
            type="number"
            min={0}
            max={365}
            required
            defaultValue={prior?.notice_days ?? 30}
          />
        </label>
        <Options
          name="pricing"
          title="Price basis"
          values={["fresh quote", "fixed", "reference formula"]}
          initial={prior?.pricing}
        />
        <label>
          Fixed ₦ per litre
          <input
            type="number"
            step="0.01"
            min={0}
            name="unit"
            required
            defaultValue={(prior?.unit_kobo ?? 0) / 100}
          />
        </label>
        <label>
          Minimum litres
          <input type="number" name="minimum" min={1} required defaultValue={prior?.minimum_l ?? 300} />
        </label>
        <label>
          Delivery fee in ₦
          <input
            type="number"
            step="0.01"
            min={0}
            name="fee"
            required
            defaultValue={(prior?.delivery_kobo ?? 0) / 100}
          />
        </label>
        <Options
          name="payment"
          title="Payment"
          values={["prepaid", "net15", "net30", "net45", "net60", "net90", "custom", "either"]}
          initial={prior?.payment}
        />
        <label>
          Custom due days · zero for standard schedules
          <input type="number" min="0" max="365" name="days" defaultValue={prior?.due_days ?? 0} />
        </label>
        <label>
          Reference formula · records only
          <input name="formula" maxLength={100} defaultValue={prior?.formula ?? ""} />
        </label>
        {(["deposit", "rebate", "penalty"] as const).map((n) => (
          <label key={n}>
            {n[0].toUpperCase() + n.slice(1)} in ₦
            <input
              type="number"
              name={n}
              min={0}
              step="0.01"
              defaultValue={(prior?.[`${n}_kobo` as const] ?? 0) / 100}
            />
          </label>
        ))}
        <label>
          Recorded credit limit in ₦
          <input
            type="number"
            name="limit"
            min={0}
            step="0.01"
            required
            defaultValue={(prior?.credit_limit_kobo ?? 0) / 100}
          />
        </label>
        <label className="tick">
          <input type="checkbox" name="exclusive" defaultChecked={prior?.exclusive} />
          Exclusive at this site
        </label>
        <Options
          title="Exception"
          name="exception"
          values={["none", "written release required"]}
          initial={prior?.exception}
        />
        <Options
          title="Supply obligation"
          name="performance"
          values={["supplier delivery", "platform supply", "verification waiver"]}
          initial={prior?.performance}
        />
        <Options
          title="Remedy"
          name="remedy"
          values={["refund", "replacement"]}
          initial={prior?.remedy}
        />
        <Options
          title="Dispute route"
          name="dispute"
          values={["direct review", "mediation"]}
          initial={prior?.dispute}
        />
        <button type="submit">Review terms</button>
        {error && (
          <p className="warn wide" role="alert">
            {error}
          </p>
        )}
      </form>
      {review && (
        <div>
          <h3>{label(link, review.site)} · Proposed terms</h3>
          <Clauses terms={review} />
          <p>
            Both parties will see this version. Saving it records no signature. The latest unsigned
            proposal for this site will be superseded.
          </p>
          <div className="row-actions">
            <button
              type="button"
              onClick={() =>
                act(
                  `agreements/${link.id}/versions`,
                  review,
                  link.version,
                  "Version saved. Each representative must sign the same version.",
                )
              }
            >
              Save version
            </button>
            <button type="button" className="light" onClick={() => setReview(undefined)}>
              Edit summary
            </button>
          </div>
        </div>
      )}
    </details>
  );
}

function SaveItem({ act }: { act: Action }) {
  return (
    <details>
      <summary>Record a private historical invoice</summary>
      <p>Only the supplier can see this until a specific item is shared with a connected buyer.</p>
      <form
        onSubmit={(e) => {
          e.preventDefault();
          const data = new FormData(e.currentTarget);
          act(
            "history",
            {
              ...confirmed,
              name: data.get("name"),
              mobile: data.get("mobile"),
              reference: data.get("ref"),
              amount_kobo: Math.round(Number(data.get("amount")) * 100),
              due_on: data.get("due"),
            },
            0,
            "Private record saved. Nothing was shared.",
          );
        }}
      >
        <Contact supplier />
        <label>
          Fictional reference
          <input required pattern="DEMO-[0-9]{1,8}" placeholder="DEMO-101" name="ref" />
        </label>
        <label>
          Balance in ₦
          <input required type="number" min="0.01" step="0.01" name="amount" />
        </label>
        <label>
          Original due date
          <input required type="date" name="due" />
        </label>
        <button type="submit">Save privately</button>
      </form>
    </details>
  );
}

function ItemLine({ item }: { item: Item }) {
  return (
    <span>
      {item.reference} · {money(item.amount_kobo)} · Due {item.due_on}
    </span>
  );
}

function Connection({ account, ledger, link, act }: Props & { link: Link }) {
  const supplier = account.kind === "supplier";
  const connected = link.state === "connected";
  const usable = link.sites.filter((s) => s.covered);
  const unshared = ledger.items.filter((i) => i.buyer === link.buyer && !i.relationship_id);
  const shared = ledger.items.filter((i) => i.relationship_id === link.id);
  const [selected, setSelected] = useState<string[]>([]);
  return (
    <article className="exchange">
      <span className="kicker">{connected ? "Private connection" : "Disconnected · Records only"}</span>
      <h3>
        {link.buyer} &amp; {link.supplier}
      </h3>
      <p>
        {link.accepted_at && `Consent recorded ${when(link.accepted_at)}`} · {link.source} · Free supplier participation
      </p>
      <div className="scope-tags">
        {link.directions.join(" / ")}
        {link.sites.map((s) => (
          <span key={s.id}>
            {s.label} · {s.covered ? "Area verified" : "Coverage pending"}
          </span>
        ))}
      </div>
      {connected && <Editor day={ledger.today} link={link} act={act} />}
      {link.documents.map((d) => (
        <details key={d.id}>
          <summary>
            {label(link, d.terms.site)} · Version {d.revision} · {d.status} · {d.signatures.length}/2
            signed
          </summary>
          <p>
            {d.author} · {when(d.created_at)} ·{" "}
            {d.review_soon ? "Review within 30 days" : "Private agreement"}
          </p>
          <Clauses terms={d.terms} />
          {d.reason && <p className="warn">{d.reason}</p>}
          <p className="fingerprint">SHA-256 · {d.fingerprint}</p>
          {d.signatures.map((s) => (
            <p className="audit" key={s.party}>
              {s.party} · {s.name} · {s.authority} · {when(s.signed_at)}
            </p>
          ))}
          {d.can_sign && !signed(d, account) && (
            <form
              onSubmit={(e) => {
                e.preventDefault();
                act(
                  `agreements/${d.id}/acceptances`,
                  { ...confirmed, fingerprint: d.fingerprint },
                  link.version,
                  "Signature recorded for this version only.",
                );
              }}
            >
              <label className="tick">
                <input type="checkbox" required />I reviewed this exact version for {account.company} as{" "}
                {ledger.authority}.
              </label>
              <button type="submit">Sign version {d.revision} in simulation</button>
            </form>
          )}
          {d.can_hold && (
            <details>
              <summary>Dispute terms</summary>
              <p>
                Suspend use of this version. The existing contract and historical records are retained.
              </p>
              <button
                type="button"
                className="light"
                onClick={() =>
                  act(
                    `agreements/${d.id}/hold`,
                    confirmed,
                    link.version,
                    "Version suspended. Follow the recorded dispute process.",
                  )
                }
              >
                Confirm dispute
              </button>
            </details>
          )}
        </details>
      ))}
      {!supplier && connected && usable.length > 0 && (
        <details>
          <summary>Check commercial terms</summary>
          <p>Test a prepaid scenario. This does not request quotes or place an order.</p>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              const fields = new FormData(e.currentTarget);
              act(
                `links/${link.id}/check-terms`,
                {
                  site: fields.get("site"),
                  mode: fields.get("mode"),
                  litres: Number(fields.get("litres")),
                },
                undefined,
                "",
              );
            }}
          >
            <label>
              Site to check
              <select name="site">
                {usable.map((s) => (
                  <option key={s.id} value={s.id}>
                    {s.label}
                  </option>
                ))}
              </select>
            </label>
            <Options name="mode" title="Purchasing mode" values={["private", "marketplace", "backup"]} />
            <label>
              Litres
              <input name="litres" type="number" defaultValue={600} min={1} max={1000000} required />
            </label>
            <button type="submit">Check prepaid scenario</button>
          </form>
        </details>
      )}
      {supplier && connected && unshared.length > 0 && (
        <details>
          <summary>Share selected invoices</summary>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              act(
                `links/${link.id}/share`,
                { ...confirmed, items: selected },
                link.version,
                "Only the selected records were shared.",
              );
            }}
          >
            {unshared.map((i) => (
              <label key={i.id} className="tick">
                <input
                  type="checkbox"
                  checked={selected.includes(i.id)}
                  onChange={(e) =>
                    setSelected(
                      e.target.checked ? [...selected, i.id] : selected.filter((id) => id !== i.id),
                    )
                  }
                />
                <ItemLine item={i} />
              </label>
            ))}
            <button type="submit" disabled={selected.length === 0}>
              Share {selected.length} with {link.buyer}
            </button>
          </form>
        </details>
      )}
      {shared.map((i) => (
        <details key={i.id}>
          <summary>
            {i.reference} · {i.response ?? "Awaiting buyer review"}
          </summary>
          <ItemLine item={i} />
          {i.response === "disputed" && <p>Disputed amount. Follow-up paused.</p>}
          {!supplier && !i.response && (
            <div className="row-actions">
              {(["confirmed", "disputed"] as const).map((response) => (
                <button
                  className="light"
                  key={response}
                  type="button"
                  onClick={() =>
                    act(
                      `history/${i.id}/respond`,
                      { ...confirmed, response },
                      i.version,
                      `Historical item ${response}.`,
                    )
                  }
                >
                  {response === "confirmed" ? "Confirm this item" : "Dispute this item"}
                </button>
              ))}
            </div>
          )}
        </details>
      ))}
      {link.documents.length > 0 && (
        <button
          type="button"
          className="light"
          onClick={() =>
            act(`links/${link.id}/export`, confirmed, link.version, "Fictional history exported.")
          }
        >
          Export fictional agreement history
        </button>
      )}
      {connected && (
        <details>
          <summary>Disconnect relationship</summary>
          <p>
            End new activity. Signed obligations, disputes and previously shared invoices remain on
            record.
          </p>
          <button
            className="light"
            type="button"
            onClick={() =>
              act(
                `links/${link.id}/disconnect`,
                confirmed,
                link.version,
                "Disconnected. Existing records retained.",
              )
            }
          >
            Confirm disconnect
          </button>
        </details>
      )}
    </article>
  );
}

export function Relationships({ account, ledger, act }: Props) {
  const supplier = account.kind === "supplier";
  const hidden = ledger.items.filter((i) => !i.relationship_id);
  const pending = ledger.links.filter((l) => ["invited", "checking"].includes(l.state));
  const current = ledger.links.filter((l) => ["connected", "disconnected"].includes(l.state));
  const ended = ledger.links.filter((l) => ["revoked", "expired", "declined"].includes(l.state));
  return (
    <section className="paper trading">
      <AskLink text="Check my agreements" />
      <span className="kicker">
        <LockKeyhole size={16} aria-hidden />
        Private · {ledger.authority}
      </span>
      <h2>{supplier ? "Customers" : "My suppliers"}</h2>
      <p>
        Keep your existing trading partners and review diesel terms for each site. All invitations stay
        in the local outbox.
      </p>
      <Invite account={account} act={act} />
      {supplier && <SaveItem act={act} />}
      {hidden.length > 0 && (
        <details>
          <summary>Unshared invoices · {hidden.length}</summary>
          {hidden.map((i) => (
            <p key={i.id}>
              {i.buyer} · <ItemLine item={i} />
            </p>
          ))}
        </details>
      )}
      {pending.map((link) => (
        <InvitationRow key={link.id + link.version} link={link} account={account} act={act} />
      ))}
      {current.map((link) => (
        <Connection
          key={link.id + link.version}
          link={link}
          account={account}
          act={act}
          ledger={ledger}
        />
      ))}
      {ended.length > 0 && (
        <details>
          <summary>
            <FileCheck2 aria-hidden size={16} /> Past invitations
          </summary>
          {ended.map((link) => (
            <InvitationRow key={link.id} link={link} account={account} act={act} />
          ))}
        </details>
      )}
    </section>
  );
}
