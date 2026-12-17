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
