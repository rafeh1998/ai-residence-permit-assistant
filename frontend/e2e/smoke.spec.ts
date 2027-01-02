import { readFile } from "node:fs/promises";

import { expect, test } from "@playwright/test";

test("completes the full sample flow and downloads the generated PDF", async ({ page }) => {
  await page.goto("/");

  await expect(page.getByRole("heading", { name: "Residence Permit Assistant" })).toBeVisible();
  await page.getByRole("button", { name: "Clean Student" }).click();

  await expect(page.getByRole("heading", { name: "Your summary" })).toBeVisible();
  await expect(page.getByText("Personal details", { exact: true })).toBeVisible();
  await expect(page.getByText("14.05.2001")).toBeVisible();

  const downloadPromise = page.waitForEvent("download");
  await page.getByRole("button", { name: "Download PDF" }).click();
  const download = await downloadPromise;
  expect(download.suggestedFilename()).toBe("residence-permit-form.pdf");

  const path = await download.path();
  expect(path).not.toBeNull();
  const contents = await readFile(path as string);
  expect(contents.subarray(0, 4).toString()).toBe("%PDF");

  await page.getByRole("button", { name: "Reset session" }).click();
  await expect(page.getByRole("button", { name: "Start" })).toBeVisible();
});

test("keeps the advisor warning shortcut", async ({ page }) => {
  await page.goto("/");

  await page.getByRole("button", { name: "Program Change Warning" }).click();

  await expect(page.getByRole("heading", { name: "Your summary" })).toBeVisible();
  await expect(page.getByText("Your case needs advisor review.")).toBeVisible();
});
