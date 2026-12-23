import type { NextRequest } from "next/server";

const allowed = [
  /^usage\/[0-9]{4}-[0-9]{2}(\/board)?$/,
  /^allocations\/[0-9]{4}-[0-9]{2}(\/preview)?$/,
  /^operations\/commercial$/,
  /^portfolio\/(workbook|invitations(\/preview)?|summary\/[0-9]{4}-[0-9]{2}|grants\/[0-9]{4}-[0-9]{2}|grants\/[a-f0-9-]{36}\/revoke|room(\/[a-f0-9-]{36})?)$/,
  /^enterprise\/[0-9]{4}-[0-9]{2}(\/preview|\/evidence)?$/,
  /^operations(\/audit|\/(zones|tickets)\/[a-f0-9-]+)?$/,
  /^origin-reviews(\/[a-f0-9-]+)?$/,
  /^subscriptions\/(downgrade|enable|simulate|reports\/[a-f0-9-]+)$/,
  /^reports\/buyer\/\d+\/[a-z_]+$/,
  /^reconciliation(\/events|\/export)?$/,
  /^ask$/,
  /^ask\/[a-f0-9-]+(\/(messages|support))?$/,
  /^help\/[a-f0-9-]+\/events$/,
  /^finance\/[0-9]{4}-[0-9]{2}$/,
  /^files\/[a-f0-9-]+$/,
  /^cases\/[a-f0-9-]+\/events$/,
  /^(reports\/fee-trial|invoices|payment-reports|receipts|allocations|exports|subscriptions|refills)$/,
  /^(bookings|booking-alerts)$/,
  /^bookings\/[a-f0-9-]+\/(confirm|cancel|payment-reports|receipts|assignments|milestones)$/,
  /^deliveries\/[a-f0-9-]+\/responses$/,
  /^(procurement|preferences|shortlists|requests)$/,
  /^requests\/[a-f0-9-]+\/(rounds|opening|comparison|preview|cancel|awards)$/,
  /^rounds\/[a-f0-9-]+\/(quotes|decline)$/,
  /^(relationships|invitations|history)$/,
  /^invitations\/[a-f0-9-]+\/(respond|resend|revoke)$/,
  /^links\/[a-f0-9-]+\/(share|disconnect|recheck|check-terms|export)$/,
  /^agreements\/[a-f0-9-]+\/(versions|acceptances|hold)$/,
  /^history\/[a-f0-9-]+\/respond$/,
  /^auth\/(challenges|verify|inbox)$/,
  /^(me|sites|logout|policy\/records)$/,
  /^(sites\/[a-f0-9-]+\/select|credentials\/[a-f0-9-]+\/(reviews|evidence)|members\/[a-f0-9-]+\/access)$/,
  /^suppliers\/[a-f0-9-]+(\/eligibility\/[a-f0-9-]+)?$/,
  /^commands\/[a-f0-9-]+$/,
];

async function forward(req: NextRequest, context: { params: Promise<{ route: string[] }> }) {
  const path = (await context.params).route.join("/");
  const host = req.headers.get("host");
  const origin = req.headers.get("origin");
  if (!allowed.some((rule) => rule.test(path))) return new Response(null, { status: 404 });
  if (
    !["127.0.0.1:3000", "localhost:3000"].includes(host ?? "") ||
    (origin && origin !== `http://${host}`) ||
    req.headers.get("x-litrava") !== "workspace"
  )
    return new Response(null, { status: 403 });
  let body: string | undefined;
  if (req.method === "POST") {
    if (req.headers.get("content-type") !== "application/json")
      return new Response(null, { status: 415 });
    const limit = path === "portfolio/workbook" ? 180000 : path.startsWith("portfolio/invitations") ? 16384 : 2048;
    if (Number(req.headers.get("content-length") ?? Infinity) > limit)
      return new Response(null, { status: 413 });
    body = await req.text();
    if (new TextEncoder().encode(body).length > limit) return new Response(null, { status: 413 });
  }
  const headers = new Headers({ "Content-Type": "application/json", "X-Litrava": "workspace" });
  for (const name of ["if-match", "idempotency-key", "origin", "x-workspace-scope"]) {
    const value = req.headers.get(name);
    if (value) headers.set(name, value);
  }
  headers.set(
    "cookie",
    req.cookies
      .getAll()
      .filter((c) => /^le_(session|challenge)$/.test(c.name))
      .map((c) => `${c.name}=${encodeURIComponent(c.value)}`)
      .join("; "),
  );
  try {
    const upstream = await fetch(`http://127.0.0.1:8000/api/v1/${path}`, {
      method: req.method,
      headers,
      body,
      cache: "no-store",
      redirect: "error",
      signal: AbortSignal.timeout(12000),
    });
    const response = Response.json(await upstream.json(), {
      status: upstream.status,
      headers: {
        "Cache-Control": "private, no-store",
        "X-Request-ID": upstream.headers.get("x-request-id") ?? "",
      },
    });
    for (const cookie of upstream.headers.getSetCookie()) response.headers.append("Set-Cookie", cookie);
    return response;
  } catch {
    return Response.json(
      { detail: "Local service unavailable. Check the API and try again." },
      { status: 503, headers: { "Cache-Control": "no-store" } },
    );
  }
}
export { forward as GET, forward as POST };
