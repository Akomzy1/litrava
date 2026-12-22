"use client";
import { useState, useRef, useEffect, useCallback } from "react";
import type { components } from "../lib/api";
import "./subscription.css";

type S = components["schemas"];
type Query = <T>(
	path: string,
	body?: object,
	headers?: Record<string, string>,
) => Promise<T>;
type Event = S["SoftwareSimulation"];
const names = {
	business: "Business",
	enterprise: "Enterprise",
	enterprise_plus: "Enterprise Plus",
};
type Plan = keyof typeof names;
const wat = (t: string | number) =>
	`${new Date(t).toLocaleString("en-GB", {
		dateStyle: "full",
		timeStyle: "medium",
		timeZone: "Africa/Lagos",
	})} WAT`;
const amount = (v: number) =>
	`₦${(v / 100).toLocaleString("en-NG", { minimumFractionDigits: 2 })}`;
function download(name: string, content: string) {
	const href = URL.createObjectURL(
		new Blob([content], { type: "text/plain;charset=utf-8" }),
	);
	const link = document.createElement("a");
	link.href = href;
	link.download = `${name}.txt`;
	link.click();
	setTimeout(() => URL.revokeObjectURL(href), 5000);
}
export function Subscription({ query }: { query: Query }) {
	const [desk, set] = useState<S["SoftwareDesk"]>();
	const [busy, lock] = useState(false);
	const [status, tell] = useState("");
	const [plan, choose] = useState<Plan>("business");
	const [channel, setChannel] =
		useState<NonNullable<Event["channel"]>>("invoice");
	const [trial, tryPlan] = useState(false);
	const [date, changeDate] = useState("");
	const [sample, show] = useState(false);
	const [open, toggle] = useState(false);
	const [preview, review] = useState(false);
	const [output, result] = useState("");
	const trigger = useRef<HTMLButtonElement>(null);
	const top = useRef<HTMLHeadingElement>(null);
	const serial = useRef(0);
	const load = useCallback(async () => {
		const token = ++serial.current;
		try {
			const next = await query<S["SoftwareDesk"]>("subscriptions");
			if (token === serial.current) {
				set(next);
				if (!next.entitled) result("");
			}
		} catch {
			if (token === serial.current) {
				set(undefined);
				result("");
				tell("Plan unavailable. Check your site permission and connection.");
			}
		}
	}, [query]);
	useEffect(() => {
		if (!open) return;
		const refresh = () => {
			set(undefined);
			result("");
			void load();
		};
		void load();
		window.addEventListener("focus", refresh);
		window.addEventListener("online", refresh);
		return () => {
			serial.current++;
			window.removeEventListener("focus", refresh);
			window.removeEventListener("online", refresh);
		};
	}, [open, load]);
	useEffect(() => {
		if (!open || !desk?.end) return;
		const remaining = Date.parse(desk.end) - Date.parse(desk.now);
		const id = setTimeout(
			() => {
				set(undefined);
				result("");
				void load();
			},
			Math.max(0, Math.min(remaining, 2147483000)),
		);
		return () => clearTimeout(id);
	}, [open, desk, load]);
	useEffect(() => {
		if (preview) top.current?.focus();
	}, [preview]);
	function dismiss() {
		review(false);
		show(false);
		trigger.current?.focus();
	}
	async function post(
		body: Pick<Event, "action"> & Partial<Omit<Event, "confirmed">>,
		path = "subscriptions/simulate",
		version = desk?.version,
	) {
		if (!desk || busy || version === undefined) return;
		lock(true);
		tell("");
		result("");
		try {
			await query(
				path,
				{ ...body, confirmed: true },
				{ "If-Match": String(version), "Idempotency-Key": crypto.randomUUID() },
			);
			tell(
				body.action === "request"
					? "Request recorded for your administrator. No message sent."
					: "Recorded in simulation. No money moved.",
			);
			tryPlan(false);
			dismiss();
		} catch (e) {
			tell(e instanceof Error ? e.message : "Check your access and refresh.");
		} finally {
			await load();
			lock(false);
		}
	}
	async function read(id: string) {
		try {
			const r = await query<{
				invoices: number;
				unresolved_kobo: number;
				realised_kobo: number;
				opportunities: string;
				costs: string;
				basis: string;
			}>(`subscriptions/reports/${id}`);
			const body = [
				"Retained site review · Simulation",
				`${r.invoices} invoices`,
				`Verified corrections ${amount(r.realised_kobo)}`,
				`Unresolved ${amount(r.unresolved_kobo)}`,
				r.opportunities,
				r.costs,
				r.basis,
			].join("\n");
			result(body);
			download("Site-review", body);
		} catch {
			result("");
			tell("This report is outside your current access.");
		}
	}
	const isTrial = !!desk?.trials.includes(plan) && trial;
	const pilot = isTrial && plan === "enterprise_plus";
	const start = desk?.next_start ?? "";
	const end = pilot
		? Date.parse(`${date}:00+01:00`)
		: Date.parse(start) +
			(isTrial ? (desk?.trial_days[plan] ?? 0) : 30) * 86400000;
	const admin = desk?.admin;
	return (
		<section className="paper software">
			<details
				onToggle={(e) => {
					if (e.target === e.currentTarget) {
						toggle(e.currentTarget.open);
						if (!e.currentTarget.open) {
							set(undefined);
							review(false);
							result("");
						}
					}
				}}
			>
				<summary>
					Plans &amp; billing <span>Simulation</span>
				</summary>
				<p role="status">{status}</p>
				<button
					type="button"
					className="light"
					disabled={busy}
					onClick={() => void load()}
				>
					Refresh access
				</button>
				{desk && (
					<fieldset disabled={busy}>
						<div className="term">
							<span className="kicker">Buyer software · {desk.state}</span>
							<h3>{desk.plan}</h3>
							<p>{desk.message}</p>
							{desk.usage && <p>{desk.usage}</p>}
							<p>{desk.successor}</p>
							<p>Billing contact · {desk.contact}</p>
							{desk.reminders.map((m) => (
								<p key={m}>{m}</p>
							))}
						</div>
						<p>
							Keep your existing suppliers or discover new ones. Supplier
							participation and ordinary buying are free. Fuel invoices and
							credit terms remain separate.
						</p>
						<button type="button" ref={trigger} onClick={() => review(true)}>
							Invoice reconciliation
						</button>
						{preview && (
							<div className="upgrade">
								<h3 tabIndex={-1} ref={top}>
									Check invoices before you pay.
								</h3>
								<p>
									Match purchase orders to accepted deliveries and supplier
									invoices. Review differences and follow corrections through to
									resolution.
								</p>
								{!desk.allowed ? (
									<p>
										You need financial access to this site. A plan cannot change
										your record permissions.
									</p>
								) : desk.entitled ? (
									<>
										<p>
											Check site exceptions and save the result for later. Only
											closed, approved credit notes count as realised.
										</p>
										<button
											type="button"
											onClick={() =>
												post({
													action: "report",
													target: String(desk.plan_version),
												})
											}
										>
											Save site review
										</button>
										<button
											type="button"
											className="light"
											onClick={() =>
												post({
													action: "schedule",
													target: String(desk.plan_version),
												})
											}
										>
											Queue local review
										</button>
										{desk.jobs.map((id) => (
											<button
												type="button"
												key={id}
												onClick={() => post({ action: "release", target: id })}
											>
												Run queued review {id}
											</button>
										))}
									</>
								) : (
									<>
										<p>
											Included with Business, Enterprise and Enterprise Plus.{" "}
											{desk.end
												? "Ask your administrator to enable this seat and site."
												: ""}
										</p>
										<a
											href="http://127.0.0.1:4500/#pricing"
											target="_blank"
											rel="noreferrer"
										>
											Compare Plans
										</a>
										<button
											type="button"
											className="light"
											onClick={() => show(!sample)}
										>
											Preview with Sample Data
										</button>
										{sample && (
											<p>
												Fictional example · 600 L invoiced and 570 L received.
												Review the 30 L difference with the supplier. No
												correction has been approved.
											</p>
										)}
										{!admin && (
											<button
												type="button"
												onClick={() => post({ action: "request" })}
											>
												Request Upgrade from Administrator
											</button>
										)}
									</>
								)}
								<button type="button" className="light" onClick={dismiss}>
									{desk.end ? "Return to workspace" : "Continue Free"}
								</button>
							</div>
						)}
						{!!Object.keys(desk.reports).length && <h3>Retained reviews</h3>}
						{Object.entries(desk.reports).map(([id, label]) => (
							<button
								type="button"
								className="light"
								key={id}
								onClick={() => read(id)}
							>
								Download {label}
							</button>
						))}
						{output && <p className="snapshot">{output}</p>}
						{admin && (
							<>
								<details>
									<summary>
										{desk.end ? "Review renewal" : "Explore a plan"}
									</summary>
									<p>
										Fictional dates and approvals only. Live trials, sales and
										payments are Coming Soon.
									</p>
									<form
										key={start + plan + isTrial + channel}
										onSubmit={(e) => {
											e.preventDefault();
											void post({
												action: isTrial
													? pilot
														? "pilot"
														: "trial"
													: channel === "transfer"
														? "pending"
														: "paid",
												channel,
												plan,
												starts: start,
												ends: new Date(end).toISOString(),
											});
										}}
									>
										<label>
											Buyer plan
											<select
												value={plan}
												onChange={(e) => {
													choose(e.target.value as Plan);
													tryPlan(false);
												}}
											>
												{Object.entries(names).map(([key, name]) => (
													<option key={key} value={key}>
														{name}
													</option>
												))}
											</select>
										</label>
										<p>
											{plan === "business"
												? "3 sites · 10 users"
												: plan === "enterprise"
													? "15 sites · 50 users"
													: "DEMO-PLUS agreement · 25 sites · 80 users"}{" "}
											·{" "}
											{desk.end
												? "Existing enabled scope carries over."
												: "Starts with your seat and selected site."}
										</p>
										{desk.trials.includes(plan) && (
											<label className="tick">
												<input
													type="checkbox"
													checked={isTrial}
													onChange={(e) => tryPlan(e.target.checked)}
												/>
												{plan === "enterprise_plus"
													? "Simulate a fixed pilot"
													: "Simulate a " +
														desk.trial_days[plan] +
														"-day trial"}{" "}
												· No card or automatic conversion
											</label>
										)}
										{pilot && (
											<label>
												Fixed end in WAT
												<input
													type="datetime-local"
													required
													value={date}
													onChange={(e) => changeDate(e.target.value)}
												/>
											</label>
										)}
										{!isTrial && (
											<label>
												Simulation method
												<select
													value={channel}
													onChange={(e) =>
														setChannel(e.target.value as typeof channel)
													}
												>
													<option value="invoice">
														Approved purchase order and invoice
													</option>
													<option value="transfer">
														Transfer awaiting confirmation
													</option>
													<option value="card">
														Confirmed corporate card example
													</option>
													<option value="contract">Authorised contract</option>
												</select>
											</label>
										)}
										<p>
											Starts {wat(start)}
											<br />
											Ends{" "}
											{end > Date.parse(start)
												? wat(end)
												: "Choose a later end time"}
										</p>
										<label className="tick">
											<input type="checkbox" required />I reviewed the simulated
											service dates and limits. No automatic renewal.
										</label>
										<button type="submit" disabled={!(end > Date.parse(start))}>
											Confirm simulation
										</button>
									</form>
								</details>
								{desk.end && (
									<details>
										<summary>Manage current term</summary>
										<p>
											Use Finance &amp; reports to add authorised seats or
											sites. Ending a trial immediately removes trial access.
											Other cancellations preserve the agreed end. A confirmed
											successor stays separate.
										</p>
										<button
											type="button"
											className="light"
											onClick={() => post({ action: "cancel" })}
										>
											{desk.state === "trial"
												? "End simulated trial"
												: "Record cancellation at term end"}
										</button>
									</details>
								)}
								<details>
									<summary>Software billing history</summary>
									{!desk.history.length && (
										<p>No software invoices or terms.</p>
									)}
									{desk.history.map((h) => (
										<article key={h.id}>
											<h4>
												{h.label} · {h.state} · {h.reference}
											</h4>
											<p>
												{wat(h.start)} — {wat(h.end)}
											</p>
											<button
												type="button"
												className="light"
												onClick={() => download(h.reference, h.document)}
											>
												Download{" "}
												{["trial", "pilot", "legacy"].includes(h.channel)
													? "term record"
													: "software invoice"}
												{h.confirmed && ["transfer", "card"].includes(h.channel)
													? " and receipt"
													: ""}
											</button>
											{h.state === "pending" &&
												Date.parse(h.end) > Date.parse(desk.now) && (
													<button
														type="button"
														onClick={() =>
															post({ action: "confirm", target: h.id })
														}
													>
														Simulate confirmed settlement for {h.reference}
													</button>
												)}
										</article>
									))}
									<h4>Changes and requests</h4>
									{desk.activity.map((line) => (
										<p key={line}>{line}</p>
									))}
								</details>
							</>
						)}
					</fieldset>
				)}
			</details>
		</section>
	);
}
