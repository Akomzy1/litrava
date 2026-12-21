"use client";

import { useState, useRef, useEffect, type FormEvent } from "react";
import Image from "next/image";
import {
  ArrowUp,
  ArrowUpRight,
  MessageCircle,
  Plus,
  Clock3,
  Headphones,
  History,
  RefreshCw,
  X,
  ArrowLeft,
  MessagesSquare,
  FileText,
} from "lucide-react";
import logo from "../../../brand/logos/horizontal-lime.svg";
import type { components } from "../lib/api";
import "./assistant.css";

type S = components["schemas"];
type Query = <T>(path: string, body?: object, headers?: Record<string, string>) => Promise<T>;
type Answer = S["Turn"]["result"];
type Box = S["Inbox"];
type Ticket = Box["tickets"][number];
const time = (v: string) =>
  `${new Date(v).toLocaleString("en-GB", { timeZone: "Africa/Lagos", day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit" })} WAT`;
const names: Record<string, string> = {
  procurement: "Quote desk",
  finance: "Finance & reports",
  deliveries: "Deliveries",
  trading: "Agreements",
};
const examples = [
  "Find suppliers for 600 L of diesel",
  "Compare my quotes",
  "Track my delivery",
  "Audit this month’s spending",
];
const examplePlan = "600 L tomorrow by 3 pm, standard access, prepaid, ₦770,000 per delivery";
const urgent = /\b(emergency|fire|leak|spill|explosion|danger|injury|smoke|injured)\b/i;
function Emergency() {
  return (
    <p className="askSafety" role="alert">
      In Lagos State, call <a href="tel:112">112</a> or <a href="tel:767">767</a> now for emergencies. Do
      not wait for chat. This demo cannot call for you.
    </p>
  );
}
export function AskLink({ record = "", text }: { record?: string; text: string }) {
  return (
    <button
      type="button"
      className="light askLink"
      onClick={() => window.dispatchEvent(new CustomEvent("litrava-ask", { detail: { record, text } }))}
    >
      <MessageCircle size={16} aria-hidden />
      Ask LitravaEnergies
    </button>
  );
}

function CaseCard({
  ticket: t,
  event,
}: {
  ticket: Ticket;
  event: (action: string, message: string) => void;
}) {
  return (
    <article className="askCase">
      <small>
        {t.number} · {t.queue}
      </small>
      <h3>{t.status}</h3>
      {t.record && (
        <small>
          Linked {t.record.split("/")[0]} · {t.record.slice(-6)}
        </small>
      )}
      {t.history.map((msg, n) => (
        <p key={msg + String(n)}>{msg}</p>
      ))}
      {t.next_update && <small>Next simulated update by {time(t.next_update)}</small>}
      {(!t.staff || t.status !== "Resolved") && (
        <form
          key={t.version}
          onSubmit={(e) => {
            e.preventDefault();
            const form = new FormData(e.currentTarget);
            event(String(form.get("action")), String(form.get("message")));
          }}
        >
          <label>
            Review case update
            <select name="action">
              {t.status === "Resolved" ? (
                <option value="reopen">Reopen</option>
              ) : t.staff ? (
                <>
                  <option value="reply">Reply as staff</option>
                  <option value="review">Start review</option>
                </>
              ) : (
                <>
                  <option value="follow">Follow up with evidence</option>
                  {t.status === "Waiting for you" && <option value="resolve">Confirm resolution</option>}
                </>
              )}
            </select>
          </label>
          <label>
            Message or demo evidence reference
            <textarea name="message" maxLength={220} rows={2} />
          </label>
          <button type="submit">Confirm case update</button>
        </form>
      )}
    </article>
  );
}

function Detail({ r, open }: { r: Answer; open: (name: string) => void }) {
  return (
    <>
      <p className="replyCopy">{r.answer}</p>
      {r.options.map((o) => (
        <div key={o.supplier} className="askOption">
          <strong>{o.name}</strong>
          <span>
            {o.minimum_l.toLocaleString()}–{o.capacity_l.toLocaleString()} L ·{" "}
            {(o.metres / 1000).toFixed(1)} km · {o.lead_minutes} min minimum lead time
          </span>
          <span>
            {o.existing ? "Existing supplier" : "Marketplace"}
            {o.agreement ? ` · Agreement v${o.agreement}` : ""}
            {o.preferred_match ? " · Matches preference" : ""}
          </span>
          <span>
            Delivery charge ₦{(o.delivery_kobo / 100).toLocaleString("en-NG")} · Awaiting quote
          </span>
        </div>
      ))}
      {r.assumptions.length > 0 && <p className="askNote">{r.assumptions.join(" · ")}</p>}
      <div className="askCites">
        {r.citations.map((c) => (
          <span key={c.record_id}>
            {c.label}
            {c.version > 0 ? ` · v${c.version}` : ""}
          </span>
        ))}
      </div>
      <small className="askStamp">
        <Clock3 size={14} aria-hidden />
        Checked {time(r.as_of)}
      </small>
      {names[r.next_action] && (
        <button type="button" className="askSource" onClick={() => open(r.next_action)}>
          <FileText size={16} aria-hidden />
          {names[r.next_action]}
          <ArrowUpRight size={15} aria-hidden />
        </button>
      )}
    </>
  );
}

export function Assistant({ account, query }: { account: S["Account"]; query: Query }) {
  const modal = useRef<HTMLDialogElement>(null);
  const input = useRef<HTMLTextAreaElement>(null);
  const history = useRef<HTMLDivElement>(null);
  const [box, setBox] = useState<Box>();
  const [chat, setChat] = useState<S["Dialog"]>();
  const [area, show] = useState<"chat" | "support" | "cases" | "recent" | "draft">("chat");
  const [message, setMessage] = useState("");
  const [record, choose] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, warn] = useState("");
  const [notice, say] = useState("");
  const latest = chat?.turns.at(-1)?.result;
  const site = account.sites.find((s) => s.id === account.site_id);
  const ops = account.kind === "operations";
  const questions =
    site?.role === "recipient"
      ? ["Track my delivery", "Report a delivery discrepancy", "Talk to support", "How does this work?"]
      : ops
        ? ["Show my support cases", "What services are planned?"]
        : account.role === "finance"
          ? [
              "Who still owes us money?",
              "Has my transfer cleared?",
              "Explain my invoice",
              "Audit this month",
            ]
          : account.kind === "supplier"
            ? [
                "Why can’t I bid?",
                "Track a delivery",
                "Check my agreements",
                "What services are planned?",
              ]
            : examples;
  function fresh() {
    setChat(undefined);
    show("chat");
    setMessage("");
    choose("");
    warn("");
    say("");
    requestAnimationFrame(() => input.current?.focus());
  }
  async function run(action: () => Promise<void>) {
    if (busy) return;
    setBusy(true);
    warn("");
    say("");
    try {
      await action();
    } catch (e) {
      const denied = e instanceof Error && "status" in e && [401, 403, 404].includes(Number(e.status));
      if (denied) {
        setBox(undefined);
        setChat(undefined);
        choose("");
        setMessage("");
        show("chat");
      }
      warn(
        e instanceof Error && "status" in e
          ? e.message
          : "Could not refresh. Check your connection and retry. The standard forms remain available.",
      );
    } finally {
      setBusy(false);
    }
  }
  async function refresh(id?: string) {
    const next = await query<Box>("ask");
    const dialog = id ? await query<S["Dialog"]>(`ask/${id}`) : undefined;
    setBox(next);
    setChat(dialog);
    choose(dialog?.turns.at(-1)?.result.record ?? "");
  }
  function start(text = "", target = "") {
    fresh();
    modal.current?.showModal();
    void run(async () => {
      await refresh();
      choose(target);
      setMessage(text);
      requestAnimationFrame(() => input.current?.focus());
    });
  }
  useEffect(() => {
    function launch(event: Event) {
      if (!(event instanceof CustomEvent)) return;
      const { record, text } = event.detail;
      modal.current?.showModal();
      setChat(undefined);
      show("chat");
      warn("");
      say("");
      setMessage(text);
      choose(record);
      setBusy(true);
      query<Box>("ask")
        .then(setBox)
        .catch(() => {
          setBox(undefined);
          warn("Check access and try again.");
        })
        .finally(() => {
          setBusy(false);
          requestAnimationFrame(() => input.current?.focus());
        });
    }
    window.addEventListener("litrava-ask", launch);
    return () => window.removeEventListener("litrava-ask", launch);
  }, [query]);
  async function write(path: string, data: object, version: number) {
    const key = crypto.randomUUID();
    try {
      await query(path, data, { "If-Match": String(version), "Idempotency-Key": key });
    } catch (e) {
      if (e instanceof Error && "status" in e && Number(e.status) < 500) throw e;
      await query(`commands/${key}`).catch(() => {
        throw new Error("Check history before retrying.");
      });
    }
  }
  function send(q: string) {
    if (busy) return;
    if (!q.trim()) return;
    if (ops && q === "Show my support cases") {
      show("cases");
      return;
    }
    void run(async () => {
      const id = chat?.id ?? crypto.randomUUID();
      await write(`ask/${id}/messages`, { text: q.trim(), record: record || null }, chat?.version ?? 0);
      await refresh(id);
      setMessage("");
      show("chat");
      requestAnimationFrame(() => {
        const last = history.current?.querySelector(".askTurn:last-of-type");
        last?.scrollIntoView({ block: "start" });
        input.current?.focus({ preventScroll: true });
      });
    });
  }
  function open(name: string, plan?: S["Plan"]) {
    const block = document.querySelector<HTMLElement>(
      name === "procurement" ? ".procurement:not(.deliveries)" : `.${name}`,
    );
    if (!block) {
      warn("That form is unavailable for this role or site.");
      return;
    }
    modal.current?.close();
    const details = block.querySelector<HTMLDetailsElement>(":scope > details");
    if (details) details.open = true;
    if (plan)
      window.dispatchEvent(
        new CustomEvent("refill-draft", { detail: { site: plan.site, litres: plan.litres, plan } }),
      );
    const target = details?.querySelector("summary") ?? block;
    target.tabIndex = 0;
    target.focus();
    target.scrollIntoView({ block: "start" });
  }
  function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const values = new FormData(e.currentTarget);
    void run(async () => {
      let current = chat;
      if (!current) {
        const id = crypto.randomUUID();
        await write(`ask/${id}/messages`, { text: "Talk to support" }, 0);
        current = await query<S["Dialog"]>(`ask/${id}`);
      }
      const res = current.turns.at(-1)?.result;
      await write(
        `ask/${current.id}/support`,
        {
          topic: res?.topic,
          summary: values.get("summary"),
          evidence: values.getAll("evidence"),
          snapshot: res?.snapshot,
          confirmed: true,
        },
        current.version,
      );
      await refresh(current.id);
      show("cases");
      say("Support request recorded in simulation.");
    });
  }
  const previous = (
    <>
      {!box?.recent.length && <p>No saved conversations yet.</p>}
      {box?.recent.map((t) => (
        <button
          type="button"
          key={t.id}
          onClick={() =>
            void run(async () => {
              await refresh(t.id);
              show("chat");
              setMessage("");
            })
          }
        >
          <span>
            {t.title}
            <small>{time(t.updated)}</small>
          </span>
        </button>
      ))}
    </>
  );
  const handoff = () => show("support");
  const linked = box?.tickets.filter((t) => t.thread === chat?.id) ?? [];
  const draft = latest?.draft;
  return (
    <>
      <button type="button" className="askLaunch" onClick={() => start()}>
        <MessagesSquare aria-hidden size={24} />
        <span>Ask LitravaEnergies</span>
        <ArrowUpRight size={22} aria-hidden />
      </button>
      <dialog
        className="askPanel"
        ref={modal}
        aria-label="Ask LitravaEnergies"
        onClose={() => {
          setBox(undefined);
          fresh();
        }}
      >
        <div className="askLayout">
          <aside>
            <Image src={logo} alt="LitravaEnergies" unoptimized className="askLogo" />
            <button type="button" className="askNew" onClick={fresh} disabled={busy}>
              <Plus size={18} aria-hidden />
              New chat
            </button>
            <p>Recent conversations</p>
            <div className="askList">{previous}</div>
            <button type="button" onClick={() => show("cases")}>
              <Headphones size={18} aria-hidden />
              Help & cases
            </button>
          </aside>
          <div className="askMain">
            <div className="askTop">
              <div>
                <strong>Ask LitravaEnergies</strong>
                <small>
                  {account.company} · {account.role} · {site?.name ?? "Organisation"}
                </small>
              </div>
              <button type="button" onClick={() => modal.current?.close()} aria-label="Close assistant">
                <X size={21} />
              </button>
            </div>
            <div className="askTools">
              {area !== "chat" && (
                <button type="button" onClick={() => show("chat")}>
                  <ArrowLeft size={16} aria-hidden />
                  Chat
                </button>
              )}
              <button className="askMobile" type="button" aria-label="New chat" onClick={fresh} disabled={busy}>
                <Plus size={18} />
              </button>
              <button
                className="askMobile"
                type="button"
                onClick={() => show("recent")}
                aria-label="Recent conversations"
              >
                <History size={18} />
              </button>
              <button type="button" onClick={() => show("cases")}>
                Help
              </button>
              <button type="button" onClick={handoff}>
                Talk to support
              </button>
              <button
                type="button"
                aria-label="Refresh conversation"
                onClick={() => void run(() => refresh(chat?.id))}
              >
                <RefreshCw size={17} />
              </button>
            </div>
            <div className="askStatus" role="status">
              {busy ? "Checking records…" : notice || "Simulation · Local AI"}
            </div>
            {error && (
              <div role="alert" className="askError">
                {error}
              </div>
            )}
            <div className="askBody" ref={history} key={area}>
              {area === "recent" && <div className="askList">{previous}</div>}
              {area === "chat" && !chat && (
                <div className="askWelcome">
                  <span className="kicker">Private workspace</span>
                  <h2>
                    What would you <em>like to check?</em>
                  </h2>
                  <p>
                    Ask about your records or plan a diesel request. You review every action separately.
                  </p>
                  <div className="askPrompts">
                    {questions.map((q) => (
                      <button key={q} type="button" disabled={busy} onClick={() => send(q)}>
                        {q}
                        <ArrowUpRight size={17} aria-hidden />
                      </button>
                    ))}
                  </div>
                </div>
              )}
              {area === "chat" &&
                chat?.turns.map((t, n) => (
                  <article key={t.asked + String(n)} className="askTurn">
                    <div className="askBubble">{t.question}</div>
                    <small>Local AI · Simulation</small>
                    <Detail r={t.result} open={open} />
                  </article>
                ))}
              {area === "chat" && latest && (
                <div className="askFollow">
                  {draft && (
                    <button type="button" onClick={() => show("draft")}>
                      Review request draft
                    </button>
                  )}
                  {latest.missing.length > 0 && (
                    <button
                      type="button"
                      className="light"
                      onClick={() => {
                        setMessage(examplePlan);
                        input.current?.focus();
                      }}
                    >
                      Edit a complete example
                    </button>
                  )}
                  {latest.topic === "billing" && (
                    <button
                      type="button"
                      className="light"
                      onClick={() => send("What would remain once it clears?")}
                    >
                      What if it clears?
                    </button>
                  )}
                  {latest.options.length === 3 && (
                    <button type="button" className="light" onClick={() => send("Show more")}>
                      More suppliers
                    </button>
                  )}
                  {latest.record && (
                    <button type="button" className="light" onClick={handoff}>
                      Review support summary
                    </button>
                  )}
                </div>
              )}
              {area === "chat" && linked.length > 0 && (
                <button type="button" className="light" onClick={() => show("cases")}>
                  {linked[0].number} · {linked[0].status}
                </button>
              )}
              {area === "draft" && draft && (
                <section className="askReview">
                  <span className="kicker">Unsent · Diesel</span>
                  <h2>Review request</h2>
                  <p>
                    {draft.litres.toLocaleString()} L · {site?.name} · {draft.frequency}
                  </p>
                  <p>
                    {time(draft.earliest)} to {time(draft.deadline)}
                  </p>
                  <p>
                    Replies by {time(draft.replies_by)} · {draft.mode} · {draft.payment} · {draft.access}{" "}
                    access · {draft.recipient}
                  </p>
                  <p>
                    {draft.budget_kobo
                      ? `₦${(draft.budget_kobo / 100).toLocaleString("en-NG")} per ${draft.budget_unit}`
                      : "No limit specified"}
                  </p>
                  <p>
                    No recipients selected. Confirm these details in the standard form. Eligibility and
                    terms are checked again there.
                  </p>
                  <button
                    type="button"
                    onClick={() =>
                      void run(async () => {
                        if (!chat) return;
                        const checked = await query<S["Dialog"]>(`ask/${chat.id}`);
                        const current = checked.turns.at(-1)?.result;
                        if (
                          !current?.draft ||
                          current.snapshot !== latest?.snapshot ||
                          checked.version !== chat.version
                        ) {
                          setChat(checked);
                          show("chat");
                          warn("Conditions changed. Review fresh results.");
                          return;
                        }
                        open("procurement", current.draft);
                      })
                    }
                  >
                    Open unsent request
                  </button>
                  {latest?.expires && <small>Review before {time(latest.expires)}</small>}
                </section>
              )}
              {area === "support" && (
                <section className="askReview">
                  <span className="kicker">Private · Simulation</span>
                  <h2>Review support request</h2>
                  <p>
                    Route to {latest?.queue ?? "Support"}. Only this summary, record link and checked
                    evidence are shared with authorised reviewers.
                  </p>
                  {latest?.record && <p>Linked record · {box?.records[latest.record]}</p>}
                  <form onSubmit={submit}>
                    <label>
                      Summary
                      <textarea
                        name="summary"
                        required
                        minLength={5}
                        maxLength={250}
                        rows={3}
                        defaultValue={
                          latest?.topic === "delivery"
                            ? "Please review the delivery quantity against the recipient record."
                            : latest?.topic === "billing"
                              ? "Please review the invoice and payment status."
                              : latest?.topic === "quality"
                                ? "Please review the reported quality concern."
                                : "I need help with my workspace."
                        }
                      />
                    </label>
                    <small>
                      Keep contact details, prices, credentials and private bids out of this summary.
                    </small>
                    {latest?.evidence.map((e) => (
                      <label key={e} className="tick">
                        <input type="checkbox" name="evidence" value={e} />
                        {e}
                      </label>
                    ))}
                    <label className="tick">
                      <input type="checkbox" required />
                      Share only these details in the local simulation.
                    </label>
                    <button type="submit" disabled={busy}>
                      Submit case
                    </button>
                  </form>
                </section>
              )}
              {area === "cases" && (
                <section className="askReview">
                  <h2>Help & cases</h2>
                  <p>
                    Simulated staff hours · Monday to Friday, 09:00–17:00 WAT. Refresh for updates. No
                    external contact.
                  </p>
                  <p>For emergencies in Lagos call 112 or 767 immediately.</p>
                  {!box?.tickets.length && <p>No cases in this workspace.</p>}
                  {box?.tickets.map((t) => (
                    <CaseCard
                      key={t.id}
                      ticket={t}
                      event={(action, value) =>
                        void run(async () => {
                          await write(
                            `help/${t.id}/events`,
                            { action, message: value, confirmed: true },
                            t.version,
                          );
                          await refresh(chat?.id);
                          say("Case updated.");
                        })
                      }
                    />
                  ))}
                </section>
              )}
            </div>
            {area === "chat" && (
              <div className="askDock">
                {urgent.test(message) && <Emergency />}
                {box && Object.keys(box.records).length > 0 && (
                  <label className="askSelect">
                    Record
                    <select value={record} onChange={(e) => choose(e.target.value)}>
                      <option value="">Automatic · ask if unclear</option>
                      {Object.entries(box.records).map(([id, title]) => (
                        <option key={id} value={id}>
                          {title}
                        </option>
                      ))}
                    </select>
                  </label>
                )}
                <form
                  onSubmit={(e) => {
                    e.preventDefault();
                    send(message);
                  }}
                >
                  <textarea
                    rows={2}
                    ref={input}
                    maxLength={480}
                    aria-label="Message Ask LitravaEnergies"
                    placeholder="Ask a question…"
                    value={message}
                    onChange={(e) => setMessage(e.target.value)}
                    onKeyDown={(e) => {
                      if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) {
                        e.preventDefault();
                        if (!busy) send(message);
                      }
                    }}
                  />
                  <button type="submit" disabled={busy || !message.trim()} aria-label="Send message">
                    <ArrowUp size={23} />
                  </button>
                </form>
                <small>
                  History saves summaries and rechecks answers. Keep personal and bank details private.
                </small>
              </div>
            )}
          </div>
        </div>
      </dialog>
    </>
  );
}
