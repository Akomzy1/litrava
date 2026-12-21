"use client";

import { useEffect, useRef, useState } from "react";
import type { components } from "../lib/api";
import "./reliability.css";

type Account = components["schemas"]["Account"];
type Install = Event & { prompt: () => Promise<void> };
type Draft = { litres: string; preferred: string };
const blank = { litres: "", preferred: "" };
const slot = "litrava-draft";

export function purge() {
  try { sessionStorage.removeItem(slot); } catch { /* Storage is disabled */ }
  window.dispatchEvent(new Event("draft-purge"));
}

// No identifier or key in storage. A fresh authorised session read provides
// the same per-tab draft access only while membership and selected site hold.
async function key(scope: string) {
  const bytes = new Uint8Array(scope.match(/../g)?.map(v => Number.parseInt(v,16)) ?? []);
  return crypto.subtle.importKey("raw", bytes, "AES-GCM", false, ["encrypt","decrypt"]);
}

async function seal(scope: string, draft: Draft) {
  const iv = crypto.getRandomValues(new Uint8Array(12));
  const data = new TextEncoder().encode(JSON.stringify(draft));
  const bytes = await crypto.subtle.encrypt({name:"AES-GCM", iv},await key(scope), data);
  return btoa(String.fromCharCode(...iv,...new Uint8Array(bytes)));
}

async function restore(scope: string, value: string) {
  const data = Uint8Array.from(atob(value), c => c.charCodeAt(0));
  const raw = await crypto.subtle.decrypt({name:"AES-GCM", iv:data.slice(0,12)},await key(scope),data.slice(12));
  return JSON.parse(new TextDecoder().decode(raw)) as Draft;
}

export function InstallHelp({active,hasPending}: {active:boolean;hasPending:()=>boolean}) {
  const [install, offer] = useState<Install>();
  const [ios, guide] = useState(false);
  const [update, ready] = useState<ServiceWorker>();
  const [hidden, dismiss] = useState(false);
  const [error, warn] = useState("");
  const [applying, apply] = useState(false);
  const focus = useRef<HTMLButtonElement>(null);
  useEffect(() => {
    const standalone = matchMedia("(display-mode: standalone)");
    const installed = () => standalone.matches || (navigator as Navigator & {standalone?:boolean}).standalone;
    const apple = /iPhone|iPad|iPod/.test(navigator.userAgent) ||
      (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
    function sync() {
      guide(apple && !installed());
      if (installed()) offer(undefined);
    }
    function prompt(e: Event) {
      e.preventDefault();
      if (!installed()) offer(e as Install);
    }
    function finished() { offer(undefined); guide(false); }
    sync();
    standalone.addEventListener("change",sync);
    window.addEventListener("beforeinstallprompt",prompt);
    window.addEventListener("appinstalled",finished);
    let disposed=false;
    let detach=()=>{};
    if ("serviceWorker" in navigator) {
      navigator.serviceWorker.register("/sw.js",{scope:"/",updateViaCache:"none"}).then(reg => {
        if(disposed)return;
        function check() {
          ready(navigator.serviceWorker.controller ? reg.waiting ?? undefined : undefined);
        }
        let worker: ServiceWorker|null=null;
        function watch() {
          worker?.removeEventListener("statechange",check);
          worker=reg.installing;
          worker?.addEventListener("statechange",check);
          check();
        }
        watch();
        reg.addEventListener("updatefound",watch);
        navigator.serviceWorker.addEventListener("controllerchange",check);
        detach=()=>{
          worker?.removeEventListener("statechange",check);
          reg.removeEventListener("updatefound",watch);
          navigator.serviceWorker.removeEventListener("controllerchange",check);
        };
      }).catch(() => warn("Offline start unavailable. Keep this tab online."));
    } else warn("Offline start unavailable. Keep this tab online.");
    return () => {
      disposed=true;
      detach();
      standalone.removeEventListener("change",sync);
      window.removeEventListener("beforeinstallprompt",prompt);
      window.removeEventListener("appinstalled",finished);
    };
  },[]);
  function closeHelp() {
    dismiss(true);
    requestAnimationFrame(()=>document.querySelector<HTMLElement>("main h1")?.focus());
  }
  async function installApp(event: Install) {
    try {
      await event.prompt();
    } catch {
      warn("Installation unavailable. Continue using your browser.");
    } finally {
      offer(undefined);
      closeHelp();
    }
  }
  return <div className="reliability">
    {error && <p role="status">{error}</p>}
    {active && (ios || install) && (hidden ?
      <button type="button" onClick={()=>{dismiss(false);requestAnimationFrame(()=>focus.current?.focus());}}>Installation options</button>
      : <section aria-label="Installation options" className="install-help">
        {install ? <button type="button" ref={focus} onClick={()=>void installApp(install)}>Install LitravaEnergies</button> :
          <p>On iPhone or iPad, open this page in Safari, choose Share, then Add to Home Screen. Push alerts require the installed app.</p>}
        <button type="button" ref={install ? undefined : focus} onClick={closeHelp}>Dismiss install guidance</button>
      </section>)}
    {update && active && <div role="status">An update is ready. Finish any approval and save your draft first.
      <button type="button" disabled={applying} onClick={() => {
        if (hasPending()) { warn("Check the result of your last action before updating."); return; }
        if (!navigator.onLine || document.querySelector("main form.plan, main form:focus-within, main details[open], dialog[open], main [aria-busy=true], main [data-unsaved=true], main fieldset:disabled, main .approval, main .reliability input:invalid")) {
          warn("Save or discard your changes and close open panels before updating."); return;
        }
        warn("");
        if (!window.confirm("Reload now? Finish all unsaved work in your tabs first.")) return;
        apply(true);
        function reload(){
          if(navigator.serviceWorker.controller===update) location.reload();
        }
        navigator.serviceWorker.addEventListener("controllerchange",reload);
        update.postMessage("activate-after-review");
        window.setTimeout(()=>{
          navigator.serviceWorker.removeEventListener("controllerchange",reload);
          apply(false);
          warn("Update not confirmed. Finish your work before trying again.");
        },10000);
      }}>Apply update between tasks</button>
    </div>}
  </div>;
}

export function Reliability({account, offline}: {account:Account; offline:boolean}) {
  const [draft,set] = useState<Draft>(blank);
  const [dirty,mark] = useState(false);
  const [consent,allow] = useState(false);
  const [notice,say] = useState("");
  const [channel,choose] = useState("Email");
  const [alerts,enable] = useState("");
  const [received,show] = useState<string[]>([]);
  useEffect(()=>{
    if(!alerts || alerts==="pending" || offline)return;
    function notify(){
      show(prev=>[...new Set([...prev,...(alerts==="Push"?["Push"]:[]),channel])]);
    }
    window.addEventListener("delivery-inbox",notify);
    return ()=>window.removeEventListener("delivery-inbox",notify);
  },[alerts,channel,offline]);
  const revision = useRef(0);
  const scope=account.draft_scope;
  const site = account.sites.find(s=>s.id===account.site_id);
  const permitted = site && (site.role==="requester" || account.role==="household");
  useEffect(() => {
    const rev = ++revision.current;
    function clear() {
      revision.current++; set(blank); mark(false); allow(false); say(""); enable(""); show([]);
    }
    window.addEventListener("draft-purge",clear);
    if(!permitted){
      try { sessionStorage.removeItem(slot); } catch { /* No readable storage. */ }
    } else {
      try {
        const saved = sessionStorage.getItem(slot);
        if (saved) restore(scope,saved).then(value => {
          if(revision.current===rev){ set(value); allow(true); say("Draft restored. Review the time and current terms before continuing."); }
        }).catch(()=>{if(revision.current===rev)purge();});
      }catch{say("Storage unavailable. Closing this page loses your draft.");}
    }
    return () => {revision.current++; window.removeEventListener("draft-purge",clear);};
  },[scope,permitted]);
  function discard(){
    revision.current++; set(blank); mark(false); allow(false);
    try {sessionStorage.removeItem(slot); say("Draft cleared.");}
    catch {say("Storage unavailable. Close this tab on a shared device.");}
  }
  async function save(){
    const rev=++revision.current;
    if(!consent || !valid())return;
    try {
      const value=await seal(scope,draft);
      if(rev!==revision.current)return;
      sessionStorage.setItem(slot,value);
      mark(false);
      say("Saved in this tab only. Nothing submitted.");
    }catch{say("Storage unavailable. Closing this page loses your draft.");}
  }
  function valid(){
    if(!/^[1-9]\d{0,6}$/.test(draft.litres) || Number(draft.litres)>1000000 ||
      !(Date.parse(`${draft.preferred}:00+01:00`)>Date.now()+7200000) || Number(draft.preferred.slice(11,13))<2){
      say("Enter 1–1,000,000 whole litres and a future WAT time with two hours for review on the same day.");return false;
    }
    return true;
  }
  return <section aria-label="Connection and alerts" className="reliability" data-unsaved={dirty}>
    {offline && <h2 role="status">Offline · Draft only</h2>}
    {permitted && <details open={offline || undefined} onToggle={e=>{if(offline&&!e.currentTarget.open)e.currentTarget.open=true;}}>
      <summary>Diesel draft · this tab only</summary>
      <p>No orders or messages are queued. Only your litres and preferred time can be saved until sign-out or a change of access.</p>
      <label className="draft-consent"><input type="checkbox" checked={consent} onChange={e=>e.target.checked?allow(true):discard()}/> Allow this tab to save my draft</label>
      {consent && <>
        <label>Draft litres<input type="number" autoComplete="off" value={draft.litres} onChange={e=>{revision.current++;mark(true);set({...draft,litres:e.target.value});say("Unsent · save your changes.");}}/></label>
        <label>Preferred delivery time (WAT)<input type="datetime-local" autoComplete="off" value={draft.preferred} onChange={e=>{revision.current++;mark(true);set({...draft,preferred:e.target.value});say("Unsent · save your changes.");}}/></label>
        <button type="button" onClick={save}>Save draft</button>
        <button type="button" disabled={offline} onClick={()=>{
          if(valid()) window.dispatchEvent(new CustomEvent("refill-draft",{detail:{litres:Number(draft.litres),preferred:draft.preferred,site:account.site_id}}));
        }}>Review online</button>
        <button type="button" onClick={discard}>Discard draft</button>
      </>}
      <p role="status" aria-atomic="true">{notice}</p>
    </details>}
    {!offline && <details><summary>Alert preferences · simulation</summary>
      <p>On iPhone, add the app to your Home Screen for push support. In-app updates stay in Deliveries or Delivery alerts. Simulate browser permission here. Critical updates also go to your selected fallback. No messages leave this device.</p>
      <label>Fallback channel<select disabled={!!alerts} value={channel} onChange={e=>choose(e.target.value)}><option>Email</option><option>SMS</option></select></label>
      {!alerts ? <button type="button" onClick={()=>enable("pending")}>Enable alerts</button> :
        <button type="button" onClick={()=>{enable("");show([]);}}>Turn off alerts</button>}
      {alerts==="pending" ? <>
        <button type="button" onClick={()=>enable("Push")}>Allow simulated push</button>
        <button type="button" onClick={()=>enable("Fallback")}>Decline push</button>
      </> : alerts && <>
        <button type="button" onClick={()=>show([...new Set([...received,...(alerts==="Push"?["Push"]:[]),channel])])}>Test critical update</button>
        <button type="button" onClick={()=>show([...new Set([...received,channel])])}>Test push failure</button>
        <p role="status">{received.length ? `Booking update · ${received.join(" and ")} · simulated once` : `${alerts} enabled`}</p>
      </>}
    </details>}
  </section>;
}
