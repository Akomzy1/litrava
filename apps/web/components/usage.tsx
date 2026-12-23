"use client";
import { useEffect, useRef, useState } from "react";
import type { components } from "../lib/api";
import "./usage.css";

type S = components["schemas"];
type Query = <T>(
	path: string,
	body?: object,
	headers?: Record<string, string>,
) => Promise<T>;
type Props = { query: Query; site: string };
type Draft = S["OperatingCommand"]["entry"];
const labels: Record<string, string> = {
	expected: "Expected closing · L",
	variance: "Stock variance · L",
	transfer_in: "Received transfer · L",
	transfer_out: "Sent transfer · L",
	litres_hour: "Litres / hour",
	kobo_kwh: "Fuel cost / kWh",
	cover_days: "Days to reserve",
	review_days: "Review in days",
	service_hours: "Hours to service",
	distance_km: "Distance · km",
	km_litre: "Kilometres / litre",
	litres_100km: "L / 100 km",
	kobo_km: "Fuel cost / km",
	invoiced: "Signed fuel invoices",
	issued: "Authorised issues · L",
	card_kobo: "Card statements",
	open_cases: "Open reviews",
};
function value(key: string, n: number | null) {
	if (n == null) return "Unknown";
	return key.includes("kobo") || key === "invoiced"
		? new Intl.NumberFormat("en-NG", {
				style: "currency",
				currency: "NGN",
			}).format(n / 100)
		: n.toLocaleString("en-NG");
}
function Stats({ items }: { items: Record<string, number | null> }) {
	return (
		<dl>
			{Object.entries(items).map(([k, n]) => (
				<div key={k}>
					<dt>{labels[k] ?? k}</dt>
					<dd>{value(k, n)}</dd>
				</div>
			))}
		</dl>
	);
}
const plant = {
	kind: "plant",
	reference: "DIP-01",
	owner: "OPS-01",
	tank: "TANK-A",
	generator: "GEN-A",
	opening: 1000,
	received: 600,
	issues: 300,
	closing: 1280,
	tolerance: 5,
	reserve: 500,
	lead: 2,
	fuel: 300,
	hours: 10,
	output: 1200,
	rate: 120000,
	limit: 25,
	meter: 1001,
	service: 1000,
	dip_verified: true,
	allocation_verified: true,
	output_verified: true,
	meter_reset: false,
} as const;
const card = {
	kind: "card",
	reference: "SW-01",
	owner: "FLEET-01",
	token: "DEMO-AB-1234",
	vehicle: "CAR-A",
	driver: "DR-01",
	shift: "DAY",
	station: "ST-A",
	when: "2026-11-03T10:00",
	quantity: 50,
	capacity: 60,
	spend: 6000000,
	ceiling: 7500000,
	start: 45200,
	end: 45650,
	receipt: "RC-01",
	proof: "LOG-01",
	full_interval: true,
	exception: "none",
} as const;
const transfer = {
	kind: "transfer",
	reference: "TR-01",
	owner: "OPS-01",
	destination: "",
	tank: "TANK-A",
	receiving: "TANK-B",
	amount: 100,
	dispatch: "OUT-01",
	acceptance: "IN-01",
} as const;
const fields: Record<string, string> = {
	reference: "Evidence reference",
	owner: "Review owner code",
	tank: "Tank code",
	generator: "Generator code",
	opening: "Opening stock (L)",
	received: "Accepted receipts (L)",
	issues: "Authorised issues (L)",
	closing: "Closing dip (L)",
	tolerance: "Dip tolerance (L)",
	reserve: "Reserve (L)",
	lead: "Delivery lead (days)",
	fuel: "Generator fuel (L)",
	hours: "Observed hours",
	output: "Metered output (kWh)",
	rate: "Inventory rate (kobo/L)",
	limit: "Normal upper limit (L/h)",
	meter: "Cumulative hours",
	service: "Service due at hour",
	dip_verified: "Stock readings verified",
	allocation_verified: "Generator allocation verified",
	output_verified: "Output meter covers this period",
	meter_reset: "Meter reset or outage",
	token: "Demo token (DEMO-AB-1234)",
	vehicle: "Vehicle code",
	driver: "Driver alias",
	shift: "Shift",
	station: "Station code",
	when: "Swipe time (WAT)",
	quantity: "Statement litres",
	capacity: "Tank capacity (L)",
	spend: "Statement spend (kobo)",
	ceiling: "Spend limit (kobo)",
	start: "Starting odometer (km)",
	end: "Ending odometer (km)",
	receipt: "Receipt reference",
	proof: "Independent evidence code",
	full_interval: "Complete, aligned full-tank interval",
	exception: "Exception",
	destination: "Receiving site",
	receiving: "Receiving tank",
	amount: "Transferred litres",
	dispatch: "Issue record",
	acceptance: "Acceptance record",
	direction: "Direction",
	reason: "Evidence category",
};
const optional = new Set([
	"opening",
	"received",
	"issues",
	"closing",
	"fuel",
	"hours",
	"output",
	"rate",
	"limit",
	"meter",
	"service",
	"start",
	"end",
	"receipt",
	"proof",
]);
function Editor({
	template,
	desk,
	save,
}: {
	template: Draft;
	desk: S["OperatingDesk"];
	save: (entry: Draft) => void;
}) {
	const [ok, set] = useState(false);
	const [demo, fill] = useState(false);
	const kind = template.kind;
	return (
		<form
			onSubmit={(e) => {
				e.preventDefault();
				if (!ok) return;
				const f = new FormData(e.currentTarget);
				const obj: Record<string, unknown> = { ...template };
				for (const [key, v] of Object.entries(template)) {
					if (["kind", "target", "step"].includes(key)) continue;
					const input = String(f.get(key) ?? "").trim();
					obj[key] =
						typeof v === "boolean"
							? f.has(key)
							: !input && optional.has(key)
								? null
								: typeof v === "number"
									? Number(input)
									: input;
				}
				set(false);
				save(obj as Draft);
			}}
		>
			<h3>
				{kind === "review"
					? `${template.step} · ${template.target}`
					: kind === "plant"
						? "Tank & generator"
						: kind === "transfer"
							? "Paired transfer"
							: "Existing fuel card"}
			</h3>
			<p>
				{kind === "plant"
					? "Use one tank and generator for this completed month. Enter confirmed transfers first. The forecast assumes steady daily issues."
					: kind === "transfer"
						? "Record a completed transfer only. Both sites receive one linked movement. No delivery will be arranged."
						: kind === "card"
							? "Use a demo token and aliases only. No real names, card numbers or PINs. An independent vehicle record must support a receipt."
							: "Record a separate review decision. Original readings and financial balances stay unchanged."}
			</p>
			{kind !== "review" && (
				<button
					type="button"
					className="light"
					onClick={() => {
						fill(!demo);
						set(false);
					}}
				>
					{demo ? "Clear example" : "Load fictional example"}
				</button>
			)}
			<p>Use uppercase codes. Leave optional measurements blank if unknown.</p>
			<div
				key={String(demo)}
				className="usage-fields"
				onChange={() => set(false)}
			>
				{Object.entries(template).map(([k, v]) => {
					if (["kind", "target", "step"].includes(k)) return null;
					if (typeof v === "boolean")
						return (
							<label key={k} className="usage-check">
								<input type="checkbox" name={k} defaultChecked={demo && v} />
								{fields[k]}
							</label>
						);
					if (k === "destination")
						return (
							<label key={k}>
								{fields[k]}
								<select required name={k}>
									<option value="">Choose site</option>
									{Object.entries(desk.destinations).map(([id, n]) => (
										<option key={id} value={id}>
											{n}
										</option>
									))}
								</select>
							</label>
						);
					if (k === "exception" || k === "reason")
						return (
							<label key={k}>
								{fields[k]}
								<select name={k} required>
									{(k === "exception"
										? ["none", "cash", "override", "reset"]
										: [
												"measurement",
												"timing",
												"missing record",
												"maintenance",
												"confirmed adjustment",
												"other evidence",
											]
									).map((s) => (
										<option key={s}>{s}</option>
									))}
								</select>
							</label>
						);
					return (
						<label key={k}>
							{fields[k]}
							{optional.has(k) ? " · optional" : ""}
							<input
								required={!optional.has(k)}
								type={
									typeof v === "number"
										? "number"
										: k === "when"
											? "datetime-local"
											: "text"
								}
								min={typeof v === "number" ? 0 : undefined}
								maxLength={24}
								name={k}
								defaultValue={demo ? String(v) : ""}
								autoComplete="off"
							/>
						</label>
					);
				})}
			</div>
			<label className="usage-check">
				<input
					type="checkbox"
					checked={ok}
					onChange={(e) => set(e.target.checked)}
				/>
				I reviewed this fictional entry and its source evidence.
			</label>
			<button type="submit" disabled={!ok}>
				{kind === "review" ? "Record decision" : "Record evidence"}
			</button>
		</form>
	);
}

function Board({ report }: { report: S["OperatingBoard"] }) {
	return (
		<>
			<h3>Board pack</h3>
			<p>
				Authorised sites only. An incomplete measure stays unknown. Card spend
				may overlap invoices. Never add them together.
			</p>
			{report.months.map((month, i) => (
				<article key={month}>
					<strong>
						{month} · {i === 0 ? "Selected month" : "Previous month"}
					</strong>
					<Stats items={report.totals[i]} />
					{report.records
						.filter((s) => s.month === month)
						.map((s) => (
							<details key={s.name + s.centre}>
								<summary>
									{s.name} · {s.centre}{" "}
									<span>
										· {s.quality.length ? "Check evidence" : "Recorded"}
									</span>
								</summary>
								<Stats
									items={{
										invoiced: s.invoiced,
										issued: s.issued,
										variance: s.variance,
										card_kobo: s.card_kobo,
										open_cases: s.open_cases,
									}}
								/>
								<p>{s.quality.join(" · ")}</p>
								<p>
									Operating revision {s.version} ·{" "}
									{s.sources.join(", ") || "No sources"} · Signed close{" "}
									{s.close_version ?? "unavailable"}
								</p>
							</details>
						))}
				</article>
			))}
		</>
	);
}

function Period({ query, month }: { query: Query; month: string }) {
	const route = `usage/${month}`;
	const [desk, set] = useState<S["OperatingDesk"]>();
	const [draft, edit] = useState<Draft>();
	const [report, board] = useState<S["OperatingBoard"]>();
	const [busy, lock] = useState(false);
	const [notice, tell] = useState("");
	const serial = useRef(0);
	const expiry = desk?.expires;
	useEffect(() => {
		const clear = () => {
			serial.current++;
			set(undefined);
			edit(undefined);
			board(undefined);
			lock(false);
			tell("Refresh to check current permissions.");
		};
		const timer = expiry
			? setTimeout(
					clear,
					Math.min(2147483000, Math.max(0, Date.parse(expiry) - Date.now())),
				)
			: undefined;
		window.addEventListener("offline", clear);
		window.addEventListener("online", clear);
		return () => {
			clearTimeout(timer);
			window.removeEventListener("offline", clear);
			window.removeEventListener("online", clear);
		};
	}, [expiry]);
	async function load(entry?: Draft, showBoard = false) {
		if (busy) return;
		const id = ++serial.current;
		lock(true);
		tell("");
		board(undefined);
		try {
			if (entry && desk)
				await query(
					route,
					{ confirmed: true, term: desk.term, entry },
					{
						"If-Match": String(desk.revision),
						"Idempotency-Key": crypto.randomUUID(),
					},
				);
			const next = await query<S["OperatingDesk"]>(route);
			const pack = showBoard
				? await query<S["OperatingBoard"]>(`${route}/board`)
				: undefined;
			if (id !== serial.current) return;
			set(next);
			edit(undefined);
			board(pack);
			if (entry) tell("Recorded in the local simulation.");
		} catch (e) {
			if (id !== serial.current) return;
			tell(e instanceof Error ? e.message : "Check your connection.");
			if ((e as { status?: number })?.status !== 422) {
				set(undefined);
				edit(undefined);
			}
		} finally {
			if (id === serial.current) lock(false);
		}
	}
	const count = desk?.items.filter((i) =>
		["open", "appealed", "escalated"].includes(i.state),
	).length;
	return (
		<fieldset disabled={busy}>
			<button type="button" onClick={() => load()}>
				Review operations
			</button>
			<button
				type="button"
				className="light"
				onClick={() => load(undefined, true)}
			>
				Open board pack
			</button>
			<p role="status">{busy ? "Checking records…" : notice}</p>
			{desk &&
				(report ? (
					<Board report={report} />
				) : (
					<>
						<div className="term">
							<span className="kicker">
								{month} · Local simulation · v{desk.revision}
							</span>
							<h3>
								{count} open {count === 1 ? "review" : "reviews"}
							</h3>
							<p>
								{desk.items.length}{" "}
								{desk.items.length === 1 ? "record" : "records"} · A discrepancy
								calls for investigation. It does not establish theft, leakage or
								a financial loss.
							</p>
						</div>
						<button type="button" onClick={() => edit(plant)}>
							Tank &amp; generator
						</button>
						<button
							type="button"
							className="light"
							onClick={() => edit(transfer)}
						>
							Paired transfer
						</button>
						<button
							type="button"
							className="light"
							onClick={() => edit({ ...card, when: `${month}-03T10:00` })}
						>
							Existing card
						</button>
						{draft && draft.kind !== "review" && (
							<div className="upgrade">
								{draft.kind === "transfer" &&
								!Object.keys(desk.destinations).length ? (
									<p>
										No eligible second site. Confirm permissions and enabled
										locations.
									</p>
								) : (
									<Editor
										key={draft.kind}
										template={draft}
										desk={desk}
										save={load}
									/>
								)}
								<button
									type="button"
									className="light"
									onClick={() => edit(undefined)}
								>
									Discard entry
								</button>
							</div>
						)}
						{[...desk.items].reverse().map((item) => (
							<article key={item.reference}>
								<span className="kicker">
									{item.kind} · {item.state}
								</span>
								<h3>{item.reference}</h3>
								<p>
									{item.at.replace(/\.\d+ WAT$/, " WAT")} · Owner {item.owner} ·
									v{item.revision}
								</p>
								{item.result.flags.length > 0 && (
									<ul>
										{item.result.flags.map((f) => (
											<li key={f}>{f}</li>
										))}
									</ul>
								)}
								<Stats items={item.result.metrics} />
								{item.result.notes.map((n) => (
									<p key={n}>{n}</p>
								))}
								<details>
									<summary>Source evidence · {item.reference}</summary>
									<dl>
										{Object.entries(item.source).map(([k, v]) => (
											<div key={k}>
												<dt>{fields[k] ?? k}</dt>
												<dd>{v}</dd>
											</div>
										))}
									</dl>
								</details>
								{item.decisions.map((d) => (
									<p key={d}>{d}</p>
								))}
								{item.steps.map((step) => (
									<button
										className="light"
										type="button"
										key={step}
										onClick={() =>
											edit({
												kind: "review",
												step: step as "appeal" | "resolve" | "escalate",
												reference: "",
												owner: "",
												target: item.reference,
												reason: "measurement",
											})
										}
									>
										{step} · {item.reference}
									</button>
								))}
								{draft?.kind === "review" &&
									draft.target === item.reference && (
										<div className="upgrade">
											<Editor
												key={draft.step}
												template={draft}
												desk={desk}
												save={load}
											/>
											<button
												className="light"
												type="button"
												onClick={() => edit(undefined)}
											>
												Cancel review
											</button>
										</div>
									)}
							</article>
						))}
					</>
				))}
		</fieldset>
	);
}
export function Usage({ site, query }: Props) {
	const [open, expand] = useState(false);
	const [month, change] = useState("2026-11");
	return (
		<section className="paper software usage">
			<details onToggle={(e) => expand(e.currentTarget.open)}>
				<summary>
					Operating controls <span>· {site}</span>
				</summary>
				{open && (
					<>
						<p>
							Reconcile diesel stock, generator performance and existing
							fuel-card evidence. Historical simulation only.
						</p>
						<label>
							Operating month
							<input
								type="month"
								value={month}
								onChange={(e) => change(e.target.value)}
							/>
						</label>
						{/^20\d\d-\d\d$/.test(month) && (
							<Period key={month} month={month} query={query} />
						)}
					</>
				)}
			</details>
		</section>
	);
}
