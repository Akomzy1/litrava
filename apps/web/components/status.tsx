"use client";

import { Check, CircleAlert, Database, RefreshCw, Server, Minus, LoaderCircle } from "lucide-react";
import { useCallback, useEffect, useRef, useState } from "react";
import { Button } from "./ui/button";
import { checkConnection, type Connection, messages } from "../lib/status";

function Indicator({ label, value }: { label: string; value: string }) {
  const Icon = label === "API" ? Server : Database;
  const Mark = {
    Available: Check, Ready: Check, Checking: LoaderCircle,
    Unavailable: CircleAlert, Unchecked: Minus,
  }[value] ?? Minus;
  return (
    <div className="status-row">
      <dt><Icon size={20} aria-hidden="true" />{label}</dt>
      <dd data-state={value}><Mark size={16} aria-hidden="true" />{value}</dd>
    </div>
  );
}

export function StatusRows({ state }: { state: Connection }) {
  const waiting = state === "checking";
  const api = state === "api" ? "Unavailable" : "Available";
  const database = { connected: "Ready", database: "Unavailable", api: "Unchecked",
    unknown: "Unchecked", checking: "Checking" }[state];
  return (
    <dl aria-busy={waiting}>
      <Indicator label="API" value={waiting ? "Checking" : api} />
      <Indicator label="Database" value={database} />
    </dl>
  );
}

export function Status() {
  const [state, setState] = useState<Connection>("checking");
  const [checked, setChecked] = useState("");
  const active = useRef<AbortController | null>(null);

  const refresh = useCallback(async (manual = false) => {
    active.current?.abort();
    const controller = new AbortController();
    active.current = controller;
    if (manual) setState("checking");
    const signal = AbortSignal.any([controller.signal, AbortSignal.timeout(7500)]);
    const result = await checkConnection(signal);
    if (controller.signal.aborted) return;
    setState(result);
    setChecked(new Date().toLocaleTimeString("en-GB", { timeZone: "Africa/Lagos" }));
  }, []);

  useEffect(() => {
    const poll = () => { if (!document.hidden) void refresh(); };
    poll();
    const interval = setInterval(poll, 15000);
    document.addEventListener("visibilitychange", poll);
    window.addEventListener("online", poll);
    window.addEventListener("offline", poll);
    return () => {
      active.current?.abort();
      clearInterval(interval);
      document.removeEventListener("visibilitychange", poll);
      window.removeEventListener("online", poll);
      window.removeEventListener("offline", poll);
    };
  }, [refresh]);

  const waiting = state === "checking";
  const failed = !waiting && state !== "connected";
  return (
    <section className="panel" aria-labelledby="status-title">
      <div className="panel-top">
        <h2 id="status-title">System status</h2>
        <Button onClick={() => refresh(true)} disabled={waiting}>
          <RefreshCw aria-hidden="true" size={16} />{failed ? "Retry" : "Refresh"}
        </Button>
      </div>
      <StatusRows state={state} />
      <p role="status" className={failed ? "error" : ""}>
        {failed || !checked || waiting ? messages[state] : `Last checked at ${checked} WAT`}
      </p>
    </section>
  );
}
