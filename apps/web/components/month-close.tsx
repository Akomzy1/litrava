"use client";
import { useEffect, useRef, useState } from "react";
import type { components } from "../lib/api";
import "./month-close.css";

type Schema = components["schemas"];
type View = Schema["PeriodView"];
type Action = Schema["CloseDecision"]["action"];
type Query = <T>(
	path: string,
	body?: object,
	headers?: Record<string, string>,
) => Promise<T>;
const columns =
	"vendor,terms,po,award,ordered_l,rate_kobo,po_freight,po_tax,receipt,accepted_l,invoice,billed_l,billed_rate,freight,tax,due,payment,paid_kobo,credit,credit_kobo";
function example(month: string) {
	return (
		columns +
		"\nPALM,NET30,PO-101," +
		month +
		"-02,1000,120000,0,0,GR-01,800,INV-88,1000,120000,0,0," +
		month +
		"-22,PAY-19,96000000,CN-08,24000000"
	);
}
function money(value: number | null | undefined) {
	return value == null
		? "Unavailable"
		: new Intl.NumberFormat("en-NG", {
				style: "currency",
				currency: "NGN",
				minimumFractionDigits: 2,
			}).format(value / 100);
}
function Totals({ data }: { data: View["totals"] }) {
	const values: [string, number][] = [
		["Orders", data.reserved],
		["Invoiced", data.billed],
		["Confirmed payments", data.paid],
		["Applied credits", data.credited],
		["Outstanding", data.outstanding],
		["Under review", data.disputed],
		["Collectible", data.collectible],
		["Overdue", data.overdue],
	];
	return (
		<>
			<dl className="close-grid">
				{values.map(([name, value]) => (
					<div key={name}>
						<dt>{name}</dt>
						<dd>{money(value)}</dd>
					</div>
				))}
			</dl>
			<p>
				{data.compared} of {data.matches.length} lines with comparable prices.
				Credits and price differences count separately only on different lines.
			</p>
			{data.matches.map((item) => (
				<article key={item.source}>
					<strong>{item.source}</strong>
					<p>{item.evidence}</p>
					<p>
						Approved {money(item.ordered)} · Accepted {money(item.accepted)} ·
						Invoiced {money(item.billed)}
					</p>
					<p>
						Under review {money(item.disputed)} · Collectible{" "}
						{money(item.collectible)} · Age at month end {item.ageing}
					</p>
					<p>
						{item.explanation} · {money(item.benefit)}
					</p>
				</article>
			))}
		</>
	);
}
function Field({
	name,
	label,
	value = "",
	type = "text",
	optional = false,
}: {
	name: string;
	label: string;
	value?: string;
	type?: string;
	optional?: boolean;
}) {
	return (
		<label>
			{label}
			<input
				name={name}
				type={type}
				required={!optional}
				defaultValue={value}
				min={type === "number" ? 0 : undefined}
				step={type === "number" ? 1 : undefined}
				autoComplete="off"
			/>
		</label>
	);
}
export function MonthClose({ query, site }: { query: Query; site: string }) {
	const [month, choose] = useState("2026-11");
	const [opened, open] = useState(false);
	return (
		<section className="paper software monthly">
			<details
				onToggle={(e) => {
					if (e.currentTarget === e.target) open(e.currentTarget.open);
				}}
			>
				<summary>
					Monthly close <span>Enterprise · Simulation</span>
				</summary>
				{opened && (
					<>
						<p>
							Review existing diesel purchases at {site}. No supplier contact,
							purchase or payment. Use fictional records only.
						</p>
						<label>
							Statement period
							<input
								type="month"
								min="2000-01"
								max="2099-12"
								value={month}
								onChange={(e) => choose(e.target.value)}
							/>
						</label>
						{month && <CloseDesk key={month} month={month} query={query} />}
					</>
				)}
			</details>
		</section>
	);
}
function CloseDesk({ query, month }: { query: Query; month: string }) {
	const [desk, set] = useState<View>();
	const [note, tell] = useState("");
	const [busy, lock] = useState(false);
	const [data, edit] = useState("");
	const [preview, show] = useState<Schema["ClosePreview"]>();
	const [action, select] = useState<Action>();
	const [known, allocate] = useState(false);
	const route = `enterprise/${month}`;
	const serial = useRef(0);
	const revision = desk?.revision;
	useEffect(() => {
		const clear = () => {
			serial.current++;
			set(undefined);
			edit("");
			show(undefined);
			select(undefined);
			lock(false);
			tell("Refresh to check your current site and access.");
		};
		const expiry = desk?.expires;
		const timer = expiry
			? setTimeout(
					clear,
					Math.min(2147483000, Math.max(0, Date.parse(expiry) - Date.now())),
				)
			: undefined;
		window.addEventListener("online", clear);
		return () => {
			clearTimeout(timer);
			window.removeEventListener("online", clear);
		};
	}, [desk?.expires]);
	async function run(fn: () => Promise<void>) {
		if (busy) return;
		const id = ++serial.current;
		lock(true);
		tell("");
		try {
			await fn();
		} catch (e) {
			if (id === serial.current) {
				show(undefined);
				tell(e instanceof Error ? e.message : "Check access and connection.");
			}
		} finally {
			if (id === serial.current) lock(false);
		}
	}
	async function load() {
		const id = serial.current;
		const next = await query<View>(route);
		if (id !== serial.current) return;
		set(next);
		show(undefined);
		select(undefined);
		edit("");
		allocate(false);
	}
	function replace(value: string) {
		edit(value);
		show(undefined);
		select(undefined);
		tell("");
	}
	async function evidence() {
		const pack = await query<unknown>(`${route}/evidence`);
		const link = document.createElement("a");
		const href = URL.createObjectURL(
			new Blob([JSON.stringify(pack, null, 2)], { type: "application/json" }),
		);
		link.href = href;
		link.download = `Simulated-close-${month}.json`;
		link.click();
		setTimeout(() => URL.revokeObjectURL(href), 5000);
	}
	function option(a: Action, label: string) {
		return (
			<button
				type="button"
				onClick={() => {
					select(a);
					tell("");
				}}
			>
				{label}
			</button>
		);
	}
	const stage = desk?.phase;
	const entry = stage === "open" && desk?.maker;
	const signed =
		stage === "closed" || stage === "archive" || stage === "reopening";
	return (
		<>
			<button
				type="button"
				className="light"
				disabled={busy}
				onClick={() =>
					run(async () => {
						set(undefined);
						await load();
					})
				}
			>
				Review month
			</button>
			<p role="status">{busy ? "Checking site access…" : note}</p>
			{desk && (
				<fieldset disabled={busy} key={revision}>
					<div className="term">
						<span className="kicker">
							{month} · {stage} · v{revision}
						</span>
						<h3>
							{signed ? "Net savings" : "Proposed benefit"} ·{" "}
							{money(signed ? desk.totals.net : desk.totals.proposed)}
						</h3>
						<p>
							Recognised {money(desk.totals.recognised)} · Budget{" "}
							{money(desk.budget)}
						</p>
						<p>{desk.details}</p>
					</div>
					{desk.totals.matches.length > 0 && <Totals data={desk.totals} />}
					{desk.offsets.map((x) => (
						<p key={x}>Offset · {x}</p>
					))}
					{desk.costs ? (
						<p>
							Software {money(desk.costs[0])} · Setup allocation{" "}
							{money(desk.costs[1])} · Operations {money(desk.costs[2])}
						</p>
					) : (
						<p>
							Net unavailable until all three costs are supplied and a reviewer
							signs.
						</p>
					)}
					{desk.activity.length > 0 && (
						<details>
							<summary>Review history</summary>
							{desk.activity.map((x) => (
								<p key={x}>{x}</p>
							))}
							<p>Statement digest · {desk.digest}</p>
						</details>
					)}
					{desk.retained && (
						<button
							type="button"
							className="light"
							onClick={() => run(evidence)}
						>
							Download signed history
						</button>
					)}
					{stage === "new" && option("prepare", "Propose site budget")}
					{stage === "budget" &&
						!desk.maker &&
						option("approve", "Approve site budget")}
					{(stage === "budget" ||
						stage === "review" ||
						stage === "reopening") &&
						desk.maker && (
							<p>Waiting for an independent finance reviewer at this site.</p>
						)}
					{stage === "review" && !desk.maker && (
						<>
							{option("sign", "Sign monthly close")}
							{option("return", "Return for review")}
						</>
					)}
					{stage === "reopening" && !desk.maker && (
						<>
							{option("authorise", "Approve reopening")}
							{option("return", "Keep closed")}
						</>
					)}
					{stage === "closed" &&
						desk.maker &&
						option("reopen", "Request reopening")}
					{stage === "open" && !desk.maker && (
						<p>Waiting for the preparer to submit the statement.</p>
					)}
					{entry && (
						<>
							<h3>Private diesel records</h3>
							<p>
								One complete order per row. Load a values-only XLSX workbook,
								paste from Excel or load UTF-8 CSV. Use whole litres and integer
								kobo, including tax and freight. Include only independently
								accepted receipts, confirmed allocations and applied credits.
								Use a dash for absent payment or credit references.
							</p>
							<button
								className="light"
								type="button"
								onClick={() => replace(example(month))}
							>
								Use fictional example
							</button>
							<a href="/diesel-history.xlsx" download>
								Download November 2026 Excel template
							</a>
							<label>
								Load CSV, TSV or XLSX
								<input
									type="file"
									accept=".csv,.tsv,.xlsx"
									onChange={(e) => {
										const f = e.currentTarget.files?.[0];
										replace("");
										if (f)
											void run(async () => {
												if (/\.xlsx$/i.test(f.name)) {
													if (f.size > 131072)
														throw Error("Choose an XLSX file under 128 KiB.");
													const bytes = new Uint8Array(await f.arrayBuffer());
													let raw = "";
													for (const byte of bytes)
														raw += String.fromCharCode(byte);
													const mapped = await query<Schema["ExcelReview"]>(
														"portfolio/workbook",
														{
															month,
															term: desk.term,
															content: btoa(raw),
														},
													);
													replace(mapped.data);
													show(mapped.preview);
													tell(
														"Workbook checked. Review the mapped rows and totals before importing.",
													);
													return;
												}
												if (f.size > 1350)
													throw Error(
														"Use a smaller batch of up to five rows.",
													);
												replace(await f.text());
											});
									}}
								/>
							</label>
							<label>
								Order records
								<textarea
									rows={6}
									value={data}
									maxLength={1350}
									onChange={(e) => replace(e.target.value)}
								/>
							</label>
							<button
								type="button"
								className="light"
								disabled={!data}
								onClick={() =>
									run(async () => {
										show(
											await query<Schema["ClosePreview"]>(`${route}/preview`, {
												data,
												term: desk.term,
											}),
										);
									})
								}
							>
								Preview import
							</button>
							{preview && (
								<div className="upgrade">
									<h3>After import</h3>
									<Totals data={preview.totals} />
									{option("import", "Import reviewed rows")}
								</div>
							)}
							{option("reverse", "Offset an earlier benefit")}
							{(desk.totals.matches.length > 0 || desk.offsets.length > 0) &&
								option("submit", "Prepare statement")}
						</>
					)}
					{action && (
						<form
							className="upgrade"
							key={action}
							onSubmit={(e) => {
								e.preventDefault();
								const f = new FormData(e.currentTarget);
								const value = (key: string) => String(f.get(key) ?? "");
								const body: Partial<Schema["CloseDecision"]> = {
									action,
									term: desk.term,
									confirmed: true,
									reference: value("reference"),
									digest: desk.digest,
								};
								if (action === "prepare")
									Object.assign(body, {
										budget: Number(value("budget")),
										baseline: Number(value("baseline")),
										terms: value("terms"),
										frozen: value("frozen"),
									});
								if (action === "submit")
									Object.assign(body, {
										costs:
											known && !desk.costs
												? ["software", "setup", "operations"].map((k) =>
														Number(value(k)),
													)
												: null,
										owner: value("owner"),
										due: value("due"),
									});
								if (action === "reverse")
									Object.assign(body, {
										source: value("source"),
										amount: Number(value("amount")),
									});
								if (action === "import")
									Object.assign(body, { data, digest: preview?.digest });
								void run(async () => {
									await query(route, body, {
										"If-Match": String(desk.revision),
										"Idempotency-Key": crypto.randomUUID(),
									});
									await load();
									tell("Recorded in the private simulation.");
								});
							}}
						>
							<h3>Confirm · {action}</h3>
							{action === "prepare" && (
								<>
									<Field
										name="budget"
										label="Site budget in kobo"
										type="number"
										value="120000000"
									/>
									<p>
										Optional frozen benchmark for comparable Lagos diesel
										purchases. Confirm the same site, grade, terms, supplier
										eligibility, tax and freight basis. Leave blank without
										pre-award evidence.
									</p>
									<Field
										name="baseline"
										label="Benchmark kobo per litre"
										type="number"
										optional
									/>
									<Field name="terms" label="Terms reference" optional />
									<Field
										name="frozen"
										label="Benchmark approval date"
										type="date"
										optional
									/>
								</>
							)}
							{action === "submit" && (
								<>
									{desk.costs ? (
										<p>
											Review the documented costs above. They will be included
											once.
										</p>
									) : (
										<label className="tick">
											<input
												type="checkbox"
												checked={known}
												onChange={(e) => allocate(e.target.checked)}
											/>
											All attributable costs are documented
										</label>
									)}
									{known && !desk.costs && (
										<>
											<Field
												name="software"
												label="Software cost in kobo"
												type="number"
											/>
											<Field
												name="setup"
												label="Setup allocation in kobo"
												type="number"
											/>
											<Field
												name="operations"
												label="Operating cost in kobo"
												type="number"
											/>
										</>
									)}
									{desk.totals.outstanding > 0 && (
										<>
											<Field name="owner" label="Carry-forward owner code" />
											<Field name="due" label="Follow-up date" type="date" />
										</>
									)}
								</>
							)}
							{action === "reverse" && (
								<>
									<Field
										name="source"
										label="Original month/vendor/invoice e.g. 2026-11/PALM/INV-88"
									/>
									<Field
										name="amount"
										label="Amount to reverse in kobo"
										type="number"
									/>
								</>
							)}
							<Field
								name="reference"
								label="Evidence or reason code e.g. DOC-01"
							/>
							<label className="tick">
								<input required type="checkbox" />I reviewed this version and
								the supporting records. This is an internal simulation.
							</label>
							<button type="submit">Confirm decision</button>
							<button
								type="button"
								className="light"
								onClick={() => select(undefined)}
							>
								Cancel
							</button>
						</form>
					)}
					{stage !== "archive" && <p>Ask Litrava · “Explain close {month}”</p>}
				</fieldset>
			)}
		</>
	);
}
