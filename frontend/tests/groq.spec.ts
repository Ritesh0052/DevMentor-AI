import { test, expect } from "@playwright/test";
test("Groq consent, streamed mentor, model selection and persistence", async ({
	page,
}) => {
	test.skip(process.env.LIVE_GROQ !== "1");
	await page.goto("/chat");
	const input = page.getByPlaceholder("Message DevMentor…");
	await input.fill("hello");
	await expect(page.getByTitle("Send")).toBeDisabled();
	await page.getByText("Open Settings").click();
	await expect(
		page.getByRole("combobox", { name: "Provider", exact: true }),
	).toHaveValue("groq");
	await page.getByRole("checkbox", { name: /I agree to send/ }).check();
	const saved = page.waitForResponse(
		(r) => r.url().endsWith("/api/settings") && r.request().method() === "PUT",
	);
	await page.getByRole("button", { name: "Save preferences" }).click();
	expect((await saved).ok()).toBeTruthy();
	await page.goto("/chat");
	const models = page.getByRole("combobox", { name: "Model", exact: true });
	await expect(models).toHaveValue("openai/gpt-oss-20b");
	let count = 0;
	page.on("request", (r) => {
		if (r.url().endsWith("/stream")) count++;
	});
	for (const [i, question] of [
		"Which data structure uses LIFO? Reply with its name only.",
		"Which ordering does that structure use? Spell out the acronym.",
	].entries()) {
		if (i) {
			await models.selectOption("openai/gpt-oss-120b");
			await expect(models).toHaveValue("openai/gpt-oss-120b");
		}
		await input.fill(question);
		const t = Date.now();
		await page.getByTitle("Send").click();
		const answer = page.locator(".thread .answer").nth(i);
		await expect(answer).toHaveText(/\S/, { timeout: 42000 });
		const first = Date.now() - t;
		await expect(page.locator("article .answer").nth(i)).toContainText(
			i ? /last.\s*in.*first.\s*out/i : /stack/i,
		);
		console.log("visible ms, saved ms", first, Date.now() - t);
	}
	expect(count).toBe(2);
	await page.reload();
	await expect(page.locator("article")).toHaveCount(2);
	await expect(models).toHaveValue("openai/gpt-oss-120b");
	await expect(page.locator(".thread")).not.toContainText("<think>");
});

test("Advanced system design completion and reload", async ({ page }) => {
	test.skip(process.env.LIVE_GROQ_DESIGN !== "1");
	const model = "openai/gpt-oss-120b";
	const limited = process.env.DM_GROQ_ADVANCED_OUTPUT === "256";
	const prefs = await page.request.put("/api/settings", {
		data: { provider: "groq", model, groq_consent: true },
	});
	expect(prefs.ok()).toBeTruthy();
	const usage = async () =>
		(await (await page.request.get("/api/usage")).json())[model].attempts;
	const initial = await usage();
	await page.goto("/chat");
	const question =
		"Design a scalable URL shortening system. Explain the architecture, database schema, collision handling and trade-offs.";
	await page.getByPlaceholder("Message DevMentor…").fill(question);
	const start = Date.now();
	await page.getByTitle("Send").click();
	const visible = page.locator(".thread .answer").first();
	await expect(visible).toHaveText(/\S/, { timeout: 42000 });
	const first = Date.now() - start;
	await expect(page.locator("article .answer")).toBeVisible({ timeout: 42000 });
	const elapsed = Date.now() - start;
	const id = new URL(page.url()).searchParams.get("id");
	const history = async () =>
		(await page.request.get("/api/chat/" + id)).json();
	const [turn] = await history();
	const calls = (await usage()) - initial;
	console.log(
		"first/saved ms, completion, reasoning, finish, calls",
		first,
		elapsed,
		turn.completion_tokens,
		turn.reasoning_tokens,
		turn.finish_reason,
		calls,
	);
	expect(calls).toBe(1);
	expect(turn.question).toBe(question);
	expect(turn.model).toBe(model);
	expect(turn.answer.trim().length).toBeGreaterThan(0);
	expect(turn.answer).not.toContain("<think>");
	expect(turn.finish_reason).toBe(limited ? "length" : "stop");
	await page.reload();
	await expect(page.locator("article .answer")).toBeVisible();
	expect(await history()).toEqual([turn]);
	if (limited) {
		await expect(
			page.getByText("Incomplete answer", { exact: true }),
		).toBeVisible();
		await expect(
			page.getByRole("button", { name: "Continue answer" }),
		).toBeEnabled();
		await expect(page.getByTitle("Regenerate")).toBeEnabled();
	} else {
		await expect(
			page.getByText("Incomplete answer", { exact: true }),
		).toHaveCount(0);
		expect(turn.answer).toMatch(/collision/i);
		expect(turn.answer).toMatch(/schema|table|primary key/i);
		expect(turn.answer).toMatch(/trade.?off|drawback|disadvantage/i);
		expect(turn.answer.split("```").length % 2).toBe(1);
	}
	expect((await usage()) - initial).toBe(1);
});
