import { NextResponse } from "next/server";

const endpoint = "http://127.0.0.1:8000/api/v1/coverage";

async function forward(body?: string) {
  try {
    const upstream = await fetch(endpoint, {
      method: body === undefined ? "GET" : "POST",
      headers: { "Content-Type": "application/json" },
      body,
      redirect: "error",
      cache: "no-store",
      signal: AbortSignal.timeout(7500),
    });
    if (upstream.status === 422) return new Response(null, { status: 422 });
    if (upstream.ok) {
      const value = await upstream.json();
      if (value.mode === "simulation") {
        return NextResponse.json(value, { headers: { "Cache-Control": "no-store" } });
      }
    }
  } catch {
    // Never substitute sample prices when the API cannot respond.
  }
  return new Response(null, { status: 503 });
}

export function GET() {
  return forward();
}

export async function POST(request: Request) {
  if (!request.headers.get("content-type")?.startsWith("application/json")) {
    return new Response(null, { status: 415 });
  }
  const body = await request.text();
  if (body.length > 2048) return new Response(null, { status: 413 });
  return forward(body);
}
