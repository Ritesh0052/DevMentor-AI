import { test, expect } from "@playwright/test";
test("local navigation, settings and persistence", async ({ page }) => {
	await page.goto("/");
	await expect(page.getByText("Start a conversation")).toBeVisible();
	await page.screenshot({ path: "../.local/home.png", fullPage: true });
	await page.getByTitle("Theme").click();
	await expect(page.locator(".shell")).toHaveClass(/dark/);
	await page.reload();
	await expect(page.locator(".shell")).toHaveClass(/dark/);
	await page.locator("nav").getByText("Performance").click();
	await expect(
		page.getByText("Complete an interview", { exact: false }),
	).toBeVisible();
	await page.setViewportSize({ width: 390, height: 844 });
	await page.getByTitle("Menu").click();
	await page.locator("nav").getByText("Knowledge base").click();
	await expect(
		page.getByText("No documents yet.", { exact: false }),
	).toBeVisible();
});
test("live local chat, reload and cited Q&A", async ({ page }) => {
	test.skip(!process.env.LIVE_OLLAMA);
	await page.goto("/chat");
	await page
		.getByPlaceholder("Message DevMentor…")
		.fill("Return only the number equal to two plus two.");
	await page.getByTitle("Send").click();
	await expect(page.locator("article .answer")).toContainText("4", {
		timeout: 120000,
	});
	await page.reload();
	await expect(page.locator("article .answer")).toContainText("4");
	await page.locator("nav").getByText("Knowledge base").click();
	await page
		.locator("input[type=file]")
		.setInputFiles("../sample_documents/devcore.md");
	await page.getByRole("checkbox").check();
	await page.getByPlaceholder("Search selected documents").fill("sick leave");
	await page.getByText("Search content", { exact: true }).click();
	await expect(page.locator("details summary").first()).toContainText(
		"devcore.md",
	);
	await page.getByText(/Ask about 1/).click();
	await page
		.getByPlaceholder("Message DevMentor…")
		.fill("How many sick leaves do I get?");
	await page.getByTitle("Send").click();
	await expect(page.locator("article .answer")).toContainText("10 days", {
		timeout: 150000,
	});
	await expect(page.locator("article summary")).toContainText("devcore.md");
	await page.reload();
	await expect(page.getByText(/1 selected/)).toBeVisible();
	await page.getByText("New chat").click();
	await page
		.getByPlaceholder("Message DevMentor…")
		.fill("Write a long explanation of arrays.");
	await page.getByTitle("Send").click();
	await page.getByTitle("Stop").click();
	await expect(page.getByTitle("Send")).toBeVisible();
	await expect(page.locator("article")).toHaveCount(0);
});

test("live interview and saved report", async ({ page }) => {
	test.skip(!process.env.LIVE_OLLAMA);
	test.setTimeout(420000);
	await page.goto("/studio");
	await page.getByLabel("Questions", { exact: true }).fill("1");
	await page.getByText("Start interview", { exact: true }).click();
	await page.getByText("pause", { exact: true }).click({ timeout: 175000 });
	await page.getByText("Resume interview").click();
	await page
		.getByPlaceholder("Your answer")
		.fill(
			"I would check the requirements and test the boundary conditions first.",
		);
	await page.getByText("Submit answer").click();
	await expect(page.getByText("Reference answer", { exact: true })).toBeVisible(
		{ timeout: 200000 },
	);
	await page.getByText("Performance history").click();
	await expect(page.getByText("Score history")).toBeVisible();
});

test("MCP discovery and disable", async ({ page }) => {
	await page.goto("/tools");
	await expect(page.getByText("Packaged stdio")).toBeVisible();
	const enable = page.getByRole("checkbox", { name: /MCP/ });
	await enable.check();
	await expect(enable).toBeChecked();
	await expect(
		page.getByText("mcp_local_text_metrics", { exact: true }),
	).toBeVisible({ timeout: 40000 });
	await enable.uncheck();
	await expect(enable).not.toBeChecked();
	await expect(
		page.getByText("mcp_local_text_metrics", { exact: true }),
	).toHaveCount(0);
});
test("live resume review and correction", async ({ page }) => {
	test.skip(!process.env.LIVE_OLLAMA);
	await page.goto("/studio");
	await page
		.locator("input[type=file]")
		.setInputFiles("../sample_resumes/student.md");
	const skills = page.getByRole("textbox", { name: "skills", exact: true });
	await expect(skills).toHaveValue(/Python/, { timeout: 195000 });
	await skills.fill("Python\nSQL");
	await page.getByText("Save and select").click();
	await expect(skills).toHaveCount(0);
	await page.reload();
	await page.getByRole("button", { name: "Review", exact: true }).click();
	await expect(skills).toHaveValue("Python\nSQL");
});
