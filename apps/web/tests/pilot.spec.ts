import { expect, test } from "@playwright/test";

test("pilot shows real local status and supports keyboard refresh", async ({ page }) => {
  const errors: string[] = [];
  page.on("pageerror", error => errors.push(error.message));
  page.on("request", request => {
    if (!["127.0.0.1", ""].includes(new URL(request.url()).hostname)) errors.push("Remote request");
  });
  await page.goto("/");
  await expect(page.getByText("Simulation", { exact: true })).toBeVisible();
  await expect(page.getByText("Lagos State, Nigeria")).toBeVisible();
  await expect(page.getByRole("button", { name: /Fleet reporting/ })).toBeDisabled();
  await expect(page.getByRole("button", { name: /Aviation/ })).toBeDisabled();
  await expect(page.getByText("Ready", { exact: true })).toBeVisible();
  await page.keyboard.press("Tab");
  await expect(page.getByText("Skip to pilot overview")).toBeFocused();
  const refresh = page.getByRole("button", { name: "Refresh" });
  for (let i = 0; i < 18 && !(await refresh.evaluate(el => el === document.activeElement)); i++) {
    await page.keyboard.press("Tab");
  }
  await expect(refresh).toBeFocused();
  const check = page.waitForResponse(response => response.url().endsWith("/ready"));
  await page.keyboard.press("Enter");
  expect((await check).status()).toBe(200);
  await expect(page.getByText("Available", { exact: true })).toBeVisible();
  await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth - innerWidth)).toBeLessThanOrEqual(0);
  // The workspace link moves the lower service images beyond the lazy-loading threshold.
  for (const image of await page.locator("img").all()) {
    await image.scrollIntoViewIfNeeded();
    await expect.poll(() => image.evaluate(el => (el as HTMLImageElement).naturalWidth)).toBeGreaterThan(0);
  }
  expect(errors).toEqual([]);
});

test("outage and retry states use independent indicators", async ({ page }) => {
  await page.route("**/api/v1/ready", route => route.fulfill({
    status: 503, json: { status: "unavailable", mode: "simulation" },
  }));
  await page.goto("/");
  await expect(page.getByRole("status")).toContainText("Database unavailable");
  await expect(page.getByText("Available", { exact: true })).toBeVisible();
  await page.route("**/api/v1/health", route => route.abort());
  await page.getByRole("button", { name: "Retry" }).click();
  await expect(page.getByRole("status")).toContainText("API unavailable");
  await expect(page.getByText("Unchecked", { exact: true })).toBeVisible();
  await page.unrouteAll();
  await page.getByRole("button", { name: "Retry" }).click();
  await expect(page.getByText("Ready", { exact: true })).toBeVisible();
});

test("switch sample sites and explain unmet demand without invented results", async ({ page }) => {
  await page.goto("/");
  const area = page.getByLabel("Area or site name");
  const check = page.getByRole("button", { name: "Check coverage" });
  await area.fill("Yaba");
  await check.click();
  await expect(page.getByText("Arch Road Demo")).toBeVisible();
  await expect(page.getByText("₦755,000 delivered")).toBeVisible();
  await area.fill("Lekki");
  await check.click();
  await expect(page.getByText("₦766,000 delivered")).toBeVisible();
  await page.getByRole("button", { name: "Yaba", exact: true }).click();
  await expect(area).toHaveValue("Yaba");
  await page.getByRole("combobox", { name: "Payment" }).selectOption("credit");
  await check.click();
  await expect(page.getByText(/No eligible supplier/)).toBeVisible();
  await area.fill("Unlisted estate");
  await check.click();
  await expect(page.getByText(/No verified coverage/)).toBeVisible();
  await expect(page.locator(".comparison article")).toHaveCount(0);
  await page.getByText("Use a test pin instead").click();
  await page.getByLabel("Latitude").fill("6.505");
  await page.getByLabel("Longitude").fill("3.365");
  await page.getByRole("combobox", { name: "Payment" }).selectOption("prepaid");
  await check.click();
  await expect(page.getByText(/conflicting delivery fees/)).toBeVisible();
  await expect(page.locator(".comparison article")).toHaveCount(0);
  await page.getByLabel("Latitude").fill("6.51");
  await page.getByLabel("Longitude").fill("3.38");
  await check.click();
  await expect(page.getByText("Arch Road Demo")).toBeVisible();
  await expect(page.getByText(/conflicting delivery fees/)).toHaveCount(0);
  await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth - innerWidth)).toBeLessThanOrEqual(0);
});
