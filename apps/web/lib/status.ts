import type { components } from "./api";

type Health = components["schemas"]["Health"];
type Readiness = components["schemas"]["Readiness"];
export type Connection = "checking" | "connected" | "database" | "api" | "unknown";

async function probe<T extends Health | Readiness>(path: string, signal: AbortSignal) {
  try {
    const response = await fetch(`/api/v1/${path}`, { cache: "no-store", signal });
    const body: T = await response.json();
    if (body.mode !== "simulation") return null;
    if (response.ok && body.status !== "unavailable") return body.status;
    if (response.status === 503 && body.status === "unavailable") return body.status;
  } catch {
    // The web server itself may be disconnected.
  }
  return null;
}

export async function checkConnection(signal: AbortSignal): Promise<Connection> {
  const [health, readiness] = await Promise.all([
    probe<Health>("health", signal), probe<Readiness>("ready", signal),
  ]);
  if (health !== "ok") return "api";
  if (readiness === "ready") return "connected";
  if (readiness === "unavailable") return "database";
  return "unknown";
}

export const messages: Record<Connection, string> = {
  checking: "Checking the local services…",
  connected: "Both local services are ready.",
  api: "API unavailable. Start the local API, then retry to check the database.",
  database: "Database unavailable. Check PostgreSQL and the migration, then retry.",
  unknown: "The database check did not finish. Retry in a moment.",
};
