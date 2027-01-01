import { expect, test } from "@playwright/test";

test("six dashboard views display real pipeline data", async ({ page, request }) => {
  const api = process.env.HIDDEN_API_URL ?? "http://127.0.0.1:8000";
  const overview = await request.get(`${api}/api/overview`);
  expect(overview.ok()).toBeTruthy();
  const data = await overview.json();
  expect(data.studies).toBeGreaterThan(0);
  expect(data.completed).toBeGreaterThan(0);
  await page.goto("/");
  await expect(page.getByRole("status")).toContainText("API connected");
  await expect(page.getByText("Studies received")).toBeVisible();
  await expect(page.getByText(String(data.studies), {exact:true}).first()).toBeVisible();
  const storageResponse = await request.get(`${api}/api/history/storage`);
  const storage = storageResponse.ok() ? await storageResponse.json() : null;
  const requireLiveState = process.env.HIDDEN_REQUIRE_LIVE_STATE === "1";
  if (requireLiveState) expect(storage?.status).toBe("reachable");
  const views = [
    ["Overview", "Recent studies"],
    ["Imaging Studies", "Latest study events"],
    ["AI Inference", "Inference results"],
    ["Streaming Operations", "Recorded topic activity"],
    ["Infrastructure", "Service connectivity"],
    ["Historical Analytics", "Pipeline activity"],
  ];
  for (const [view, heading] of views) {
    await page.getByRole("button", {name:view, exact:true}).click();
    await expect(page.getByRole("heading", {name:heading, exact:true})).toBeVisible();
    if (view === "Imaging Studies" && requireLiveState) {
      await page.locator(".study-link").first().click();
      await expect(page.getByRole("heading", {name:"Fluss current state"})).toBeVisible();
      await expect(page.getByText(/inference\.completed at/)).toBeVisible({timeout:40000});
    }
    if (view === "Infrastructure") await expect(page.getByText("Kafka", {exact:true})).toBeVisible();
    if (view === "AI Inference") await expect(page.getByText("Pneumonia", {exact:true}).first()).toBeVisible();
    if (view === "Historical Analytics" && storage?.status === "reachable") {
      await expect(page.getByRole("heading", {name: "Iceberg historical storage"})).toBeVisible();
      for (const table of storage.tables) {
        const row = page.getByRole("row").filter({hasText:table.table});
        await expect(row.getByRole("cell", {name:String(table.records), exact:true})).toBeVisible();
      }
    }
    await page.screenshot({path: "../artifacts/dashboard/"+view.toLowerCase().replaceAll(" ", "-")+".png", fullPage:true});
  }
  await page.getByRole("button", {name:"Light mode"}).click();
  await expect(page.locator(".shell")).toHaveClass(/light/);
  await page.setViewportSize({width:390,height:844});
  await page.getByRole("button", {name:"Overview",exact:true}).click();
  await expect(page.getByRole("heading", {name:"Overview",exact:true})).toBeVisible();
  expect(await page.evaluate(()=>document.documentElement.scrollWidth <= window.innerWidth)).toBeTruthy();
  await page.getByRole("button", {name:"Dark mode"}).click();
  await expect(page.locator(".shell")).toHaveClass(/dark/);
});
