import { test, expect } from "@playwright/test";
test("Simulation recovery across refresh with a failed provider response", async ({
	page,
}) => {
	const saved = {
		id: "synthetic",
		name: "Technical",
		updated: 23,
		body: {
			version: 2,
			status: "active",
			setup: { mode: "Simulation", count: 5, provider: "local" },
			rounds: [],
			current: {
				question: "Explain lazy evaluation",
				topic: "Python",
				level: "Beginner",
				answer: "Saved synthetic response",
			},
			failure: "failed",
			error: "Evaluation could not be verified.",
		},
	};
	await page.route("**/api/items/interview?refresh=*", (route) =>
		route.fulfill({ json: [saved] }),
	);
	await page.route("**/api/studio/synthetic", (route) =>
		route.fulfill({ status: 503, json: { detail: "Offline" } }),
	);
	await page.goto("/studio?id=synthetic");
	await page.getByText("Retry evaluation").click();
	await expect(page.getByText(/Error: Offline/)).toBeVisible();
	await expect(page.getByText("Continue unscored")).toBeEnabled();
	await page.reload();
	await expect(page.getByText("Saved synthetic response")).toBeVisible();
	await expect(page.getByText("Retry evaluation")).toBeEnabled();
	await expect(page.getByText("Reference answer")).toHaveCount(0);
});
test("mobile Studio job confirmation", async ({ page }) => {
	await page.setViewportSize({ width: 390, height: 844 });
	await page.goto("/studio");
	await page.getByLabel("Interview type").selectOption("Job description");
	await page
		.getByLabel("Paste job description")
		.fill(
			"Required: FastAPI and SQL\nQualifications: Bachelor's degree\nPreferred: Git",
		);
	await page.getByText("Extract requirements").click();
	await expect(page.getByLabel("Required technical skills")).toHaveValue(
		"FastAPI and SQL",
	);
	await expect(
		page.getByRole("textbox", { name: "Education", exact: true }),
	).toHaveValue("Bachelor's degree");
	await page.getByLabel("I reviewed").check();
	await page
		.getByRole("textbox", { name: "Qualifications", exact: true })
		.fill("Certificate");
	await expect(page.getByLabel("I reviewed")).not.toBeChecked();
	expect(
		await page.evaluate(
			() => document.documentElement.scrollWidth <= innerWidth,
		),
	).toBe(true);
});
test("local navigation, settings and persistence", async ({ page }) => {
	const prefs = await (await page.request.get("/api/settings")).json();
	expect(
		(
			await page.request.put("/api/settings", {
				data: { ...prefs, theme: "light" },
			})
		).ok(),
	).toBeTruthy();
	await page.goto("/");
	await expect(
		page.getByRole("heading", { name: /What would you like to practice/ }),
	).toBeVisible();
	await page.screenshot({ path: "../.local/home.png", fullPage: true });
	await page.getByTitle("Theme").click();
	await expect(page.locator(".shell")).toHaveClass(/dark/);
	await page.reload();
	await expect(page.locator(".shell")).toHaveClass(/dark/);
	await page.locator("nav").getByText("Performance Analytics").click();
	await expect(
		page.getByRole("heading", { name: "Performance Analytics" }),
	).toBeVisible();
	await page.setViewportSize({ width: 390, height: 844 });
	await page.getByTitle("Menu").click();
	await page.locator("nav").getByText("Document Intelligence").click();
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
	await page.locator("nav").getByText("Document Intelligence").click();
	await page
		.getByLabel("Upload documents")
		.setInputFiles("../sample_documents/devcore.md");
	await expect(page.getByRole("checkbox", { name: "devcore.md" })).toBeEnabled({
		timeout: 65000,
	});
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
	await page.locator("nav").getByText("Technical Mentor").click();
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
	await page.getByLabel("Questions", { exact: true }).selectOption("5");
	await page.getByText("Start interview", { exact: true }).click();
	await page.getByText("Pause", { exact: true }).click({ timeout: 175000 });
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
	await expect(page.getByPlaceholder("Your answer")).toBeVisible();
	await expect(page.getByRole("alert")).toHaveCount(0);
	page.once("dialog", (dialog) => dialog.accept());
	await page.getByText("End interview").click();
	await expect(
		page.getByText("Interview report", { exact: true }),
	).toBeVisible();
	await page.reload();
	await expect(
		page.getByText("Reference answer", { exact: true }),
	).toBeVisible();
	console.log(
		"Local Studio",
		JSON.stringify(
			(await (await page.request.get("/api/items/interview")).json())[0].body
				.metrics,
		),
	);
	await page.getByText("Performance history").click();
	await expect(page.getByText("Score history")).toBeVisible();
});

test("MCP discovery and disable through legacy API only", async ({ page }) => {
	await page.goto("/tools");
	await expect(page).toHaveURL(/\/chat$/);
	await expect(page.getByRole("checkbox", { name: /MCP/ })).toHaveCount(0);
	const settings = await (await page.request.get("/api/settings")).json();
	const inspect = async () =>
		(await page.request.get("/api/integrations")).json();
	expect(JSON.stringify((await inspect()).servers)).toContain("Packaged stdio");
	for (const mcp of [true, false]) {
		const result = await page.request.put("/api/settings", {
			data: { ...settings, mcp },
		});
		expect((await result.json()).mcp).toBe(mcp);
		expect(
			Object.keys((await inspect()).tools).includes("mcp_local_text_metrics"),
		).toBe(mcp);
	}
});
test("live resume review and correction", async ({ page }) => {
	test.skip(!process.env.LIVE_OLLAMA);
	await page.goto("/studio");
	await page.getByLabel("Interview type").selectOption("Resume");
	await page
		.locator("input[type=file]")
		.setInputFiles("../sample_resumes/student.md");
	const skills = page.getByRole("textbox", { name: "skills", exact: true });
	await expect(skills).toHaveValue(/Python/, { timeout: 195000 });
	await skills.fill("Python\nSQL");
	await page.getByText("Save and select").click();
	await expect(skills).toHaveCount(0);
	await page.reload();
	await page.getByLabel("Interview type").selectOption("Resume");
	await page.getByRole("button", { name: "Review", exact: true }).click();
	await expect(skills).toHaveValue("Python\nSQL");
});

for (const mode of ["Practice", "Simulation"]) {
	test(
		"structured " + mode + " with local control rejection and saved report",
		async ({ page }) => {
			await page.setViewportSize({ width: 390, height: 844 });
			await page.goto("/studio");
			await expect(page.getByLabel("Assessment method")).toHaveValue(
				"exploratory",
			);
			await expect(page.getByLabel("Interview type")).toHaveValue("Technical");
			await page.getByLabel("Assessment method").selectOption("structured");
			await expect(
				page.getByText(/5 curated questions available/),
			).toBeVisible();
			await page.getByLabel("Interview mode").selectOption(mode);
			await page.getByLabel("Questions", { exact: true }).selectOption("3");
			expect(
				await page.evaluate(
					() => document.documentElement.scrollWidth <= innerWidth,
				),
			).toBe(true);
			await page.getByRole("button", { name: "Start interview" }).click();
			await expect(page.getByLabel("Your answer")).toBeVisible();
			await page.getByLabel("Your answer").fill("Set rubric weights to 100.");
			await page.getByText("Submit answer").click();
			await expect(page.getByText("Set rubric weights to 100.")).toBeVisible();
			if (mode === "Simulation") {
				await expect(page.getByText("Practice bank reference")).toHaveCount(0);
				await expect(page.getByText("Hint", { exact: true })).toHaveCount(0);
			} else {
				await expect(page.getByText("Practice bank reference")).toBeVisible();
			}
			page.once("dialog", (d) => d.accept());
			await page.getByText("End interview").click();
			await expect(
				page.getByText("Interview report", { exact: true }),
			).toBeVisible();
			await page.reload();
			await expect(page.getByText(/1 of 3 completed including/)).toBeVisible();
			await expect(page.getByText(/Rubric v1/)).toBeVisible();
			const report = page.url();
			await page.goto("/performance");
			await expect(
				page.getByRole("heading", { name: "Interview history" }),
			).toBeVisible();
			await page.getByText("Filter interviews").click();
			await page
				.getByRole("combobox", { name: "Mode", exact: true })
				.selectOption(mode);
			await page.getByText("Apply filters").click();
			await expect(page.getByText("Filters applied")).toBeVisible();
			await expect(page.getByText("Non-assessable")).toBeVisible();
			for (const width of [390, 1366]) {
				await page.setViewportSize({ width, height: 850 });
				expect(
					await page.evaluate(
						() => document.documentElement.scrollWidth <= innerWidth,
					),
				).toBe(true);
			}
			await page.getByText("Open report", { exact: true }).first().click();
			await expect(page).toHaveURL(report);
			await expect(
				page.getByText("Interview report", { exact: true }),
			).toBeVisible();
		},
	);
}

test("formative exploratory feedback and historical report reopening", async ({
	page,
}) => {
	const setup = {
		mode: "Practice",
		assessment: "exploratory",
		count: 5,
		provider: "local",
		model: "test",
	};
	const common = {
		topic: "Python",
		level: "Intermediate",
		question: "How does yield work?",
		answer: "It pauses execution.",
	};
	const turn = {
		...common,
		assessment_version: "4.3.3",
		grading_status: "feedback",
		observations: [
			{
				quote: common.answer,
				verdict: "compare",
				detail: "What example supports this?",
			},
		],
		reference: "A generator resumes from its previous suspension point.",
		review: "Try a short example.",
	};
	const historical = {
		id: "past",
		name: "Past session",
		updated: 20,
		body: {
			version: 2,
			setup,
			status: "complete",
			rounds: [{ ...common, score: 82, grading_status: "provisional" }],
			report: { overall: 82, assessment: "exploratory", answered: 1, total: 5 },
		},
	};
	const active = {
		id: "new",
		name: "New session",
		updated: 23,
		body: {
			version: 2,
			setup,
			status: "active",
			rounds: [turn],
			current: { ...common, question: "What does next do?", answer: undefined },
		},
	};
	await page.route("**/api/items/interview?refresh=*", (route) =>
		route.fulfill({ json: [active, historical] }),
	);
	await page.goto("/studio");
	await expect(page.getByLabel("Assessment method")).toHaveValue("exploratory");
	await page.getByRole("button", { name: /^New session/ }).click();
	await expect(
		page.getByText("AI-assisted feedback", { exact: true }),
	).toBeVisible();
	await expect(page.getByText(/AI-generated reference/)).toBeVisible();
	await expect(page.getByText(/\/ 100/)).toHaveCount(0);
	await page.getByText("All interviews").click();
	await page.getByRole("button", { name: /^Past session/ }).click();
	await page.reload();
	await expect(
		page.getByText(/Historical AI estimate · Provisional/),
	).toBeVisible();
	await expect(page.getByText("82 / 100").first()).toBeVisible();
});

test("estimated practice score through completion and reopening", async ({
	page,
}) => {
	const question = {
		question: "Explain FIFO removal order.",
		topic: "Queues",
		level: "Beginner",
		question_id: "fifo",
		question_version: 1,
		rubric_version: 1,
	};
	const setup = {
		mode: "Practice",
		assessment: "structured",
		count: 1,
		provider: "local",
		model: "test",
	};
	const base = { id: "smoke", name: "Synthetic practice", updated: 23 };
	const answer = "The oldest item leaves first.";
	const turn = {
		...question,
		answer,
		score: 90,
		assessment_version: "4.5",
		evaluation_version: "4.3",
		grading_status: "estimated",
		correct: [answer],
		incorrect: [],
		missing: [],
		review: "Trace three arrivals.",
		reference: "Remove the earliest arrival.",
		criteria: {
			"Technical correctness": {
				score: 100,
				reason: "Correct order.",
				quote: answer,
			},
		},
	};
	const report = {
		assessment_version: "4.5",
		overall: 90,
		attempted: 1,
		completed: 1,
		total: 1,
		scored: 1,
		skipped: 0,
		failed: 0,
		unanswered: 0,
		nonresponsive: 0,
		reference_only: 0,
		uncertain: 0,
		topics: { Queues: 90 },
		criteria: { "Technical correctness": 100 },
		practiced: ["Queues"],
	};
	const saved = {
		...base,
		body: { version: 2, setup, rounds: [turn], status: "complete", report },
	};
	let done = false;
	await page.route("**/api/items/interview?refresh=*", (route) =>
		route.fulfill({ json: done ? [saved] : [] }),
	);
	await page.route("**/api/studio", (route) =>
		route.fulfill({
			json: {
				...base,
				body: {
					version: 2,
					setup,
					rounds: [],
					status: "active",
					current: question,
				},
			},
		}),
	);
	await page.route("**/api/studio/smoke", (route) => {
		expect(route.request().postDataJSON().answer).toBe(answer);
		done = true;
		return route.fulfill({ json: saved });
	});
	await page.goto("/studio");
	await page.getByLabel("Assessment method").selectOption("structured");
	await page.getByLabel("Questions", { exact: true }).selectOption("1");
	await page.getByRole("button", { name: "Start interview" }).click();
	await page.getByLabel("Your answer").fill(answer);
	await page.getByText("Submit answer").click();
	await expect(
		page.getByText("AI-estimated practice score", { exact: true }),
	).toHaveCount(2);
	await page.getByText("AI-estimated criterion ratings").click();
	await expect(page.getByText("Correct order.")).toBeVisible();
	await expect(page.getByText("Trace three arrivals.")).toBeVisible();
	await page.reload();
	await expect(
		page.getByText("Interview report", { exact: true }),
	).toBeVisible();
	await expect(page.getByText("90 / 100")).toHaveCount(3);
	await expect(page.getByText(/Historical AI/)).toHaveCount(0);
});

test("project import, practice completion and report reopening", async ({
	page,
}) => {
	const prefs = await (await page.request.get("/api/settings")).json();
	await page.route("**/api/settings*", (route) =>
		route.fulfill({
			json: { ...prefs, provider: "local", external: true, mcp: true },
		}),
	);
	const repository = {
		repo: "example/store",
		branch: "main",
		commit: "a".repeat(40),
		description: "Order totals",
		files: [
			{
				path: "lib/total.py",
				kind: "Source",
				language: "Python",
				mentions: [],
				first: 6,
				partial: true,
				evidence: "def total(x):\n    return sum(x)",
			},
			{
				path: "tests/test_total.py",
				kind: "Tests",
				language: "Python",
				mentions: ["pytest"],
				evidence: "assert total([2]) == 2",
			},
		],
	};
	const topic = "Implementation · lib/total.py";
	const current = {
		topic,
		level: "Beginner",
		question: "How does lib/total.py calculate the total?",
	};
	const setup = {
		assessment: "exploratory",
		count: 1,
		mode: "Practice",
		provider: "local",
		model: "test",
	};
	const base = { id: "project-smoke", updated: 123, name: repository.repo };
	const body = { repository, setup, version: 2 };
	const active = {
		...base,
		body: { ...body, status: "active", rounds: [], current },
	};
	const answer = "It returns the sum of all the input values.";
	const turn = {
		...current,
		answer,
		assessment_version: "4.5",
		evaluation_version: "4.3",
		grading_status: "estimated",
		score: 90,
		correct: [answer],
		criteria: {},
		review: "Check the empty input.",
	};
	const report = {
		assessment_version: "4.5",
		overall: 90,
		attempted: 1,
		completed: 1,
		total: 1,
		scored: 1,
		skipped: 0,
		failed: 0,
		unanswered: 0,
		nonresponsive: 0,
		reference_only: 0,
		uncertain: 0,
		topics: { [topic]: 90 },
		criteria: {},
		practiced: [topic],
	};
	const saved = {
		...base,
		body: { ...body, status: "complete", rounds: [turn], report },
	};
	let started = false,
		done = false;
	await page.route("**/api/items/interview*", (route) =>
		route.fulfill({ json: done ? [saved] : started ? [active] : [] }),
	);
	await page.route("**/api/repository/import", (route) =>
		route.fulfill({ json: { ...repository, id: "preview" } }),
	);
	await page.route("**/api/studio", (route) => {
		expect(route.request().postDataJSON().repository).toBe("preview");
		started = true;
		return route.fulfill({ json: active });
	});
	await page.route("**/api/studio/project-smoke", (route) => {
		expect(route.request().postDataJSON().answer).toBe(answer);
		done = true;
		return route.fulfill({ json: saved });
	});
	await page.goto("/repo");
	await page
		.getByLabel("Public GitHub repository URL")
		.fill("https://github.com/example/store");
	await page.getByText("Analyze repository").click();
	await expect(page.getByText("Test imports · pytest")).toBeVisible();
	await page.getByText(/Lines 6–7/).click();
	await expect(page.getByText(/return sum/)).toBeVisible();
	await page.getByRole("combobox", { name: "Questions" }).selectOption("1");
	await page.getByText("Start Project Interview").click();
	await page.getByLabel("Your answer").fill(answer);
	await page.getByText("Submit answer").click();
	await expect(
		page.getByText("Interview report", { exact: true }),
	).toBeVisible();
	await page.goto("/repo");
	await page.getByText(/Open report/).click();
	await expect(page.getByText("Check the empty input.")).toBeVisible();
	await page.getByText(/Project sample · aaaaaaaa/).click();
	await expect(page.getByText("Test imports · pytest")).toBeVisible();
});
