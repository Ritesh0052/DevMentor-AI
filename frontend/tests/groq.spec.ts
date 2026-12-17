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

test("Stage 2 technical sample", async ({ page }) => {
	test.skip(process.env.LIVE_MENTOR !== "1");
	const prefs = await (await page.request.get("/api/settings")).json();
	const fast = "openai/gpt-oss-20b";
	const advanced = "openai/gpt-oss-120b";
	expect(
		(
			await page.request.put("/api/settings", {
				data: { ...prefs, provider: "groq", model: fast, groq_consent: true },
			})
		).ok(),
	).toBeTruthy();
	await page.setViewportSize({ width: 1440, height: 900 });
	await page.goto("/");
	await expect(page.getByTitle("Send")).toBeVisible();
	await page.screenshot({ path: "../.local/mentor-light.png" });
	const usage = async (model: string) =>
		(await (await page.request.get("/api/usage")).json())[model].attempts;
	for (const [topic, question, model] of [
		[
			"oop",
			"Contrast overriding and overloading in Java with one example of each. When is each resolved?",
			fast,
		],
		[
			"dsa",
			"How do I find a pair of distinct indices that sum to a target in an unsorted array? Explain duplicate handling and time and space costs.",
			fast,
		],
		[
			"python",
			"Debug this Python function. Show a fixed Python code block and a small regression test. Keep it concise.\n\ndef add(x, items=[]):\n    items.append(x)\n    return items",
			fast,
		],
		[
			"sql",
			"Explain LEFT JOIN vs INNER JOIN with a tiny example including an unmatched row and a NULL.",
			fast,
		],
		[
			"design",
			"Design an idempotent order creation API for concurrent retries. Cover keys, atomicity, conflicting payloads and lost responses. Keep it under 220 words.",
			advanced,
		],
	]) {
		if (topic !== "oop")
			await page.getByText("New chat", { exact: true }).click();
		const models = page.getByLabel("Model", { exact: true });
		if (model === advanced) await models.selectOption(model);
		await expect(models).toHaveValue(model);
		const count = await usage(model);
		await page.getByPlaceholder("Message DevMentor…").fill(question);
		const t = Date.now();
		await page.getByTitle("Send").click();
		await expect(page.locator(".thread .answer").first()).toHaveText(/\S/, {
			timeout: 43000,
		});
		const first = Date.now() - t;
		await expect(page.locator("article .answer")).toBeVisible({
			timeout: 43000,
		});
		const total = Date.now() - t;
		const start = Date.now();
		const turns = await (
			await page.request.get(
				"/api/chat/" + new URL(page.url()).searchParams.get("id"),
			)
		).json();
		const history = Date.now() - start;
		const calls = (await usage(model)) - count;
		expect(turns).toHaveLength(1);
		const [turn] = turns;
		console.log(
			topic,
			first,
			total,
			history,
			calls,
			turn.completion_tokens,
			turn.reasoning_tokens,
			turn.finish_reason,
		);
		console.log(JSON.stringify(turn.answer));
		expect(turn.question).toBe(question);
		expect(turn.model).toBe(model);
		expect(turn.finish_reason).toBe("stop");
		expect(calls).toBe(1);
		if (topic === "python") {
			await expect(page.locator(".code .language").first()).toContainText(
				/python/i,
			);
			await page.locator(".thread").evaluate((el) => {
				el.scrollTop = 0;
			});
			await page.screenshot({ path: "../.local/mentor-python.png" });
		}
	}
});
