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
	const completed = page.waitForResponse(
		(r) => r.url().endsWith("/stream") && r.request().method() === "POST",
	);
	await page.getByTitle("Regenerate").click();
	await completed;
	await expect(page.getByTitle("Regenerate")).toBeVisible({ timeout: 45000 });
	await expect(page.locator("article").last()).toContainText("4 minutes");
	await input.fill("Explain the recovery plan.");
	await page.getByTitle("Send").click();
	await page.getByTitle("Stop").click();
	await expect(page.getByTitle("Send")).toBeVisible();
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

test("opt-in revision PDF verification", async ({ page }) => {
	const pdf = process.env.DM_TEST_PDF;
	test.skip(!pdf || !process.env.DM_TEST_TEMP || process.env.LIVE_DOCS !== "1");
	test.setTimeout(380000);
	await page.goto("/library");
	await page.getByText("Open Settings").click();
	await page.getByRole("checkbox", { name: /I agree to send/ }).check();
	const save = page.waitForResponse(
		(r) => r.url().endsWith("/api/settings") && r.request().method() === "PUT",
	);
	await page.getByText("Save preferences").click();
	await save;
	await page.goto("/library");
	await page.getByLabel("Upload documents").setInputFiles(pdf!);
	await expect(page.locator(".document .ready")).toHaveCount(1, {
		timeout: 75000,
	});
	await page.getByRole("checkbox").check();
	const input = page.getByLabel("Message DevMentor");
	const model = page.getByLabel("Model", { exact: true });
	const questions = [
		"Summarize the important concepts covered in this document.",
		"Generate 10 important technical interview questions with answers based on this document.",
		"What is the Lost in the Middle effect?",
		"Explain the difference between RAG and fine-tuning.",
		"Explain embeddings and their role in vector databases.",
		"Explain the previous concept in simpler terms with an example.",
		"Explain how tokens, embeddings, transformers and context windows are related.",
		"What is the maternity leave allowance?",
	];
	const cases: [number, string, string, number][] = [
		[0, "Summarize", "20", 0],
		[1, "Study questions", "120", 5],
		[2, "Ask", "20", 18],
		[3, "Compare", "120", 6],
		[4, "Ask", "120", 12],
		[5, "Ask", "120", 12],
	];
	for (const [i, mode, size, delay] of cases) {
		await page.waitForTimeout(delay * 1000);
		await page.getByRole("button", { name: mode, exact: true }).click();
		await model.selectOption("openai/gpt-oss-" + size + "b");
		await input.fill(questions[i]);
		const t = Date.now();
		await page.getByTitle("Send").click();
		await expect(page.locator(".thread .answer").nth(i)).toHaveText(/\S/, {
			timeout: 50000,
		});
		const first = Date.now() - t;
		const article = page.locator("article").nth(i);
		await expect(article).toBeVisible({ timeout: 50000 });
		const answer = article.locator(".answer");
		const content = await answer.innerText();
		const links = answer.locator(".cite");
		const panels = answer.locator("details.evidence");
		const ids = await panels.locator("small").allTextContents();
		console.log(
			"CHECK",
			i + 1,
			first,
			Date.now() - t,
			content.length,
			ids.length,
			await answer.locator("li").count(),
			await answer.locator("table").count(),
			content.includes("failed"),
		);
		expect.soft(ids.length).toBeGreaterThan(0);
		expect.soft(new Set(ids).size).toEqual(ids.length);
		for (let j = 0; j < ids.length; j++) {
			await links
				.filter({ hasText: new RegExp("^Source " + (j + 1) + "$") })
				.first()
				.click();
			await expect(panels.nth(j).locator(".extracted")).toHaveText(/\S/);
			await expect(panels.nth(j).locator("summary")).toContainText("p. ");
		}
		if (i === 0) {
			expect.soft(content).toMatch(/attention/i);
			expect.soft(content).toMatch(/hallucination/i);
		}
		if (i === 1) expect.soft(await answer.locator("li").count()).toBe(10);
		if (i === 2) expect.soft(content).toMatch(/U.?(shaped|curve)/i);
		if (i === 3) {
			expect.soft(await answer.locator("table").count()).toBeGreaterThan(0);
			expect.soft(content).toMatch(/query time/i);
			expect.soft(content).not.toContain("Partial answer");
		}
		if (i === 5) expect.soft(content).toMatch(/remote|work from home/i);
	}
	const savedIds = await page
		.locator("details.evidence small")
		.allTextContents();
	await page.reload();
	await expect(page.locator("article")).toHaveCount(cases.length);
	expect(
		await page.locator("details.evidence small").allTextContents(),
	).toEqual(savedIds);
});
