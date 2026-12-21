import { useState } from "react";
import type { components } from "../lib/api";
import { FollowUps } from "./follow-ups";
import type { Action } from "./register";
import "./operations.css";

type Overview = components["schemas"]["Overview"];
const wat = (date: string) =>
	`${new Date(date).toLocaleString("en-GB", {
		timeZone: "Africa/Lagos",
		dateStyle: "medium",
		timeStyle: "short",
	})} WAT`;

export function Operations({
	report,
	act,
	busy,
}: {
	report: Overview;
	act: Action;
	busy: boolean;
}) {
	const [selected, select] = useState("");
	const [creating, create] = useState(false);
	const zone = report.zones.find((z) => z.id === selected) ?? report.zones[0];
	const gaps = report.gaps.filter((g) => g.zone_id === zone?.id);
	const creatingArea = creating && zone?.can_create;
	const action = creatingArea
		? "create"
		: zone?.enabled
			? "suspend"
			: "activate";
	const count = report.zones.filter((z) => z.enabled).length;
	if (!zone) return <p role="status">No service zones assigned for review.</p>;
	return (
		<section className="paper ops-review" aria-label="Coverage operations">
			<span className="kicker">Diesel · Simulation only</span>
			<h2>Coverage operations</h2>
			<p>
				{wat(report.as_of)} · {count} of {report.zones.length} zones enabled for
				matching
			</p>
			<dl className="ops-queue">
				{Object.entries(report.queues).map(([label, value]) => (
					<div key={label}>
						<dt>{label}</dt>
						<dd>{value}</dd>
					</div>
				))}
			</dl>
			<div className="ops-score">
				<span>Full deliveries accepted on time · {report.days} days</span>
				<strong>
					{report.due
						? `${report.on_time} of ${report.due} due`
						: "Insufficient data"}
				</strong>
			</div>
			<FollowUps report={report} act={act} busy={busy} />
			<div className="ops-columns">
				<div>
					<label>
						Service zone
						<select
							value={zone.id}
							disabled={busy}
							onChange={(e) => {
								select(e.target.value);
								create(false);
							}}
						>
							{report.zones.map((z) => (
								<option key={z.id} value={z.id}>
									{z.name} · {z.enabled ? "Enabled" : "Paused"}
								</option>
							))}
						</select>
					</label>
					<div aria-live="polite">
						<h3>
							{zone.name} · {zone.lga}
						</h3>
						<p>
							{zone.suppliers} qualified suppliers ·{" "}
							{zone.capacity_l.toLocaleString("en-GB")} L listed capacity
						</p>
						<p>
							Prepaid discovery only. Check site, quantity and delivery window
							before relying on coverage.
						</p>
						<p>
							<strong>Unmet searches · {report.days} days</strong>
						</p>
						{gaps.length ? (
							gaps.map((g) => (
								<p key={g.segment + g.outcome}>
									{g.segment} · {g.outcome} · {g.searches}
								</p>
							))
						) : (
							<p>
								No reportable groups. Each result needs at least three distinct
								sites.
							</p>
						)}
						{zone.last && (
							<p>
								Revision {zone.version} · {zone.last.action} ·{" "}
								{zone.last.evidence}
								<br />
								{zone.last.reason} · {wat(zone.last.recorded_at)}
							</p>
						)}
						<p>
							West, south, east, north
							<br />
							{zone.bounds.join(" / ")}
						</p>
					</div>
					<button
						type="button"
						className="light"
						disabled={busy}
						onClick={() =>
							act(
								"operations/audit",
								undefined,
								undefined,
								"Zone audit downloaded.",
							)
						}
					>
						Download zone audit
					</button>
				</div>
				<div>
					{zone.can_create && (
						<button
							type="button"
							disabled={busy}
							className="light"
							onClick={() => create(!creating)}
						>
							{creatingArea ? "Back to review" : "Create a zone"}
						</button>
					)}
					<h3>
						{creatingArea
							? "New zone"
							: zone.enabled
								? "Suspend matching"
								: "Review activation"}
					</h3>
					{action === "activate" && !zone.can_activate ? (
						<p>A different reviewer must activate this zone.</p>
					) : (
						<form
							key={zone.id + zone.version + action + report.zones.length}
							onChange={(e) => {
								e.currentTarget.dataset.unsaved = "true";
							}}
							onSubmit={(e) => {
								e.preventDefault();
								const form = new FormData(e.currentTarget);
								const area = creatingArea
									? {
											name: form.get("name"),
											bounds: ["West", "South", "East", "North"].map((k) =>
												Number(form.get(k)),
											),
										}
									: {};
								act(
									`operations/zones/${zone.id}`,
									{
										...area,
										action,
										reason: form.get("reason"),
										evidence: form.get("evidence"),
										confirmed: true,
									},
									zone.version,
									creatingArea
										? "Zone created. A different reviewer must activate it."
										: "Zone updated. Existing jobs remain available.",
								);
							}}
						>
							{creatingArea && (
								<>
									<label>
										Fictional area name
										<input name="name" required minLength={3} maxLength={40} />
									</label>
									<p>
										Use a smaller rectangle within {zone.name}. New zones start
										paused and have no assigned suppliers.
									</p>
									<div className="ops-bounds">
										{["West", "South", "East", "North"].map((k) => (
											<label key={k}>
												{k}
												<input type="number" name={k} step="any" required />
											</label>
										))}
									</div>
								</>
							)}
							<label>
								Decision reason
								<select name="reason" required>
									{creatingArea ? (
										<option>Boundary checked</option>
									) : zone.enabled ? (
										<>
											<option>Safety review</option>
											<option>Evidence expired</option>
										</>
									) : (
										<option>Coverage reviewed</option>
									)}
								</select>
							</label>
							<label>
								Evidence reference
								<input
									name="evidence"
									required
									placeholder="DEMO-CHECK"
									pattern="DEMO-[A-Z0-9\-]{3,32}"
									maxLength={37}
								/>
							</label>
							<label className="tick">
								<input type="checkbox" required />I reviewed this simulated
								change for {zone.name}.
							</label>
							<button disabled={busy} type="submit">
								{creatingArea
									? "Save paused zone"
									: zone.enabled
										? "Suspend zone"
										: "Activate zone"}
							</button>
						</form>
					)}
				</div>
			</div>
		</section>
	);
}
