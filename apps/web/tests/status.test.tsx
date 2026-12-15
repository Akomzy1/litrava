import assert from "node:assert/strict";
import { test } from "node:test";
import { renderToStaticMarkup } from "react-dom/server";
import { StatusRows } from "../components/status";
import { checkConnection } from "../lib/status";

test("a disconnected API never claims a database outage", () => {
  const html = renderToStaticMarkup(<StatusRows state="api" />);
  assert.match(html, /Unavailable/);
  assert.match(html, /Unchecked/);
  assert.doesNotMatch(html, /Ready/);
});

test("a responding API can independently report unavailable storage", async (t) => {
  t.mock.method(globalThis, "fetch", async (url: string) => {
    const health = url.endsWith("/health");
    return Response.json({ status: health ? "ok" : "unavailable", mode: "simulation" },
      { status: health ? 200 : 503 });
  });
  const state = await checkConnection(new AbortController().signal);
  assert.equal(state, "database");
  const html = renderToStaticMarkup(<StatusRows state={state} />);
  assert.match(html, /Available/);
  assert.match(html, /Unavailable/);
});

test("invalid responses fail closed", async (t) => {
  t.mock.method(globalThis, "fetch", async () => Response.json({ status: "ok", mode: "live" }));
  assert.equal(await checkConnection(new AbortController().signal), "api");
});
