import { test, expect } from "@playwright/test";
test.use({ actionTimeout: 15000 });
test("live document workspace", async ({ page }) => {
	test.skip(process.env.LIVE_DOCS !== "1");
	await page.setViewportSize({ width: 1440, height: 900 });
	await page.goto("/library");
	await expect(page.getByTitle("Send")).toBeDisabled();
	await expect(page.getByText("Open Settings")).toBeVisible();
	await page.getByText("Open Settings").click();
	await page.getByRole("checkbox", { name: /I agree to send/ }).check();
	const saved = page.waitForResponse(
		(r) => r.url().endsWith("/api/settings") && r.request().method() === "PUT",
	);
	await page.getByText("Save preferences").click();
	await saved;
	await page.goto("/library");
	const file = page.getByLabel("Upload documents");
	await file.setInputFiles({
		name: "broken.pdf",
		mimeType: "application/pdf",
		buffer: Buffer.from("broken"),
	});
	await expect(page.getByText(/Failed.*Invalid PDF/)).toBeVisible();
	await file.setInputFiles([
		"../evaluation/relay/operations.md",
		"../evaluation/relay/engineering.md",
	]);
	await expect(page.getByText(/Processing/).first()).toBeVisible();
	await expect(page.locator(".document .ready")).toHaveCount(2, {
		timeout: 65000,
	});
	await page.getByTitle("Preview operations.md").click();
	await expect(page.getByRole("dialog")).toContainText("17 minutes");
	await page.getByTitle("Close preview").click();
	await page.getByRole("checkbox", { name: "operations.md" }).check();
	await page.getByRole("button", { name: "Compare", exact: true }).click();
	await expect(page.getByTitle("Send")).toBeDisabled();
	await page.getByRole("checkbox", { name: "engineering.md" }).check();
	const input = page.getByLabel("Message DevMentor");
	const model = page.getByLabel("Model", { exact: true });
	for (const [i, mode] of [
		"Compare",
		"Summarize",
		"Study questions",
		"Ask",
	].entries()) {
		await page.getByRole("button", { name: mode, exact: true }).click();
		if (i === 0) {
			await model.selectOption("openai/gpt-oss-120b");
			await input.fill("Compare access token expiry. Identify the conflict.");
		}
		if (i === 1) await model.selectOption("openai/gpt-oss-20b");
		if (i === 3) await input.fill("What is the recovery point objective?");
		const t = Date.now();
		await page.getByTitle("Send").click();
		await expect(page.locator(".thread .answer").nth(i)).toHaveText(/\S/, {
			timeout: 50000,
		});
		const first = Date.now() - t;
		const article = page.locator("article").nth(i);
		await expect(article).toBeVisible({ timeout: 45000 });
		console.log(
			mode,
			first,
			Date.now() - t,
			(await article.locator(".answer").innerText()).slice(0, 800),
		);
		await expect(article.locator(".cite").first()).toBeVisible();
		if (!i) {
			await expect(article).toContainText("17 minutes");
			await expect(article).toContainText("31 minutes");
			await article.locator(".cite").first().click();
			await expect(article.locator("details[open]")).toHaveCount(1);
			await page.screenshot({ path: "../.local/documents-light.png" });
			await page.getByTitle("Theme").click();
			await expect(page.locator(".shell")).toHaveClass(/dark/);
			await page.screenshot({ path: "../.local/documents-dark.png" });
		}
		if (i === 1) await expect(article).toContainText("bounded selection");
		if (i === 2) await expect(article).toContainText("Answer");
		if (i === 3) await expect(article).toContainText("4 minutes");
	}
	await page.reload();
	await expect(page.locator("article")).toHaveCount(4);
	await page.setViewportSize({ width: 390, height: 844 });
	await expect(input).toBeInViewport();
	expect(
		await page.evaluate(
			() => document.documentElement.scrollWidth <= innerWidth,
		),
	).toBe(true);
	await page.screenshot({ path: "../.local/documents-mobile.png" });
	await page.getByRole("button", { name: /Document library/ }).click();
	page.once("dialog", (d) => d.accept());
	await page.getByTitle("Delete engineering.md").click();
	await expect(page.locator(".document")).toHaveCount(1);
	await expect(page.getByTitle("Preview operations.md")).toBeVisible();
});
