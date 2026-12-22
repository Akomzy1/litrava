"use client";
import { useEffect, useRef, useState } from "react";
import type { components } from "../lib/api";
import "./portfolio.css";

type S = components["schemas"];
type Query = <T>(
	path: string,
	body?: object,
	headers?: Record<string, string>,
) => Promise<T>;
type Props = { query: Query; admin: boolean; viewer: boolean; site: string };
const ngn = new Intl.NumberFormat("en-NG", {
	style: "currency",
	currency: "NGN",
});
const money = (v: number | null | undefined) =>
	v == null ? "Unavailable" : ngn.format(v / 100);
const until = (date: string) =>
	`${new Date(date).toLocaleString("en-GB", { timeZone: "Africa/Lagos" })} WAT`;
const headers = (version: number) => ({
	"If-Match": String(version),
	"Idempotency-Key": crypto.randomUUID(),
});

export function Portfolio(props: Props) {
	const [open, toggle] = useState(false);
	return (
		<section className="paper software portfolio">
			<details onToggle={(e) => toggle(e.currentTarget.open)}>
				<summary>
					{props.viewer ? "Audit room" : "Enterprise controls"}{" "}
					<span>· {props.site}</span>
				</summary>
				{open && <Tools {...props} />}
			</details>
		</section>
	);
}

function Tools({ admin, viewer, query }: Props) {
	const [view, choose] = useState(viewer ? "Audit room" : "Site summary");
	const [month, edit] = useState("2026-11");
	const [generation, reset] = useState(0);
	useEffect(() => {
		function clear() {
			reset((n) => n + 1);
		}
		window.addEventListener("offline", clear);
		window.addEventListener("online", clear);
		return () => {
			window.removeEventListener("offline", clear);
			window.removeEventListener("online", clear);
		};
	}, []);
	return (
		<>
			<p className="kicker">Enterprise · Local simulation</p>
			{admin &&
				!viewer &&
				[
					"Site summary",
					"Shared costs & deliveries",
					"Bulk invitations",
					"Auditor access",
				].map((tab) => (
					<button
						key={tab}
						className={tab === view ? "" : "light"}
						type="button"
						aria-pressed={tab === view}
						onClick={() => choose(tab)}
					>
						{tab}
					</button>
				))}
			{!viewer && view !== "Bulk invitations" && (
				<label>
					Reporting month
					<input
						type="month"
						required
						value={month}
						onChange={(e) => edit(e.target.value)}
					/>
				</label>
			)}
			<div key={view + month + generation}>
				{viewer ? (
					<Reader query={query} />
				) : view === "Bulk invitations" ? (
					<Invites query={query} />
				) : !/^\d{4}-\d{2}$/.test(month) ? (
					<p>Choose a month.</p>
				) : view === "Shared costs & deliveries" ? (
					<Allocations query={query} month={month} />
				) : view === "Auditor access" ? (
					<Access query={query} month={month} />
				) : (
					<Summary query={query} month={month} />
				)}
			</div>
		</>
	);
}

function useDesk<T>(query: Query, route: string) {
	const [data, set] = useState<T>();
	const [busy, lock] = useState(false);
	const [note, tell] = useState("");
	const active = useRef(0);
	function clear() {
		active.current++;
		set(undefined);
		lock(false);
		tell("Refresh to check your current access.");
	}
	async function run(fn: () => Promise<void>) {
		if (busy) return;
		const id = ++active.current;
		lock(true);
		tell("");
		try {
			await fn();
		} catch (error) {
			if (active.current === id) {
				set(undefined);
				tell(
					error instanceof Error
						? error.message
						: "Check your access and connection.",
				);
			}
		} finally {
			if (active.current === id) lock(false);
		}
	}
	async function refresh(message = "") {
		const id = active.current;
		set(undefined);
		const result = await query<T>(route);
		if (active.current === id) {
			set(result);
			tell(message);
		}
	}
	const notice = <p role="status">{busy ? "Checking…" : note}</p>;
	return { data, run, refresh, busy, notice, clear };
}

function useExpiry(expires: string | undefined, clear: () => void) {
	const reset = useRef(clear);
	useEffect(() => {
		reset.current = clear;
	}, [clear]);
	useEffect(() => {
		if (!expires) return;
		const timer = setTimeout(
			() => reset.current(),
			Math.min(2147483000, Math.max(0, Date.parse(expires) - Date.now())),
		);
		return () => clearTimeout(timer);
	}, [expires]);
}
const metrics = {
	billed: "Invoiced",
	paid: "Paid",
	credited: "Credits",
	outstanding: "Outstanding",
	disputed: "Disputed",
	collectible: "Collectible",
	overdue: "Overdue",
	recognised: "Realised",
	costs: "Allocated costs",
	net: "Net result",
};
function Figures({ amount }: { amount: Record<string, number | null> }) {
	return (
		<dl>
			{Object.entries(metrics).map(([key, title]) => (
				<div key={key}>
					<dt>{title}</dt>
					<dd>{money(amount[key])}</dd>
				</div>
			))}
		</dl>
	);
}
function Summary({ query, month }: { query: Query; month: string }) {
	const { data, run, refresh, busy, notice, clear } = useDesk<S["Rollup"]>(
		query,
		`portfolio/summary/${month}`,
	);
	useExpiry(data?.expires, clear);
	return (
		<>
			<p>
				Combine signed statements across your authorised sites and cost centres.
				Open or reopened months contribute nothing to the subtotal.
			</p>
			<button
				type="button"
				disabled={busy}
				onClick={() => run(() => refresh())}
			>
				Review sites
			</button>
			{notice}
			{data && (
				<>
					<div className="term">
						<span className="kicker">
							{data.complete
								? "All visible sites signed"
								: "Partial · Signed sites only"}
						</span>
						<h3>{money(data.totals.recognised)} realised</h3>
						<p>
							{data.sites.filter((x) => x.phase === "closed").length} of{" "}
							{data.sites.length} signed · {month}
						</p>
					</div>
					{Object.keys(data.totals).length > 0 && (
						<Figures amount={data.totals} />
					)}
					{data.totals.net == null && (
						<p>
							Net requires signed statements and documented costs for every
							visible site.
						</p>
					)}
					{data.sites.map((x) => (
						<article key={`${x.name}/${x.centre}`}>
							<strong>
								{x.name} · {x.centre}
							</strong>
							<p>
								{x.phase} · Revision {x.revision}
							</p>
							{x.phase === "closed" && <Figures amount={x.amount} />}
						</article>
					))}
				</>
			)}
		</>
	);
}

function Rows({
	rows,
	toggle,
	chosen,
}: {
	rows: S["InviteCandidate"][];
	toggle?: (id: number) => void;
	chosen?: number[];
}) {
	const counts = new Map<string, number>();
	for (const x of rows) counts.set(x.outcome, (counts.get(x.outcome) ?? 0) + 1);
	return (
		<>
			<p>
				{Array.from(counts, ([label, total]) => `${label} ${total}`).join(
					" · ",
				)}
			</p>
			<ol className="invite-list">
				{rows.map((row) => (
					<li key={row.number}>
						{toggle && row.outcome === "Eligible" ? (
							<label>
								<input
									type="checkbox"
									checked={chosen?.includes(row.number) ?? false}
									onChange={() => toggle(row.number)}
								/>
								{row.contact}
							</label>
						) : (
							<span>{row.contact || "Invalid row"}</span>
						)}
						<small>{row.outcome}</small>
					</li>
				))}
			</ol>
		</>
	);
}

function Invites({ query }: { query: Query }) {
	const route = "portfolio/invitations";
	const { data, run, refresh, busy, notice, clear } = useDesk<S["BatchDesk"]>(
		query,
		route,
	);
	const [input, set] = useState("");
	const [check, review] = useState<S["Screening"]>();
	const [ids, select] = useState<number[]>([]);
	const [ok, confirm] = useState(false);
	function change(next: string) {
		set(next);
		review(undefined);
		update([]);
	}
	function update(next: number[]) {
		select(next);
		confirm(false);
	}
	useExpiry(data?.expires, () => {
		change("");
		clear();
	});
	const contacts = input
		.trim()
		.split(/\r?\n/)
		.map((x) => x.trim());
	const eligible =
		check?.rows.filter((x) => x.outcome === "Eligible").map((x) => x.number) ??
		[];
	return (
		<fieldset disabled={busy}>
			<p>
				Invite existing suppliers privately. Use fictional directory codes only,
				one per line. No real contacts or messages.
			</p>
			<button
				type="button"
				onClick={() =>
					run(async () => {
						change("");
						await refresh();
					})
				}
			>
				Review invitation desk
			</button>
			{notice}
			{data && (
				<>
					{data.latest && (
						<details>
							<summary>Last batch · {data.latest}</summary>
							<Rows rows={data.outcomes} />
						</details>
					)}
					<button
						type="button"
						className="light"
						onClick={() => change(data.example.join("\n"))}
					>
						Try 200 examples
					</button>
					<label>
						Supplier codes
						<textarea
							rows={5}
							maxLength={10000}
							placeholder="DEMO-0001"
							value={input}
							onChange={(e) => change(e.target.value)}
						/>
					</label>
					<button
						type="button"
						disabled={!input.trim() || contacts.length > 200}
						onClick={() =>
							run(async () => {
								change(input);
								review(
									await query<S["Screening"]>(`${route}/preview`, {
										term: data.term,
										contacts,
									}),
								);
							})
						}
					>
						Check recipients
					</button>
					<button type="button" className="light" onClick={() => change("")}>
						Discard list
					</button>
					{contacts.length > 200 && <p>Use up to 200 rows per batch.</p>}
					{check && (
						<>
							<div className="upgrade">
								<strong>Private invitation · Valid for 7 days</strong>
								<p>{data.message}</p>
							</div>
							<button
								type="button"
								className="light"
								onClick={() => update(eligible)}
							>
								Select all eligible
							</button>
							<button
								type="button"
								className="light"
								onClick={() => update([])}
							>
								Clear selection
							</button>
							<Rows
								rows={check.rows}
								chosen={ids}
								toggle={(n) =>
									update(
										ids.includes(n) ? ids.filter((i) => i !== n) : [...ids, n],
									)
								}
							/>
							<label>
								<input
									type="checkbox"
									checked={ok}
									onChange={(e) => confirm(e.target.checked)}
								/>
								I reviewed the message and selected recipients. No relationship
								is created.
							</label>
							<button
								type="button"
								disabled={!ok || !ids.length}
								onClick={() =>
									run(async () => {
										await query(
											route,
											{
												contacts,
												selected: ids,
												confirmed: true,
												digest: check.digest,
												term: data.term,
											},
											headers(data.version),
										);
										change("");
										await refresh(
											`Queued locally · ${ids.length} invitations. No messages sent.`,
										);
									})
								}
							>
								Queue {ids.length} invitations
							</button>
						</>
					)}
				</>
			)}
		</fieldset>
	);
}

function Access({ query, month }: { query: Query; month: string }) {
	const route = `portfolio/grants/${month}`;
	const { data, run, refresh, busy, notice } = useDesk<S["GrantDesk"]>(
		query,
		route,
	);
	const [doc, pick] = useState("");
	const [member, assign] = useState("");
	const [hours, duration] = useState("24");
	const [ok, confirm] = useState(false);
	function reset() {
		pick("");
		assign("");
		confirm(false);
	}
	return (
		<fieldset disabled={busy}>
			<p>
				Share one signed invoice with a named site recipient. Access ends on
				expiry, revocation, loss of permissions or a change to the signed
				version.
			</p>
			<button
				type="button"
				onClick={() =>
					run(async () => {
						reset();
						await refresh();
					})
				}
			>
				Review access
			</button>
			{notice}
			{data && (
				<>
					{!data.term ? (
						<p>Active Enterprise access is required for new grants.</p>
					) : !data.documents.length ? (
						<p>Sign this month before sharing a document.</p>
					) : !Object.keys(data.viewers).length ? (
						<p>Enable a site recipient in Finance &amp; reports first.</p>
					) : (
						<>
							<label>
								Signed document
								<select
									value={doc}
									onChange={(e) => {
										pick(e.target.value);
										confirm(false);
									}}
								>
									<option value="">Choose an invoice</option>
									{data.documents.map((d) => (
										<option key={d}>{d}</option>
									))}
								</select>
							</label>
							<label>
								Site reviewer
								<select
									value={member}
									onChange={(e) => {
										assign(e.target.value);
										confirm(false);
									}}
								>
									<option value="">Choose a recipient</option>
									{Object.entries(data.viewers).map(([id, name]) => (
										<option key={id} value={id}>
											{name}
										</option>
									))}
								</select>
							</label>
							<label>
								Hours of access (1–168)
								<input
									type="number"
									min="1"
									max="168"
									value={hours}
									onChange={(e) => {
										duration(e.target.value);
										confirm(false);
									}}
								/>
							</label>
							<p>
								Read only · Revision {data.revision} · Limited to the current
								subscription.
							</p>
							<label>
								<input
									type="checkbox"
									checked={ok}
									onChange={(e) => confirm(e.target.checked)}
								/>
								I authorise this reviewer to read the selected document.
							</label>
							<button
								type="button"
								disabled={
									!ok ||
									!member ||
									!doc ||
									!Number.isInteger(+hours) ||
									+hours < 1 ||
									+hours > 168
								}
								onClick={() =>
									run(async () => {
										await query(
											route,
											{
												term: data.term,
												member,
												document: doc,
												hours: +hours,
												revision: data.revision,
												confirmed: true,
											},
											headers(data.version),
										);
										reset();
										await refresh("Read-only access granted.");
									})
								}
							>
								Grant read-only access
							</button>
						</>
					)}
					{data.grants.map((g) => (
						<article key={g.identifier}>
							<strong>
								{g.document} · {g.label}
							</strong>
							<p>
								{g.state} · Revision {g.revision} · Until {until(g.expires)}
							</p>
							{g.state === "Active" && (
								<button
									className="light"
									type="button"
									onClick={() =>
										run(async () => {
											await query(
												`portfolio/grants/${g.identifier}/revoke`,
												{ confirmed: true },
												headers(0),
											);
											reset();
											await refresh("Access revoked.");
										})
									}
								>
									Revoke {g.document} · {g.label}
								</button>
							)}
						</article>
					))}
				</>
			)}
		</fieldset>
	);
}

function Reader({ query }: { query: Query }) {
	const { data, run, refresh, notice, busy, clear } = useDesk<S["AuditPass"][]>(
		query,
		"portfolio/room",
	);
	const [id, select] = useState("");
	const first = data?.map((g) => g.expires).sort()[0];
	useExpiry(first, clear);
	return (
		<>
			<p>
				Read only · Only signed documents shared with you at this site are
				shown.
			</p>
			<button
				type="button"
				disabled={busy}
				onClick={() =>
					run(async () => {
						select("");
						await refresh();
					})
				}
			>
				Check shared documents
			</button>
			{notice}
			{data?.length === 0 && <p>No documents shared.</p>}
			{data?.map((g) => (
				<article key={g.identifier}>
					<strong>
						{g.document} · {g.month} · Revision {g.revision}
					</strong>
					<p>Until {until(g.expires)}</p>
					<button
						type="button"
						onClick={() => select(id === g.identifier ? "" : g.identifier)}
					>
						{id === g.identifier ? "Close" : "Read"} {g.document}
					</button>
					{id === g.identifier && <DocumentView query={query} id={id} />}
				</article>
			))}
		</>
	);
}

function DocumentView({ id, query }: { id: string; query: Query }) {
	const [evidence, show] = useState<S["AuditEvidence"]>();
	const [message, tell] = useState("Checking access…");
	const request = useRef(query);
	useEffect(() => {
		request.current = query;
	}, [query]);
	useEffect(() => {
		let serial = 0;
		let timer: ReturnType<typeof setTimeout>;
		async function check() {
			const n = ++serial;
			clearTimeout(timer);
			if (document.hidden) {
				show(undefined);
				return;
			}
			try {
				const record = await request.current<S["AuditEvidence"]>(
					`portfolio/room/${id}`,
				);
				if (n !== serial) return;
				if (Date.parse(record.expires) <= Date.now()) throw Error();
				show(record);
				timer = setTimeout(check, 10000);
			} catch {
				if (n !== serial) return;
				show(undefined);
				tell("Access unavailable. Check shared documents again.");
			}
		}
		void check();
		document.addEventListener("visibilitychange", check);
		return () => {
			serial++;
			clearTimeout(timer);
			document.removeEventListener("visibilitychange", check);
		};
	}, [id]);
	if (!evidence) return <p role="status">{message}</p>;
	const f = evidence.figures;
	return (
		<div className="upgrade">
			<strong>Evidence · {evidence.evidence}</strong>
			<p>
				Ordered {money(f.ordered)} · Accepted {money(f.accepted)}
			</p>
			<dl>
				{(["billed", "outstanding", "disputed", "collectible"] as const).map(
					(key) => (
						<div key={key}>
							<dt>{metrics[key]}</dt>
							<dd>{money(f[key])}</dd>
						</div>
					),
				)}
			</dl>
		</div>
	);
}

function Allocations({ query, month }: { query: Query; month: string }) {
	const route = `allocations/${month}`;
	const { data, run, refresh, busy, notice, clear } = useDesk<
		S["AllocationDesk"]
	>(query, route);
	const [prepared, set] = useState<{
		body: S["AllocationBatch"];
		preview: S["AllocationReview"];
	}>();
	const [ok, confirm] = useState(false);
	const [delivery, order] = useState(true);
	const [shared, charge] = useState(true);
	const [sample, example] = useState(false);
	const [selected, choose] = useState<string[]>([]);
	function discard() {
		set(undefined);
		confirm(false);
	}
	function reset() {
		discard();
		choose([]);
		example(false);
	}
	useExpiry(data?.expires, () => {
		reset();
		clear();
	});
	const demo = `PALM,NET30,PO-42,${month}-02,1000,120000,0,0,MULTI,800,INV-42,1000,120000,0,0,${month}-22,PAY-42,96000000,CN-42,24000000`;
	return (
		<fieldset disabled={busy}>
			<p>
				Allocate shared costs or reconcile one order across two to five open
				sites. Prepare and independently approve each site budget first.
			</p>
			<button
				type="button"
				onClick={() =>
					run(async () => {
						reset();
						await refresh();
					})
				}
			>
				Load open sites
			</button>
			{notice}
			{data &&
				(Object.keys(data.sites).length < 2 ? (
					<p>
						At least two authorised sites must have open budgets prepared by you
						for this month.
					</p>
				) : (
					<>
						<button
							className="light"
							type="button"
							onClick={() => {
								discard();
								order(true);
								charge(true);
								example(!sample);
								choose(sample ? [] : Object.keys(data.sites).slice(0, 2));
							}}
						>
							{sample ? "Clear example" : "Try two fictional drops"}
						</button>
						<form
							key={String(sample)}
							onChange={discard}
							onSubmit={(e) => {
								e.preventDefault();
								const values = new FormData(e.currentTarget);
								const read = (k: string) => String(values.get(k) ?? "").trim();
								const body: S["AllocationBatch"] = {
									term: data.term,
									reference: read("reference"),
									costs: shared
										? ["software", "setup", "operations"].map((k) =>
												Number(read(k)),
											)
										: null,
									source: delivery ? read("source") : "",
									drops: selected.map((site) => ({
										site,
										weight: Number(read(`${site}weight`)),
										receipt: read(`${site}receipt`),
										ordered: Number(read(`${site}ordered`)),
										accepted: Number(read(`${site}accepted`)),
										billed: Number(read(`${site}billed`)),
									})),
								};
								discard();
								void run(async () =>
									set({
										body,
										preview: await query<S["AllocationReview"]>(
											`${route}/preview`,
											body,
										),
									}),
								);
							}}
						>
							<label>
								Unique batch reference
								<input
									name="reference"
									required
									maxLength={30}
									defaultValue={sample ? "ALLOC-42" : ""}
									placeholder="ALLOC-42"
								/>
							</label>
							<label>
								<input
									type="checkbox"
									checked={shared}
									onChange={(e) => charge(e.target.checked)}
								/>
								Allocate documented costs
							</label>
							{shared && (
								<>
									<p>
										Enter the full costs for these sites in kobo. Site weights
										determine each share. Use equal weights for an even split.
										Confirmation locks these costs for this month.
									</p>
									<div className="split-fields">
										{["Software", "Setup", "Operations"].map((k, i) => (
											<label key={k}>
												{k} (kobo)
												<input
													required
													type="number"
													min="0"
													max="10000000000000"
													name={k.toLowerCase()}
													defaultValue={sample ? [10000001, 0, 1000000][i] : ""}
												/>
											</label>
										))}
									</div>
								</>
							)}
							<label>
								<input
									type="checkbox"
									checked={delivery}
									onChange={(e) => order(e.target.checked)}
								/>
								Reconcile a multi-site order
							</label>
							{delivery && (
								<>
									<p>
										Paste one aggregate data row from the diesel template
										without its header. Use MULTI for the receipt. Enter the
										actual receipt at each site.
									</p>
									<a href="/diesel-history.xlsx" download>
										Download Excel template
									</a>
									<label>
										Order and invoice row
										<textarea
											rows={4}
											required
											name="source"
											maxLength={650}
											defaultValue={sample ? demo : ""}
										/>
									</label>
									<p>
										Freight and tax follow ordered litres. Credits follow
										evidenced differences and payments follow undisputed values.
										Check the proposed split against your records.
									</p>
								</>
							)}
							{Object.entries(data.sites).map(([id, name]) => (
								<article key={id}>
									<label>
										<input
											type="checkbox"
											checked={selected.includes(id)}
											disabled={!selected.includes(id) && selected.length >= 5}
											onChange={(e) =>
												choose(
													e.target.checked
														? [...selected, id]
														: selected.filter((x) => x !== id),
												)
											}
										/>
										{name}
									</label>
									{selected.includes(id) && (
										<div className="split-fields">
											{shared && (
												<label>
													Cost weight
													<input
														name={`${id}weight`}
														type="number"
														min="1"
														max="1000000"
														required
														defaultValue="1"
													/>
												</label>
											)}
											{!shared && (
												<input type="hidden" name={`${id}weight`} value="1" />
											)}
											{delivery && (
												<>
													<label>
														Receipt reference
														<input
															name={`${id}receipt`}
															required
															maxLength={30}
															defaultValue={
																sample
																	? `GR-42-${selected.indexOf(id) + 1}`
																	: ""
															}
														/>
													</label>
													{["Ordered", "Accepted", "Billed"].map((k) => (
														<label key={k}>
															{k} litres
															<input
																name={id + k.toLowerCase()}
																type="number"
																min={k === "Accepted" ? 0 : 1}
																max="1000000"
																required
																defaultValue={
																	sample ? (k === "Accepted" ? 400 : 500) : ""
																}
															/>
														</label>
													))}
												</>
											)}
										</div>
									)}
								</article>
							))}
							<button
								type="submit"
								disabled={selected.length < 2 || (!delivery && !shared)}
							>
								Preview allocation
							</button>
						</form>
						{prepared && (
							<div className="upgrade">
								<h3>Review each site</h3>
								{prepared.preview.shares.map((s, i) => (
									<article key={prepared.body.drops[i].site}>
										<strong>{s.name}</strong>
										{s.costs && (
											<p>
												Software {money(s.costs[0])} · Setup {money(s.costs[1])}{" "}
												· Operations {money(s.costs[2])}
											</p>
										)}
										{s.receipt && (
											<>
												<p>
													{s.receipt} · {s.accepted} L accepted
												</p>
												<p>
													Billed {money(s.billed)} · Paid {money(s.paid)} ·
													Credit {money(s.credit)}
												</p>
												<p>
													Disputed {money(s.disputed)} · Collectible{" "}
													{money(s.collectible)}
												</p>
											</>
										)}
									</article>
								))}
								<label>
									<input
										type="checkbox"
										checked={ok}
										onChange={(e) => confirm(e.target.checked)}
									/>
									I checked the site amounts and supporting records. Each site
									still requires independent sign-off.
								</label>
								<button
									type="button"
									disabled={!ok}
									onClick={() =>
										run(async () => {
											await query(
												route,
												{
													...prepared.body,
													confirmed: true,
													digest: prepared.preview.digest,
												},
												headers(prepared.preview.version),
											);
											reset();
											await refresh(
												"Allocation recorded. Refresh Monthly close at each site before submitting for review.",
											);
										})
									}
								>
									Record allocation
								</button>
							</div>
						)}
					</>
				))}
		</fieldset>
	);
}

export function CommercialActivity({ query }: { query: Query }) {
	const [result, set] = useState<S["CommercialReport"]>();
	const [error, tell] = useState("");
	const [busy, lock] = useState(false);
	return (
		<section className="paper software portfolio">
			<details
				onToggle={(e) => {
					if (!e.currentTarget.open) set(undefined);
				}}
			>
				<summary>
					Subscription activity <span>· Operations only</span>
				</summary>
				<p>
					Simulated buyer software terms. Enter optional monthly rates in kobo
					after discounts and before tax to model recurring revenue. Exclude
					installation, support projects and fuel.
				</p>
				<form
					onChange={() => set(undefined)}
					onSubmit={async (e) => {
						e.preventDefault();
						const data = new FormData(e.currentTarget);
						lock(true);
						tell("");
						set(undefined);
						try {
							set(
								await query<S["CommercialReport"]>(
									"operations/commercial",
									Object.fromEntries(
										Array.from(data.entries(), ([k, v]) => [k, Number(v)]),
									),
								),
							);
						} catch (err) {
							tell(err instanceof Error ? err.message : "Review access.");
						} finally {
							lock(false);
						}
					}}
				>
					<fieldset disabled={busy}>
						<div className="split-fields">
							{[
								["business", "Business"],
								["enterprise", "Enterprise"],
								["enterprise_plus", "Enterprise Plus"],
							].map(([key, label]) => (
								<label key={key}>
									{label} (kobo)
									<input
										type="number"
										name={key}
										min="0"
										max="1000000000000"
										defaultValue="0"
										required
									/>
								</label>
							))}
						</div>
						<button type="submit">Review subscriptions</button>
					</fieldset>
				</form>
				<p role="status">{busy ? "Checking…" : error}</p>
				{result && (
					<>
						<div className="term">
							<span className="kicker">Simulation · {result.as_of}</span>
							<h3>{money(result.booked_mrr)} booked MRR</h3>
							<p>
								Monthly scenario {money(result.scenario)} · No funds collected
							</p>
						</div>
						<p>
							90-day term churn ·{" "}
							{result.churn_percent == null
								? "No paid terms ended"
								: `${result.churn_percent}%`}
							.
						</p>
						<p>
							Churn counts paid terms ending without a confirmed, uninterrupted
							renewal. Trials, pilots and pending invoices contribute zero to
							the scenario.
						</p>
						{result.plans.map((p) => (
							<article key={p.name}>
								<strong>
									{p.name} · {money(p.scenario)} modelled
								</strong>
								<p>
									{p.active} active paid simulations · {p.trials} trials or
									pilots · {p.pending} pending
								</p>
								<p>
									{p.expiring} due in 30 days without renewal · {p.cancelling}{" "}
									cancellation requests
								</p>
								<p>
									Last 90 days · {p.ended} ended · {p.renewed} renewed ·{" "}
									{p.churned} lapsed
								</p>
							</article>
						))}
					</>
				)}
			</details>
		</section>
	);
}
