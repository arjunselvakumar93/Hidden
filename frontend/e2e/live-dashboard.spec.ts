import { expect, test } from "@playwright/test";

test("six dashboard views display real pipeline data", async ({ page, request }) => {
  const overview = await request.get("http://127.0.0.1:8000/api/overview");
  expect(overview.ok()).toBeTruthy();
  const data = await overview.json();
  expect(data.studies).toBeGreaterThan(0);
  expect(data.completed).toBeGreaterThan(0);
  await page.goto("/");
  await expect(page.getByRole("status")).toContainText("API connected");
  await expect(page.getByText("Studies received")).toBeVisible();
  await expect(page.getByText(String(data.studies), {exact:true}).first()).toBeVisible();
  const storageResponse = await request.get("http://127.0.0.1:8000/api/history/storage");
  const storage = storageResponse.ok() ? await storageResponse.json() : null;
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
});
