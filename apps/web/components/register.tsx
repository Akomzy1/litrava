import type { components } from "../lib/api";

type Schema = components["schemas"];
export type Action = (
  path: string,
  body: object | undefined,
  version: number | undefined,
  message: string,
) => void;
type Props = {
  account: Schema["Account"];
  profiles: Schema["Profile"][];
  records: Schema["Simulation"][];
  act: Action;
};

const wat = (stamp: string) =>
  `${new Date(stamp).toLocaleString("en-GB", {
    timeZone: "Africa/Lagos",
    dateStyle: "medium",
    timeStyle: "short",
  })} WAT`;

export function Register({ account, profiles, records, act }: Props) {
  const review = account.role === "reviewer";
  return (
    <>
      {profiles.map((p) => (
        <section key={p.id} className="paper">
          <span className="kicker">Diesel · AGO / Supply</span>
          <h2>{p.name}</h2>
          <p>Fictional service areas. Checks cover credentials only. No quote will be sent.</p>
          <div className="lanes">
            {p.areas.map((area) => (
              <div key={area.zone_id}>
                <h3>{area.zone}</h3>
                <p>
                  {area.radius_m / 1000} km radius · {area.min_l}–{area.capacity_l} L
                </p>
                <p>Delivery · ₦{(area.delivery_kobo / 100).toLocaleString("en-NG")}</p>
                <strong className={area.reason ? "warn" : "good"}>
                  {area.reason ?? "Credentials current"}
                </strong>
                {account.role === "dispatcher" && (
                  <button
                    className="light"
                    type="button"
                    onClick={() =>
                      act(
                        `suppliers/${p.id}/eligibility/${area.zone_id}`,
                        undefined,
                        undefined,
                        `${area.zone} credentials checked. Live bidding stays disabled.`,
                      )
                    }
                  >
                    Check eligibility<span className="sr-only"> in {area.zone}</span>
                  </button>
                )}
              </div>
            ))}
          </div>
          {p.credentials.length > 0 && <h3>Verification history</h3>}
          {p.credentials.map((c) => (
            <details key={c.id + c.version}>
              <summary>
                {c.subject}
                {c.zone ? ` · ${c.zone}` : ""}{" "}
                <span className={c.status === "verified" ? "good" : "warn"}>{c.status}</span>
              </summary>
              <p>
                {c.issuer} · {c.number_ref}
              </p>
              <button
                type="button"
                className="light"
                onClick={() => act(`credentials/${c.id}/evidence`, undefined, undefined, "")}
              >
                View fictional evidence
              </button>
              {c.history.map((r, i) => (
                <div className="audit" key={r.reviewed_at + r.decision + String(c.version - i)}>
                  <strong>
                    {r.decision} · {r.reason}
                  </strong>
                  <p>
                    {r.reviewer} · {wat(r.reviewed_at)}
                  </p>
                  <p>
                    {r.evidence} · Expires {wat(r.valid_to)}
                  </p>
                </div>
              ))}
              {review && (
                <form
                  onSubmit={(e) => {
                    e.preventDefault();
                    const fields = new FormData(e.currentTarget);
                    const decision = fields.get("decision");
                    act(
                      `credentials/${c.id}/reviews`,
                      {
                        decision,
                        evidence: c.number_ref,
                        days: Number(fields.get("days")),
                        reason:
                          decision === "verified"
                            ? "Issuer confirmed"
                            : decision === "denied"
                              ? "Record mismatch"
                              : "Recheck required",
                      },
                      c.version,
                      "Review recorded. Eligibility recalculated.",
                    );
                  }}
                >
                  <label>
                    Review outcome
                    <select name="decision" required defaultValue="">
                      <option disabled value="">
                        Choose a decision
                      </option>
                      <option value="verified">Verify · issuer confirmed</option>
                      <option value="suspended">Suspend · recheck required</option>
                      <option value="denied">Deny · record mismatch</option>
                    </select>
                  </label>
                  <label>
                    Review period in days
                    <input name="days" type="number" defaultValue={30} min={1} max={365} required />
                  </label>
                  <label className="tick">
                    <input type="checkbox" required />I checked the fictional issuer record{" "}
                    {c.number_ref}.
                  </label>
                  <button type="submit">Record simulated review</button>
                </form>
              )}
            </details>
          ))}
        </section>
      ))}
      {review && (
        <section className="paper">
          <h2>Release decisions</h2>
          <p>Fictional policy records. Every live service remains blocked.</p>
          {records.map((r) => (
            <details key={r.evidence + r.revision}>
              <summary>
                {r.activity} · {r.rehearsal_passed ? "Rehearsal passed" : "Blocked"}
              </summary>
              <p>
                {r.company} · {r.customer_type} · {r.territory} · {r.product} · Fee basis {r.fee_basis}
              </p>
              <p>
                {r.authority} · {r.outcome.replace("_", " ")} · {r.conditions}
              </p>
              <p>
                {r.founder} / {r.counsel} · {wat(r.decided_at)}
              </p>
              <p>
                {r.evidence} · {r.reason} · Revision {r.revision}
              </p>
              {r.permit_ref && r.permit_until && (
                <p>
                  {r.permit_ref} · Expires {wat(r.permit_until)}
                </p>
              )}
              {r.review_at && <p>Next review {wat(r.review_at)}</p>}
            </details>
          ))}
        </section>
      )}
    </>
  );
}
