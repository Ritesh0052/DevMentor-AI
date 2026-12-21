import { test, expect, type Page } from "@playwright/test";
import type { Turn } from "../src/api";
test.use({ actionTimeout: 10000 });
async function fits(page: Page) {
	expect(
		await page.evaluate(
			() =>
				document.documentElement.scrollWidth <= innerWidth &&
				document.documentElement.scrollHeight <= innerHeight,
		),
	).toBe(true);
	await expect(page.getByPlaceholder("Message DevMentor…")).toBeInViewport();
}
test("five areas, mobile navigation, themes, drafts and conversation lifecycle", async ({
	page,
}) => {
	await page.setViewportSize({ width: 1440, height: 900 });
	await page.goto("/");
	await expect(page).toHaveURL(/\/chat$/);
	const nav = page.locator("nav a");
	await expect(nav).toHaveText([
		"Technical Mentor",
		"Document Intelligence",
		"Interview Studio",
		"GitHub Project Interviewer",
		"Performance Analytics",
	]);
	for (const [i, path] of [
		"chat",
		"library",
		"studio",
		"repo",
		"performance",
	].entries()) {
		await nav.nth(i).click();
		await expect(page).toHaveURL(new RegExp("/" + path + "$"));
		await expect(page.locator("h1").first()).toBeVisible();
	}
	await page.goto("/code");
	await expect(page).toHaveURL(/\/chat$/);
	await page.getByTitle("Collapse history").click();
	await expect(page.locator("aside")).toHaveCount(0);
	await page.getByTitle("Open history").click();
	const item = await (
		await page.request.post("/api/chat", {
			data: { name: "An older conversation" },
		})
	).json();
	await page.reload();
	await page.getByText("An older conversation").click();
	await expect(page.getByTitle("Rename")).toBeEnabled();
	await expect(page).toHaveURL(new RegExp("id=" + item.id));
	const input = page.getByPlaceholder("Message DevMentor…");
	await input.fill("Draft for one thread");
	await expect(input).toHaveValue("Draft for one thread");
	page.once("dialog", (dialog) =>
		dialog.accept("Algorithm practice " + "x".repeat(75)),
	);
	await page.getByTitle("Rename").click();
	const row = page
		.locator(".records button")
		.filter({ hasText: "Algorithm practice" });
	await expect(row).toBeVisible();
	await page.getByText("New chat", { exact: true }).click();
	await expect(input).toHaveValue("");
	const search = page.getByPlaceholder("Search chats");
	await search.fill("missing xyz");
	await expect(row).toHaveCount(0);
	await search.fill("ALGORITHM");
	await row.click();
	await expect(input).toHaveValue("Draft for one thread");
	await fits(page);
	page.once("dialog", (dialog) => dialog.dismiss());
	await page.getByTitle("Delete").click();
	await expect(row).toBeVisible();
	page.once("dialog", (dialog) => dialog.accept());
	await page.getByTitle("Delete").click();
	await expect(row).toHaveCount(0);
	expect((await page.request.get("/api/chat/" + item.id)).ok()).toBe(false);
	await page.getByTitle("Theme").click();
	await expect(page.locator(".shell")).toHaveClass(/dark/);
	await page.reload();
	await expect(page.locator(".shell")).toHaveClass(/dark/);
	await page.screenshot({ path: "../.local/mentor-dark.png" });
	await page.setViewportSize({ width: 390, height: 844 });
	await page.getByTitle("Collapse history").click();
	await page.getByTitle("Open history").click();
	await expect(search).toBeVisible();
	await page.getByTitle("Collapse history").click();
	await fits(page);
	await page.screenshot({ path: "../.local/mentor-mobile.png" });
	await page.getByRole("button", { name: /Debug Python/ }).click();
	await expect(input).toHaveValue(/Python/);
	await page.getByTitle("Theme").click();
	await expect(page.locator(".shell")).toHaveClass(/light/);
});
test("scripted Groq stream, code, retry, continuation, cancellation and export", async ({
	page,
	context,
}) => {
	await context.grantPermissions(["clipboard-read", "clipboard-write"]);
	const model = "openai/gpt-oss-20b";
	const prefs = await (await page.request.get("/api/settings")).json();
	await page.route("**/api/settings", (r) =>
		r.fulfill({
			json: { ...prefs, provider: "groq", groq_consent: true, model },
		}),
	);
	await page.route("**/api/ready", async (r) =>
		r.fulfill({ json: { ...(await (await r.fetch()).json()), groq: true } }),
	);
	const { id } = await (
		await page.request.post("/api/chat", { data: { name: "Debug practice" } })
	).json();
	const turns: Turn[] = [];
	let calls = 0;
	const answer =
		"**Review**\n\n```python\ndef hello():\n    return 42 # " +
		"x".repeat(200) +
		"\n```\n" +
		"\n\nExplanation".repeat(50);
	await page.route("**/api/chat/" + id, (route) =>
		route.fulfill({ json: turns }),
	);
	await page.route("**/api/chat/" + id + "/stream", async (route) => {
		const data = route.request().postDataJSON();
		expect(data.mentor).toBe(true);
		const event = (type: string, value: unknown) =>
			"data: " + JSON.stringify({ type, value }) + "\n\n";
		calls++;
		if (calls === 1)
			return route.fulfill({
				body: event("error", "Groq rate limit. Retry in 2 seconds."),
			});
		if (calls === 5) return route.abort();
		if (data.regenerate) turns.pop();
		const partial = calls === 2;
		turns.push({
			...data,
			answer,
			sources: [],
			finish_reason: partial ? "length" : "stop",
		});
		await route.fulfill({
			body:
				event("token", answer) +
				(partial ? event("incomplete", "limit") : "") +
				event("done", true),
		});
	});
	await page.goto("/chat?id=" + id);
	const input = page.getByPlaceholder("Message DevMentor…");
	await input.fill("Review");
	await input.press("Shift+Enter");
	await input.pressSequentially("this");
	await expect(input).toHaveValue("Review\nthis");
	const file = page.getByLabel("Attach source file");
	await file.setInputFiles({
		name: "test.exe",
		mimeType: "text/plain",
		buffer: Buffer.from("ignored"),
	});
	await expect(page.getByRole("alert")).toContainText("supported source");
	await file.setInputFiles({
		name: "example.py",
		mimeType: "text/plain",
		buffer: Buffer.from("print(42)"),
	});
	await expect(input).toHaveValue(/example.py\n```py\nprint/);
	await input.press("Enter");
	await expect(page.locator(".dock [role=alert]")).toContainText("rate limit");
	await expect(input).toHaveValue(/print/);
	await page.getByTitle("Send").click();
	await expect(
		page.getByText("Incomplete answer", { exact: true }),
	).toBeVisible();
	expect(calls).toBe(2);
	await expect(page.locator(".code .hljs-keyword").first()).toHaveText("def");
	await expect(page.locator("strong").first()).toHaveText("Review");
	await page.locator(".language button").click();
	await expect
		.poll(() => page.evaluate(() => navigator.clipboard.readText()))
		.toContain("return 42");
	await page.locator("article .row button").first().click();
	await expect
		.poll(() =>
			page.evaluate(async () =>
				(await navigator.clipboard.readText()).replaceAll("\r\n", "\n"),
			),
		)
		.toBe(answer);
	await page.getByRole("button", { name: "Continue answer" }).click();
	await expect(page.locator("article")).toHaveCount(2);
	expect(turns[1].question).toMatch(/^Continue/);
	await page.getByTitle("Regenerate").click();
	await expect.poll(() => calls).toBe(4);
	await expect(page.locator("article")).toHaveCount(2);
	const download = page.waitForEvent("download");
	await page.getByTitle("Export").click();
	expect((await download).suggestedFilename()).toBe("conversation.md");
	await page.setViewportSize({ width: 360, height: 750 });
	await page.getByTitle("Collapse history").click();
	await fits(page);
	await page.locator(".thread").evaluate((el) => {
		el.scrollTop = 0;
	});
	await page.getByTitle("Scroll to bottom").click();
	await expect(page.getByTitle("Scroll to bottom")).toHaveCount(0);
	await input.fill("retry me");
	await input.press("Enter");
	await expect(page.getByRole("alert")).toContainText("Connection failed");
	await page.route("**/api/chat/" + id + "/stream", async (route) => {
		await expect(page.getByTitle("New chat")).toBeDisabled();
		await expect(page.getByPlaceholder("Message DevMentor…")).toBeDisabled();
		await page.getByTitle("Stop").click();
		await route.abort();
	});
	await input.press("Enter");
	await expect(page.locator(".dock [role=status]")).toContainText(
		"Generation stopped",
	);
	await expect(input).toHaveValue("retry me");
	await expect(page.getByTitle("Send")).toBeEnabled();
});

test("stream follows new tokens until the reader scrolls up", async ({
	page,
}) => {
	const { id } = await (
		await page.request.post("/api/chat", { data: { name: "Stream sample" } })
	).json();
	await page.addInitScript(() => {
		const original = window.fetch;
		let count = 0;
		window.fetch = async (url, init) => {
			if (!String(url).endsWith("/stream")) return original(url, init);
			document.body.dataset.calls = String(++count);
			return new Response(
				new ReadableStream({
					start(controller) {
						const send = (value: string) =>
							controller.enqueue(
								new TextEncoder().encode(
									"data: " + JSON.stringify({ type: "token", value }) + "\n\n",
								),
							);
						send("Long answer\n\n".repeat(60));
						window.addEventListener(
							"sample-token",
							() => send("Next section\n\n".repeat(12)),
							{ once: true },
						);
						init?.signal?.addEventListener("abort", () =>
							controller.error(new Error("Stopped")),
						);
					},
				}),
			);
		};
	});
	await page.goto("/chat?id=" + id);
	const input = page.getByPlaceholder("Message DevMentor…");
	await input.fill("Trigger a sample answer");
	await expect(page.getByTitle("Send")).toBeEnabled();
	await input.evaluate((el) => {
		for (let i = 0; i < 2; i++)
			el.dispatchEvent(
				new KeyboardEvent("keydown", { key: "Enter", bubbles: true }),
			);
	});
	const thread = page.locator(".thread");
	await expect(thread).toContainText("Long answer");
	await expect
		.poll(() => thread.evaluate((el) => el.scrollTop))
		.toBeGreaterThan(500);
	await thread.evaluate((el) => {
		el.scrollTop = 40;
	});
	await expect(page.getByTitle("Scroll to bottom")).toBeVisible();
	await page.evaluate(() => window.dispatchEvent(new Event("sample-token")));
	await expect(thread).toContainText("Next section");
	expect(await thread.evaluate((el) => el.scrollTop)).toBe(40);
	await expect(page.locator("body")).toHaveAttribute("data-calls", "1");
	await expect(page.locator(".records button").first()).toBeDisabled();
	await page.getByTitle("Stop").click();
	await expect(page.getByTitle("Send")).toBeEnabled();
	await expect(page.locator("article")).toHaveCount(0);
});
