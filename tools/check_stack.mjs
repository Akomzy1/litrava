// Run with services started or deliberately stopped. Never intercept requests.
import { strict as assert } from "node:assert";
import { mkdir } from "node:fs/promises";
import { chromium, expect } from "@playwright/test";

const scenarios = {
  connected: ["Available", "Ready", 200],
  "database-off": ["Available", "Unavailable", 503],
  "api-off": ["Unavailable", "Unchecked", 502],
};
const scenario = process.argv[2] || "connected";
assert(Object.hasOwn(scenarios, scenario), "Use connected, database-off or api-off");
const [api, database, readyCode] = scenarios[scenario];
const web = "http://127.0.0.1:3000";
const service = "http://127.0.0.1:8000";
async function check(base, endpoint, code) {
  const start = Date.now();
  const response = await fetch(base + "/api/v1/" + endpoint, { signal: AbortSignal.timeout(30000) });
  console.log(base, endpoint, response.status, Date.now() - start, "ms");
  assert.equal(response.status, code);
  if (code !== 502) {
    assert.deepEqual(await response.json(), {
      mode: "simulation", status: endpoint === "health" ? "ok" : code === 200 ? "ready" : "unavailable",
    });
  }
}

assert.equal((await fetch("http://127.0.0.1:4500/")).status, 200);
if (scenario !== "api-off") {
  await check(service, "health", 200);
  await check(service, "ready", readyCode);
} else {
  await assert.rejects(fetch(service + "/api/v1/health", {signal: AbortSignal.timeout(6000)}));
}
await check(web, "health", scenario === "api-off" ? 502 : 200);
await check(web, "ready", readyCode);

await mkdir(".local/qa", { recursive: true });
const browser = await chromium.launch({ channel: process.env.PLAYWRIGHT_CHANNEL || undefined });
try {
  for (const width of [360, 1440]) {
    const page = await browser.newPage({ viewport: { width, height: 900 } });
    page.setDefaultTimeout(90000);
    await page.goto(web, { waitUntil: "domcontentloaded", timeout: 90000 });
    await expect(page.locator("dd")).toHaveText([api, database], { timeout: 30000 });
    await expect(page.getByText("Simulation", { exact: true })).toBeVisible();
    await expect(page.getByRole("button", {
      name: scenario === "connected" ? "Refresh" : "Retry",
    })).toBeVisible();
    if (scenario === "connected") {
      const area = page.getByLabel("Area or site name");
      const reload = page.getByRole("button", { name: "Reload areas" });
      await area.or(reload).first().waitFor();
      if (await reload.isVisible()) {
        console.log("Retrying the catalogue after cold startup");
        await reload.click();
      }
      await area.fill("Yaba");
      await page.getByRole("button", { name: "Check coverage" }).click();
      await expect(page.getByText("Arch Road Demo")).toBeVisible({ timeout: 20000 });
    } else {
      await expect(page.getByText(/Coverage check unavailable/)).toBeVisible({ timeout: 20000 });
      await expect(page.locator(".comparison article")).toHaveCount(0);
    }
    await page.evaluate(() => window.scrollTo(0, 0));
    await page.screenshot({ path: ".local/qa/" + scenario + "-" + width + ".jpg", fullPage: true });
    console.log(width, await page.locator("dl").innerText());
    await page.close();
  }
} finally {
  await browser.close();
}
