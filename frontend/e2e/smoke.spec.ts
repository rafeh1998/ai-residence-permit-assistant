import { readFile } from "node:fs/promises";

import { expect, test } from "@playwright/test";

test("completes a sample flow and downloads the generated PDF", async ({ page }) => {
  await page.goto("/");

  await expect(page.getByRole("heading", { name: "Residence Permit Assistant" })).toBeVisible();
  await page.getByRole("button", { name: "Start" }).click();

  await page.getByLabel("Your answer").fill("Ada Lovelace");
  await page.getByRole("button", { name: "Next" }).click();
  await expect(page.getByRole("heading", { name: "Which city are you applying in?" })).toBeVisible();
  await page.getByLabel("Your answer").fill("Darmstadt");
  await page.getByRole("button", { name: "Next" }).click();
  await expect(page.getByRole("heading", { name: "Did you change your study program?" })).toBeVisible();
  await page.getByRole("button", { name: "Yes", exact: true }).click();
  await expect(page.getByRole("heading", { name: "Is your blocked account proof ready?" })).toBeVisible();
  await page.getByRole("button", { name: "Yes", exact: true }).click();

  await expect(page.getByRole("heading", { name: "Your summary" })).toBeVisible();
  await expect(page.getByText("Your case needs advisor review.")).toBeVisible();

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
