"use client";

import { ArrowLeft, ArrowRight, Inbox, LogOut, MapPin, ShieldCheck } from "lucide-react";
import Image from "next/image";
import Link from "next/link";
import { Fragment, useEffect, useRef, useState } from "react";
import lagoon from "../../../website/assets/lagos.webp";
import type { components } from "../lib/api";
import { Assistant } from "./assistant";
import { Usage } from "./usage";
import { CommercialActivity, Portfolio } from "./portfolio";
import { MonthClose } from "./month-close";
import { Subscription } from "./subscription";
import { Finance } from "./finance";
import { Jobs } from "./jobs";
import { Operations } from "./operations";
import { Procurement } from "./procurement";
import { Reconciliation } from "./reconciliation";
import { type Action, Register } from "./register";
import { Relationships } from "./relationships";
import { InstallHelp, Reliability, purge } from "./reliability";

type Schema = components["schemas"];
type Account = Schema["Account"];
type Stage = Schema["Step"]["stage"] | "loading";
type Data = {
  operations: Schema["Overview"] | null;
  ledger: Schema["Ledger"] | null;
  account: Account;
  profiles: Schema["Profile"][];
  records: Schema["Simulation"][];
};

const numbers = [
  "Company admin",
  "Lekki requester",
  "Yaba approver",
  "Household",
  "Palm Quay dispatcher",
  "Arch Road dispatcher",
  "Supplier finance",
  "Operations reviewer",
  "Lekki recipient",
  "Guest on invitation",
  "Tide House dispatcher",
  "Palm Yard dispatcher",
  "Hotel director",
  "Tide House finance",
  "Palm Yard finance",
  "Hotel recipient",
  "Hotel requester",
  "Zone reviewer",
];

class Failure extends Error {
  constructor(
    message: string,
    readonly status: number,
  ) {
    super(message);
  }
}

let scope = "";
const uncertain = new Map<string,string>();
function resetScope(next = "") {
  if(scope && scope!==next) { purge(); uncertain.clear(); }
  scope=next;
}

async function query<T>(path: string, body?: object, headers?: Record<string,string>):Promise<T> {
  if(!navigator.onLine) throw new Failure("Offline. Nothing was submitted.",409);
  const key=headers?.["Idempotency-Key"];
  if(!body || !key) return request<T>(path,body,headers);
  const original = scope;
  const signature = JSON.stringify([scope,path,headers?.["If-Match"],body]);
  const saved = uncertain.get(signature);
  const id = saved ?? key;
  const status = document.getElementById("command-status");
  const lookup=async () => {
    if(status) status.textContent="Checking status…";
    try {
      const receipt=await request<T>(`commands/${id}`);
      uncertain.delete(signature);
      return receipt;
    } catch(e) {
      if(e instanceof Failure && e.status===404) return;
      throw new Failure("Check the connection and review this action again.",409);
    } finally {if(status)status.textContent="";}
  };
  if(saved) {
    const receipt=await lookup();
    if(receipt)return receipt;
    if(!window.confirm("No result yet. Retry this identical action with its original reference?"))
      throw new Failure("Action still unconfirmed.",409);
  }
  if(!original || original!==scope) throw new Failure("Refresh your workspace.",409);
  uncertain.set(signature,id);
  try {
    const result=await request<T>(path,body,{...headers,"Idempotency-Key":id,"X-Workspace-Scope":original});
    uncertain.delete(signature);
    return result;
  } catch(e) {
    if(e instanceof Failure && e.status<500){uncertain.delete(signature);throw e;}
    const receipt=await lookup();
    if(receipt)return receipt;
    throw new Failure("Result unknown. Review and repeat the same action to check or retry.",409);
  }
}

async function request<T>(path: string, body?: object, headers?: Record<string, string>): Promise<T> {
  const response = await fetch(`/api/v1/access/${path}`, {
    method: body ? "POST" : "GET",
    body: body ? JSON.stringify(body) : undefined,
    headers: {
      "X-Litrava": "workspace",
      "Content-Type": "application/json",
      ...headers,
    },
    cache: "no-store",
    signal: AbortSignal.timeout(16000),
  });
  const value = await response.json().catch(() => null);
  if(response.status===401){purge(); resetScope();}
  if(response.ok && !value && headers?.["Idempotency-Key"]) throw Error("Missing confirmation");
  if (!response.ok) throw new Failure(value?.detail ?? "Please refresh and try again.", response.status);
  return value;
}

async function readWorkspace(): Promise<Data> {
  const account = await query<Account>("me");
  const profiles = await Promise.all(
    account.suppliers.map((s) => query<Schema["Profile"]>(`suppliers/${s.id}`)),
  );
  const records = account.kind === "operations" && account.role === "reviewer" ? await query<Schema["Simulation"][]>("policy/records") : [];
  const ledger = account.signer ? await query<Schema["Ledger"]>("relationships") : null;
  let operations: Data["operations"] = null;
  if (account.kind === "operations" && ["reviewer", "zone_reviewer"].includes(account.role)) {
    try {
      operations = await query<Schema["Overview"]>("operations");
    } catch (error) {
      // Never keep a stale report or suppress auth and scope errors.
      if (!(error instanceof Failure) || error.status < 500) throw error;
    }
  }
  return { account, profiles, records, ledger, operations };
}

export function Workspace(){
  const [active,activate]=useState(false);
  return <><InstallHelp active={active} hasPending={()=>uncertain.size>0}/><div role="status" id="command-status" className="pending-operation" /><Session activate={activate}/></>;
}

function Session({activate}:{activate:(active:boolean)=>void}) {
  const [offline,disconnected]=useState(false);
  const [checking,recheck]=useState(0);
  useEffect(()=>{
    const lost=()=>{epoch.current++;disconnected(true);};
    const online=()=>{epoch.current++;recheck(n=>n+1);};
    const changed=()=>{resetScope();purge();setData(undefined);setStage("loading");online();};
    window.addEventListener("offline",lost);
    window.addEventListener("online",online);
    const channel = typeof BroadcastChannel!=="undefined" ? new BroadcastChannel("workspace-change"):null;
    channel?.addEventListener("message",changed);
    return ()=>{window.removeEventListener("offline",lost);window.removeEventListener("online",online);channel?.close();};
  },[]);
  function changeTabs(){
    if(typeof BroadcastChannel!=="undefined"){
      const channel=new BroadcastChannel("workspace-change");
      channel.postMessage("refresh");channel.close();
    }
  }
  const [stage, setStage] = useState<Stage>("loading");
  const [data, setData] = useState<Data>();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [note, setNote] = useState("");
  const [inbox, setInbox] = useState("");
  const [workspace, chooseWorkspace] = useState("");
  const [mobile, setMobile] = useState("");
  const [code, setCode] = useState("");
  const epoch = useRef(0);
  const context = useRef("");
  const focus = useRef<HTMLHeadingElement>(null);
  useEffect(()=>{
    activate(stage==="signed_in" && !offline && !busy);
  },[activate,stage,offline,busy]);
  // The sign-in and code steps have no authenticated refresh loop.
  useEffect(()=>{
    if(!offline || stage==="signed_in" || stage==="loading") return;
    const resume=()=>{if(navigator.onLine) disconnected(false);};
    resume();
    window.addEventListener("online",resume);
    return ()=>window.removeEventListener("online",resume);
  },[offline,stage]);

  useEffect(() => {
    if (stage !== "loading") focus.current?.focus();
  }, [stage]);

  useEffect(() => {
    if (stage === "loading" || stage === "signed_in") {
      async function refresh() {
        if (document.hidden || busy) return;
        if (!navigator.onLine) {disconnected(true);return;}
        const current = ++epoch.current;
        try {
          const fresh = await readWorkspace();
          if (current !== epoch.current) return;
          resetScope(fresh.account.draft_scope);
          disconnected(false);
          const scope = [fresh.account.company, fresh.account.role, fresh.account.site_id].join("/");
          if (context.current && context.current !== scope) {
            setNote("");
            setError("");
          }
          context.current = scope;
          setData(fresh);
          setStage("signed_in");
        } catch (e) {
          if (current !== epoch.current) return;
          if(!navigator.onLine || !(e instanceof Failure) || e.status>=500){disconnected(true);return;}
          resetScope(); purge(); disconnected(false);
          setData(undefined);
          setNote("");
          setStage("signed_out");
          if (stage !== "loading" || !(e instanceof Failure && e.status === 401)) {
            setError(e instanceof Failure ? e.message : "Could not check access. Reload the page.");
          }
        }
      }
      if (stage === "loading" || checking) void refresh();
      const timer = setInterval(refresh, 15000);
      window.addEventListener("focus", refresh);
      window.addEventListener("pageshow", refresh);
      return () => {
        epoch.current++;
        clearInterval(timer);
        window.removeEventListener("focus", refresh);
        window.removeEventListener("pageshow", refresh);
      };
    }
  }, [stage, busy, checking]);

  async function run(work: () => Promise<void>) {
    if (busy) return;
    epoch.current++;
    setBusy(true);
    setError("");
    setNote("");
    try {
      await work();
    } catch (e) {
      if (e instanceof Failure && e.status === 401) {
        setData(undefined);
        setStage("signed_out");
        setInbox("");
        setCode("");
      }
      setError(e instanceof Failure ? e.message : "Connection lost. Refresh to check your last action.");
    } finally {
      setBusy(false);
    }
  }

  function login() {
    void run(async () => {
      const next =
        stage === "signed_out"
          ? await query<Schema["Step"]>("auth/challenges", workspace ? { mobile, workspace } : { mobile })
          : await query<Schema["Step"]>("auth/verify", { code });
      setCode("");
      setInbox("");
      if (next.stage === "signed_in") {
        const fresh=await readWorkspace();
        purge(); changeTabs(); resetScope(fresh.account.draft_scope); setData(fresh);
      }
      setStage(next.stage);
    });
  }

  function logout() {
    void run(async () => {
      await query("logout", {});
      purge(); resetScope(); changeTabs();
      setData(undefined);
      setStage("signed_out");
      setInbox("");
      setCode("");
      setMobile(""); chooseWorkspace("");
    });
  }

  const act: Action = (path, body, version, message) =>
    void run(async () => {
      if (path === "operations/audit") {
        const history = await query<Schema["ZoneHistory"]>(path);
        const file = new Blob([JSON.stringify(history, null, 2)], { type: "application/json" });
        const anchor = document.createElement("a");
        anchor.href = URL.createObjectURL(file);
        anchor.download = "simulated-zone-audit.json";
        anchor.click();
        URL.revokeObjectURL(anchor.href);
        setNote(message);
        return;
      }
      if (body && path.endsWith("/export")) {
        const approved = await query<Schema["Link"]>(path, body, {
          "If-Match": String(version),
        });
        const file = new Blob(
          [
            JSON.stringify(
              {
                simulation: true,
                buyer: approved.buyer,
                supplier: approved.supplier,
                versions: approved.documents,
              },
              null,
              2,
            ),
          ],
          { type: "application/json" },
        );
        const anchor = document.createElement("a");
        anchor.href = URL.createObjectURL(file);
        anchor.download = "fictional-agreements.json";
        anchor.click();
        URL.revokeObjectURL(anchor.href);
        // Export is a read. A download can cancel a redundant follow-up fetch.
        setNote(message);
        return;
      } else if (body && path.endsWith("/check-terms")) {
        message = (await query<Schema["Result"]>(path, body)).message;
      } else if (body && version !== undefined) {
        const key = crypto.randomUUID();
        try {
          await query(path, body, {
            "Idempotency-Key": key,
            "If-Match": String(version),
          });
        } catch (e) {
          if (e instanceof Failure && e.status < 500) throw e;
          const result = await query<Schema["Receipt"]>(`commands/${key}`).catch(() => null);
          if (!result) throw new Failure("Could not confirm the change. Refresh to check the record.", 503);
        }
      } else if (path.endsWith("/evidence")) {
        const file = await query<{
          issuer: string;
          company: string;
          reference: string;
          zone: string | null;
          product: string;
          activity: string;
        }>(path);
        message = [file.company, file.issuer, file.reference, file.product, file.activity, file.zone]
          .filter(Boolean)
          .join(" · ");
      } else await query(path);
      const fresh=await readWorkspace();
      if(fresh.account.draft_scope!==scope)changeTabs();
      resetScope(fresh.account.draft_scope);
      setData(fresh);
      setNote(message);
    });

  const status = (
    <div className="notice" aria-live="polite">
      {error ? <p role="alert">{error}</p> : busy ? "Checking…" : note}
    </div>
  );
  if(offline&&!data)return <section><h1>Offline</h1><p>Connect to check your session. Your first visit needs internet access.</p><button type="button" onClick={()=>recheck(n=>n+1)}>Retry</button></section>;
  if (stage === "loading") return <p role="status">Checking your session…</p>;
  if (!data) {
    const start = stage === "signed_out";
    return (
      <>
        <div className="entry">
          <div className="cover">
            <Image fill priority unoptimized src={lagoon} alt="" />
            <span className="location">
              <MapPin size={16} aria-hidden />
              Lagos State, Nigeria
            </span>
            <p>
              Your diesel
              <br />
              <em>workspace.</em>
            </p>
            <small>Fictional accounts only. Ordering and payments are disabled.</small>
          </div>
          <section className="gate">
            <span className="kicker">
              <ShieldCheck size={18} aria-hidden />
              Local simulation
            </span>
            <h1 tabIndex={-1} ref={focus}>
              {start ? "Sign in" : stage === "mobile" ? "Check your inbox" : "Operations MFA"}
            </h1>
            <p>
              {start
                ? "Use a fictional mobile number below. No SMS will be sent."
                : stage === "mobile"
                  ? "Open the local inbox and enter the six-digit code within five minutes."
                  : "Verify a second code from the simulated operations inbox to open the review desk."}
            </p>
            <form
              onSubmit={(e) => {
                e.preventDefault();
                login();
              }}
            >
              {start ? (
                <>
                <label>
                  Demo mobile number
                  <input
                    required
                    inputMode="numeric"
                    autoComplete="off"
                    pattern="000000000[0-9]{2}"
                    maxLength={11}
                    placeholder="00000000001"
                    value={mobile}
                    onChange={(e) => setMobile(e.target.value)}
                  />
                </label>
                <details>
                  <summary>More than one workspace?</summary>
                  <label>Choose an existing membership
                    <select value={workspace} onChange={e=>chooseWorkspace(e.target.value)}>
                      <option value="">Single membership</option>
                      <option value="buyer">Buying</option>
                      <option value="supplier">Supplying</option>
                    </select>
                  </label>
                </details>
                </>
              ) : (
                <>
                  <button
                    type="button"
                    className="light"
                    disabled={busy}
                    onClick={() =>
                      void run(async () => {
                        setInbox((await query<Schema["Proof"]>("auth/inbox")).code);
                      })
                    }
                  >
                    <Inbox size={18} aria-hidden />
                    Open local inbox
                  </button>
                  {inbox && <output aria-label="Local code">{inbox}</output>}
                  <label>
                    One-time code
                    <input
                      required
                      inputMode="numeric"
                      autoComplete="off"
                      pattern="[0-9]{6}"
                      maxLength={6}
                      value={code}
                      onChange={(e) => setCode(e.target.value)}
                    />
                  </label>
                </>
              )}
              <button type="submit" disabled={busy}>
                {start ? "Request code" : "Verify code"}
                <ArrowRight size={19} aria-hidden />
              </button>
            </form>
            {status}
            {start ? (
              <details>
                <summary>Fictional account directory</summary>
                {numbers.map((label, i) => {
                  const number = String(i + 1).padStart(11, "0");
                  return (
                    <button key={label} className="line" type="button" onClick={() => setMobile(number)}>
                      {label}
                      <span>{number}</span>
                    </button>
                  );
                })}
              </details>
            ) : (
              <button type="button" className="line" disabled={busy} onClick={logout}>
                Start again with a new code
              </button>
            )}
          </section>
        </div>
        <Link className="back" href="/">
          <ArrowLeft size={17} aria-hidden />
          Back to coverage preview
        </Link>
      </>
    );
  }
  const { account, profiles, records } = data;
  const active = account.sites.find((s) => s.id === account.site_id);
  return (
    <>
      <Reliability key={`draft/${account.draft_scope}`} account={account} offline={offline}/>
      {offline ? <button type="button" onClick={()=>recheck(n=>n+1)}>Check connection</button> : <Fragment key={`workspace/${account.draft_scope}`}>
      <div className="headline">
        <div>
          <span className="kicker">
            {account.kind} / {account.role}
          </span>
          <h1 ref={focus} tabIndex={-1}>
            {account.company}
          </h1>
        </div>
        <button type="button" className="light" disabled={busy} onClick={logout}>
          <LogOut size={17} aria-hidden />
          Sign out
        </button>
      </div>
      <p>
        Simulation only. Suppliers and basic buyers join free at launch. No live ordering or payments.
        {account.kind === "buyer" &&
          " Invite a supplier you trust or discover new suppliers through LitravaEnergies where your terms allow."}
      </p>
      {data.operations && account.kind==="operations" && account.role==="reviewer" && <CommercialActivity key={account.draft_scope} query={query} />}
      {data.operations && <Operations report={data.operations} act={act} busy={busy} />}
      {!data.operations && account.kind === "operations" && ["reviewer", "zone_reviewer"].includes(account.role) && (
        <section className="paper" aria-label="Coverage report unavailable">
          <p role="status">The coverage report is temporarily unavailable. You’re still signed in.</p>
          <button type="button" disabled={busy} onClick={() => recheck(n => n + 1)}>
            Retry coverage report
          </button>
        </section>
      )}
      {account.role !== "zone_reviewer" && <Assistant
        key={`ask/${account.company}/${account.role}/${account.site_id}`}
        account={account}
        query={query}
      />}
      {status}
      <fieldset disabled={busy}>
        {active && (
          <div className="spread">
            <section className="paper">
              <h2>Delivery sites</h2>
              {account.sites.map((site) => (
                <button
                  key={site.id}
                  type="button"
                  className="line"
                  aria-pressed={site.id === active.id}
                  onClick={() =>
                    act(`sites/${site.id}/select`, {}, account.version, "Delivery site selected.")
                  }
                >
                  {site.name}
                  <span>
                    {site.neighbourhood} · {site.region}
                  </span>
                  <span>
                    {site.asset} · {site.centre}
                  </span>
                </button>
              ))}
            </section>
            <section className="selected">
              <span className="kicker">
                <MapPin size={16} aria-hidden />
                Selected site
              </span>
              <h2>{active.name}</h2>
              <p>
                {active.id !== active.location_id && <>{active.location} · </>}
                {active.neighbourhood} · {active.lga} · {active.state} State
              </p>
              <p>Site role · {active.role}</p>
              <small>Site access does not guarantee supplier availability.</small>
            </section>
          </div>
        )}
        {((active && ["approver", "requester", "household"].includes(active.role)) ||
          (account.kind === "supplier" && account.role === "dispatcher")) && (
          <Procurement key={`quotes/${account.company}/${account.site_id}`} account={account} query={query} />
        )}
        {account.role !== "zone_reviewer" && <Jobs key={`jobs/${account.company}/${account.site_id}`} account={account} query={query} />}
        {account.kind==="buyer" && active && ["admin","staff"].includes(account.role) &&
          <>
            <Subscription key={account.draft_scope} query={query} />
            {(active.role === "approver" || account.role === "admin") &&
              <MonthClose key={`close/${account.draft_scope}`} query={query} site={active.name} />}
            {(active.role === "approver" || account.role === "admin") &&
              <Usage key={`usage/${account.draft_scope}`} query={query} site={active.name} />}
            {(active.role === "approver" || active.role === "recipient" || account.role === "admin") &&
              <Portfolio key={`portfolio/${account.draft_scope}`} query={query}
                site={active.name} admin={account.role==="admin"} viewer={active.role==="recipient"} />}
          </>}
        {(["finance", "admin", "reviewer", "household"].includes(account.role) ||
          active?.role === "approver") && (
          <Finance key={`finance/${account.company}/${account.site_id}`} account={account} query={query} />
        )}
        {(["finance", "admin", "household"].includes(account.role) ||
          active?.role === "approver" ||
          active?.role === "recipient") && (
          <Reconciliation key={`review/${account.company}/${account.site_id}`} query={query} />
        )}
        {data.ledger && (
          <Relationships key={account.company} account={account} ledger={data.ledger} act={act} />
        )}
        {account.team.length > 0 && (
          <section className="paper">
            <h2>Team access</h2>
            <p>Invite a fictional colleague or change their sites. Changes end their current sessions.</p>
            {account.team.map((person) => (
              <details key={person.id + person.version}>
                <summary>
                  {person.name} · {person.state}
                </summary>
                <p>
                  {person.mobile} ·{" "}
                  {person.sites
                    .map((s) => `${s.location} / ${s.asset} / ${s.centre} / ${s.role}`)
                    .join(", ") || "No sites assigned"}
                </p>
                <form
                  onSubmit={(e) => {
                    e.preventDefault();
                    const fields = new FormData(e.currentTarget);
                    act(
                      `members/${person.id}/access`,
                      {
                        role: fields.get("role"),
                        site_ids: fields.getAll("sites"),
                      },
                      person.version,
                      "Team access saved. Sign in with the assigned number.",
                    );
                  }}
                >
                  <label>
                    Site role
                    <select name="role" defaultValue={person.sites[0]?.role}>
                      <option value="requester">Requester</option>
                      <option value="approver">Approver</option>
                      <option value="recipient">Recipient</option>
                    </select>
                  </label>
                  {account.sites.map((s) => (
                    <label className="tick" key={s.id}>
                      <input
                        type="checkbox"
                        name="sites"
                        value={s.id}
                        defaultChecked={person.sites.some((g) => g.id === s.id)}
                      />
                      {s.name} · {s.asset} · {s.centre}
                    </label>
                  ))}
                  <button type="submit">
                    {person.state === "No access" ? "Invite locally" : "Save access"}
                  </button>
                  {person.state !== "No access" && (
                    <button
                      className="light"
                      type="button"
                      onClick={() =>
                        act(
                          `members/${person.id}/access`,
                          { role: "remove", site_ids: [] },
                          person.version,
                          "Access removed. Existing sessions have ended.",
                        )
                      }
                    >
                      Remove access
                    </button>
                  )}
                </form>
              </details>
            ))}
          </section>
        )}
        <Register account={account} profiles={profiles} records={records} act={act} />
      </fieldset>
      <Link className="back" href="/">
        <ArrowLeft size={17} aria-hidden />
        Public coverage preview
      </Link>
      </Fragment>}
    </>
  );
}
