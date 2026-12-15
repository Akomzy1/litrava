"use client";

import { useEffect, useRef, useState, type FormEvent } from "react";
import type { components } from "../lib/api";
import { Button } from "./ui/button";

type Schema = components["schemas"];
type Zone = Schema["Zone"];
type Site = { market: string; name: string; lat: string; lon: string };
const service = "/api/v1/coverage";
const money = new Intl.NumberFormat("en-NG", { style: "currency", currency: "NGN",
  minimumFractionDigits: 0, maximumFractionDigits: 2 });
const unavailable = "Coverage check unavailable. Check the API and database, then try again.";
const explanations = {
  unmapped: "No verified coverage for this location in the simulation. Check the area or enter a test pin. You can also try again later.",
  suspended: "This area is paused. Keep this site and check again later.",
  no_eligible: "No eligible supplier meets these requirements here. Check the volume, time and payment terms or try again later.",
  examples: "Fictional comparisons only. Distances are straight-line estimates. Times come from sample supplier records.",
};

export function Coverage() {
  const [zones, setZones] = useState<Zone[]>([]);
  const [site, setSite] = useState<Site>({ market: "", name: "", lat: "", lon: "" });
  const [sites, setSites] = useState<Site[]>([]);
  const [result, setResult] = useState<Schema["Comparison"] | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [load, setLoad] = useState(0);
  const current = useRef<AbortController | null>(null);
  const markets = new Map(zones.map(z => [z.market, z.label]));
  const local = zones.filter(z => z.market === site.market);
  const selected = local.find(z => z.name.toLowerCase() === site.name.trim().toLowerCase());

  useEffect(() => {
    const controller = new AbortController();
    async function catalogue() {
      try {
        const res = await fetch(service, { cache: load ? "reload" : "no-store",
          signal: AbortSignal.any([controller.signal, AbortSignal.timeout(10000)]) });
        if (!res.ok) throw new Error();
        const data: Schema["Catalogue"] = await res.json();
        if (controller.signal.aborted) return;
        if (!data.zones.length) return setError("No preview areas are configured. Try again later.");
        setZones(data.zones);
        setSite(previous => ({ ...previous, market: data.zones[0].market }));
      } catch {
        if (!controller.signal.aborted) setError(unavailable);
      }
    }
    void catalogue();
    return () => { controller.abort(); current.current?.abort(); };
  }, [load]);

  function clear() {
    current.current?.abort();
    setResult(null);
    setError("");
    setBusy(false);
  }

  function choose(next: Site) {
    clear();
    setSite(next);
  }

  async function check(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    clear();
    const values = new FormData(event.currentTarget);
    const pinned = Boolean(site.lon || site.lat);
    if (pinned && !(site.lon && site.lat)) return setError("Enter both latitude and longitude.");
    if (!site.name.trim()) return setError("Name your area or test site.");
    setSites(previous => [...previous.filter(s => s.name !== site.name ||
      s.lon !== site.lon || s.lat !== site.lat || s.market !== site.market), site]);
    if (!pinned && !selected) return setError(explanations.unmapped);
    const body: Schema["Search"] = {
      market: site.market,
      ...(pinned ? { longitude: Number(site.lon), latitude: Number(site.lat) } : { zone: selected?.id }),
      litres: Number(values.get("litres")),
      payment: values.get("payment") === "credit" ? "credit" : "prepaid",
      within_minutes: Number(values.get("minutes")),
      usual_only: values.has("usual"),
    };
    const controller = new AbortController();
    current.current = controller;
    setBusy(true);
    try {
      const response = await fetch(service, {
        method: "POST", headers: { "Content-Type": "application/json" },
        signal: AbortSignal.any([controller.signal, AbortSignal.timeout(10000)]),
        body: JSON.stringify(body),
      });
      if (!response.ok) throw new Error();
      const data: Schema["Comparison"] = await response.json();
      if (!controller.signal.aborted) setResult(data);
    } catch {
      if (!controller.signal.aborted) setError(unavailable);
    } finally {
      if (!controller.signal.aborted) setBusy(false);
    }
  }

  return <section className="coverage panel" aria-labelledby="coverage-title">
    <h2 id="coverage-title">Check a delivery location</h2>
    <p>Try a fictional household or business site. Each area uses a sample pin. No live orders.</p>
    {!zones.length ? <div aria-live="polite">
      {error ? <><p>{error}</p><Button onClick={() => { setError(""); setLoad(n => n + 1); }}>
        Reload areas</Button></> : <p>Loading areas…</p>}
    </div> : <>
      {sites.length > 0 && <div className="saved">
        <span>Sites in this tab</span>
        {sites.map(s => <Button type="button" variant="outline" key={JSON.stringify(s)}
          onClick={() => choose(s)}>{s.name}{s.lat && ` · ${s.lat}, ${s.lon}`}</Button>)}
        <button type="button" onClick={() => { clear(); setSites([]); }}>Clear list</button>
      </div>}
      <form onSubmit={check} onChange={clear}>
        {markets.size > 1 && <label>Market<select value={site.market} onChange={e =>
          choose({ name: "", market: e.target.value, lat: "", lon: "" })}>
          {[...markets].map(([id, label]) => <option key={id} value={id}>{label}</option>)}
        </select></label>}
        <div className="criteria">
          <label>Area or site name<input required maxLength={80} value={site.name}
            onChange={e => choose({ ...site, name: e.target.value })}
            placeholder="Type or choose an area" list="examples" autoComplete="off" /></label>
          <datalist id="examples">{local.map(z =>
            <option key={z.id} value={z.name}>{z.lga} · {z.label}</option>)}</datalist>
          <label>Litres<input name="litres" type="number" min="1" max="1000000" required defaultValue="600" /></label>
          <label>Delivery within<select name="minutes" defaultValue="180">
            <option value="60">1 hour</option><option value="120">2 hours</option>
            <option value="180">3 hours</option><option value="360">6 hours</option>
          </select></label>
          <label>Payment<select name="payment">
            <option value="prepaid">Prepaid</option><option value="credit">Credit required</option>
          </select></label>
          <Button type="submit" disabled={busy}>{busy ? "Checking…" : "Check coverage"}</Button>
        </div>
        <div className="preferences">
          <details>
            <summary>Use a test pin instead</summary>
            <p>Use fictional points only. A pin overrides the named area. Clear both fields to use the area example.</p>
            <div className="pin">
              <label>Latitude<input type="number" step="any" min="-90" max="90"
                value={site.lat} onChange={e => choose({ ...site, lat: e.target.value })} /></label>
              <label>Longitude<input type="number" step="any" min="-180" max="180"
                value={site.lon} onChange={e => choose({ ...site, lon: e.target.value })} /></label>
            </div>
          </details>
          <label><input type="checkbox" name="usual" /> Usual supplier only</label>
        </div>
      </form>
      <div aria-live="polite" className="comparison">
        {error && <p className="error">{error}</p>}
        {result && <>
          {result.fee_review_required && <p>
            Overlapping zones have conflicting delivery fees. Affected suppliers are hidden
            until they clarify the fee. Check the site pin or try again later.
          </p>}
          {(!result.fee_review_required || result.result === "examples") &&
            <p>{explanations[result.result]}</p>}
          {result.options?.map(item => <article key={item.supplier}>
            <div><h3>{item.supplier}{item.usual && " · Usual"}</h3>
              <p>{item.area} · {(item.distance_m / 1000).toFixed(1)} km · {item.eta_minutes} min</p>
              <p>{item.otif == null || item.resolved < 10 ? "Limited history" :
                `${item.otif}% on time and in full · ${item.resolved} examples`}</p></div>
            <div><strong>{money.format(item.total_kobo / 100)} delivered</strong>
              <p>{money.format(item.unit_kobo / 100)}/L + {money.format(item.delivery_kobo / 100)} delivery</p>
            </div>
          </article>)}
        </>}
      </div>
    </>}
  </section>;
}
