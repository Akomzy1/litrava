import type { components } from "../lib/api";
import type { Action } from "./register";
import "./follow-ups.css";

const time = (s: string) =>
	`${new Date(s).toLocaleString("en-GB", { timeZone: "Africa/Lagos", dateStyle: "medium", timeStyle: "short" })} WAT`;
const labels: Record<string, string> = {
	claim: "Take ownership",
	escalate: "Escalate for review",
	close: "Close follow-up",
	reopen: "Reopen follow-up",
	retry: "Retry simulated alert",
};

export function FollowUps({
	report,
	act,
	busy,
}: {
	report: components["schemas"]["Overview"];
	act: Action;
	busy: boolean;
}) {
	if (!Object.keys(report.metrics).length) return null;
	return (
		<div className="ops-extra">
			<details>
				<summary>Pilot scorecard · Simulation</summary>
				<p>
					Rolling {report.days} days unless marked. The quote measure includes
					unanswered rounds after 15 minutes. A price difference alone cannot
					establish savings.
				</p>
				<dl>
					{Object.entries(report.metrics).map(([k, v]) => (
						<div key={k}>
							<dt>{k}</dt>
							<dd>{v}</dd>
						</div>
					))}
				</dl>
			</details>
			<details>
				<summary>
					Review queue ·{" "}
					{
						report.tickets.filter(
							(t) => t.actions.length && !t.actions.includes("reopen"),
						).length
					}{" "}
					active
				</summary>
				<p>
					Flags need human review. Closing a follow-up leaves the source record,
					permissions and payments unchanged. Only the simulated secondary
					channel needs a retry.
				</p>
				{!report.tickets.length && <p>Nothing needs review.</p>}
				{report.tickets.map((t) => {
					const last = t.history.at(-1);
					const zone = report.zones.find((z) => z.id === t.zone)?.name;
					return (
						<details key={t.id}>
							<summary>
								{t.category} · {zone} · {t.id.slice(0, 8).toUpperCase()}
								<br />
								<span>
									{last?.step === "close"
										? "Follow-up closed"
										: last?.step === "retry"
											? "Simulated notice recorded"
											: t.late
												? "Update overdue"
												: last?.step === "escalate"
													? "Escalated"
													: last
														? "Assigned"
														: "Awaiting review"}
								</span>
							</summary>
							<p>
								Opened {time(t.opened)} ·{" "}
								{Math.max(
									0,
									Math.floor(
										(Date.parse(report.as_of) - Date.parse(t.opened)) / 3600000,
									),
								)}{" "}
								hours ago
							</p>
							{last?.next_update && (
								<p>Next update by {time(last.next_update)}</p>
							)}
							{t.history.map((h) => (
								<p key={h.revision}>
									#{h.revision} · {h.step} · Reviewer {h.owner.slice(0, 8)} ·{" "}
									{time(h.at_time)} · {h.proof}
								</p>
							))}
							{t.actions.length > 0 && (
								<form
									key={t.history.length}
									onChange={(e) => {
										e.currentTarget.dataset.unsaved = "true";
									}}
									onSubmit={(event) => {
										event.preventDefault();
										const data = new FormData(event.currentTarget);
										act(
											`operations/tickets/${t.id}`,
											{
												step: data.get("step"),
												proof: data.get("proof"),
												confirmed: true,
											},
											t.history.length,
											"Follow-up recorded in simulation.",
										);
									}}
								>
									<label>
										Next action
										<select name="step" disabled={busy}>
											{t.actions.map((step) => (
												<option key={step} value={step}>
													{labels[step]}
												</option>
											))}
										</select>
									</label>
									<label>
										Review reference
										<input
											name="proof"
											pattern="DEMO-[A-Z0-9\\-]{3,32}"
											placeholder="DEMO-REVIEW"
											maxLength={37}
											required
										/>
									</label>
									<label className="tick">
										<input required type="checkbox" />I checked this fictional
										record.
									</label>
									<button type="submit" disabled={busy}>
										Record follow-up
									</button>
								</form>
							)}
						</details>
					);
				})}
			</details>
		</div>
	);
}
