import { NextResponse } from "next/server";

export async function GET(
  _request: Request,
  context: { params: Promise<{ endpoint: string }> },
) {
  const { endpoint } = await context.params;
  if (endpoint !== "health" && endpoint !== "ready") {
    return new Response(null, { status: 404 });
  }

  try {
    const response = await fetch(`http://127.0.0.1:8000/api/v1/${endpoint}`, {
      cache: "no-store",
      redirect: "error",
      signal: AbortSignal.timeout(5000),
    });
    const { status, mode } = await response.json();
    const expected = endpoint === "health" ? "ok" : "ready";
    const valid = (response.status === 200 && status === expected)
      || (endpoint === "ready" && response.status === 503 && status === "unavailable");
    if (valid && mode === "simulation") {
      return NextResponse.json({ status, mode }, {
        status: response.status,
        headers: { "Cache-Control": "no-store" },
      });
    }
  } catch {
    // An unreachable process is different from a responding API reporting 503.
  }
  return NextResponse.json({ status: "disconnected" }, {
    status: 502, headers: { "Cache-Control": "no-store" },
  });
}
