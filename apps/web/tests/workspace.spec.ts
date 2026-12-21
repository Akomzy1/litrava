import { expect, type Page, test } from "@playwright/test";

async function fit(page: Page) {
  await expect
    .poll(() => page.evaluate(() => document.documentElement.scrollWidth - innerWidth))
    .toBeLessThanOrEqual(0);
  await expect(page.getByRole("banner").getByText("Simulation", { exact: true })).toBeVisible();
  const small = await page
    .locator("button:visible")
    .evaluateAll((items) => items.filter((x) => x.getBoundingClientRect().height < 44).length);
  expect(small).toBe(0);
}

// Use the browser's own loopback Secure-cookie handling for the negative requests.
async function readStatus(page: Page) {
  return page.evaluate(
    async () =>
      (
        await fetch("/api/v1/access/me", {
          headers: { "X-Litrava": "workspace" },
        })
      ).status,
  );
}

async function verify(page: Page) {
  await page.getByRole("button", { name: "Open local inbox" }).click();
  const output = page.getByLabel("Local code");
  await expect(output).toHaveText(/^\d{6}$/);
  await page.getByLabel("One-time code").fill(await output.innerText());
  await page.getByRole("button", { name: "Verify code" }).click();
}

async function login(page: Page, n: number) {
  await page.goto("/workspace");
  await expect(page.getByRole("heading", { name: "Sign in" })).toBeVisible();
  await fit(page);
  await page.getByLabel("Demo mobile number").fill(String(n).padStart(11, "0"));
  await page.getByRole("button", { name: "Request code" }).click();
  await verify(page);
  if (n === 8) {
    await expect(page.getByRole("heading", { name: "Operations MFA" })).toBeVisible();
    await verify(page);
  }
  await expect(page.getByRole("button", { name: "Sign out" })).toBeVisible();
  await fit(page);
  if ([1, 4, 6].includes(n)) {
    await expect(page.locator(".procurement summary").getByText("Simulation", { exact: true })).toBeVisible();
  }
}

test("Admin and household have independent sessions and scoped site access", async ({
  browser,
  page,
}, info) => {
  const other = await browser.newContext({
    baseURL: "http://127.0.0.1:3000",
    viewport: page.viewportSize(),
  });
  const home = await other.newPage();
  try {
    await login(page, 1);
    await page.getByRole("button", { name: /Yaba Annex/ }).focus();
    await page.keyboard.press("Enter");
    await expect(page.getByRole("heading", { name: "Yaba Annex" })).toBeVisible();
    await page.reload();
    await expect(page.getByRole("heading", { name: "Yaba Annex" })).toBeVisible();
    await login(home, 4);
    await expect(home.getByRole("heading", { name: "Cedar Home", exact: true })).toBeVisible();
    await expect(home.getByText("Team access")).toHaveCount(0);
    const foreign = await home.evaluate(async () => {
      const r = await fetch("/api/v1/access/sites", { headers: { "X-Litrava": "workspace" } });
      return (await r.json())[0].id;
    });
    const denied = await page.evaluate(
      async (id) =>
        (
          await fetch(`/api/v1/access/sites/${id}/select`, {
            method: "POST",
            body: "{}",
            headers: {
              "X-Litrava": "workspace",
              "Content-Type": "application/json",
              "If-Match": "2",
              "Idempotency-Key": crypto.randomUUID(),
            },
          })
        ).status,
      foreign,
    );
    expect(denied).toBe(404);
    await page.getByText(/Guest Demo ·/).click();
    await fit(page);
    await page.evaluate(() => window.scrollTo(0, 0));
    await page.screenshot({ path: info.outputPath("team.png"), fullPage: true });
    await page.getByRole("button", { name: "Sign out" }).click();
    await expect(page.getByRole("heading", { name: "Sign in" })).toBeVisible();
    await page.locator(".cover img").evaluate((el) => (el as HTMLImageElement).decode());
    await page.screenshot({ path: info.outputPath("signin.png") });
    expect(await readStatus(page)).toBe(401);
    expect(await readStatus(home)).toBe(200);
  } finally {
    await other.close();
  }
});

test("Operations needs a second code and dispatcher cannot clear expired credentials", async ({
  page,
}, info) => {
  const report = "**/api/v1/access/operations";
  if (info.project.name === "mobile") {
    await page.route(report, route => route.fulfill({status: 503, json: {detail: "Report unavailable"}}));
  }
  await login(page, 8);
  if (info.project.name === "mobile") {
    await expect(page.getByRole("region", {name: "Coverage operations"})).toHaveCount(0);
    await expect(page.getByText(/still signed in/)).toBeVisible();
    await page.unroute(report);
    await page.getByRole("button", {name: "Retry coverage report"}).click();
  }
  await expect(page.getByRole("region", {name: "Coverage operations"})).toBeVisible({timeout: 45000});
  await expect(page.getByRole("heading", { name: "Release decisions" })).toBeVisible();
  await page
    .locator("summary")
    .filter({ hasText: /insurance.*expired/i })
    .first()
    .click();
  await expect(page.getByRole("button", { name: "Record simulated review" })).toBeVisible();
  await fit(page);
  await page.getByRole("button", { name: "View fictional evidence" }).click();
  await expect(page.locator(".notice")).toContainText("Demo insurance register");
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.screenshot({ path: info.outputPath("review.png"), fullPage: true });
  await page.getByRole("button", { name: "Sign out" }).click();
  await expect(page.getByRole("heading", { name: "Sign in" })).toBeVisible();
  await login(page, 6);
  await expect(page.getByRole("heading", { name: "Release decisions" })).toHaveCount(0);
  await page
    .getByRole("button", { name: /Check eligibility/ })
    .first()
    .click();
  await expect(page.getByRole("main").getByRole("alert")).toContainText("Insurance expired");
  await expect(page.getByText("Record simulated review")).toHaveCount(0);
});
