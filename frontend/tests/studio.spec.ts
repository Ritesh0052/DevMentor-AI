import { expect, test, type Page } from "@playwright/test";

const fast = "openai/gpt-oss-20b",
	advanced = "openai/gpt-oss-120b";
async function snap(page: Page, name: string) {
	await expect
		.poll(() =>
			page.evaluate(
				() => document.documentElement.scrollWidth <= window.innerWidth,
			),
		)
		.toBe(true);
	await page.screenshot({
		path: "../.local/studio-" + name + ".png",
		fullPage: true,
	});
}
async function click(page: Page, name: string) {
	const response = page.waitForResponse(
		(r) => r.url().includes("/api/studio") && r.request().method() === "POST",
	);
	await page.getByRole("button", { name, exact: true }).click();
	const result = await response;
	expect(result.ok()).toBeTruthy();
	const b = (await result.json()).body;
	console.log(
		name,
		JSON.stringify({
			metrics: b.metrics,
			question: b.current?.question,
			level: b.current?.level,
			score: b.rounds.at(-1)?.score,
			review: b.rounds.at(-1)?.review,
			error: b.error,
		}),
	);
	expect(b.error).toBeFalsy();
	return b;
}
async function finish(page: Page) {
	page.once("dialog", (d) => d.accept());
	const b = await click(page, "End interview");
	await page.reload();
	await expect(
		page.getByRole("heading", { name: "Interview report" }),
	).toBeVisible();
	await expect(page.locator(".studio-score").first()).toContainText(
		b.report.overall === null ? "No scored answers" : String(b.report.overall),
	);
}
test.beforeEach(async ({ page }) => {
	test.skip(process.env.LIVE_GROQ !== "1");
	const prefs = await (await page.request.get("/api/settings")).json();
	await page.request.put("/api/settings", {
		data: {
			...prefs,
			provider: "groq",
			groq_consent: true,
			model: fast,
			theme: "light",
		},
	});
	await page.goto("/studio");
});
test("AI ML adaptive Practice", async ({ page }) => {
	await page
		.getByLabel("Target role")
		.fill("ML engineer specializing in overfitting and generalization");
	await page.getByRole("button", { name: "Python", exact: true }).click();
	await page
		.getByRole("button", { name: "Machine Learning", exact: true })
		.click();
	await page.getByLabel("AI model").selectOption(advanced);
	await snap(page, "dashboard");
	await click(page, "Start interview");
	await click(page, "Pause");
	await page.reload();
	await click(page, "Resume interview");
	await snap(page, "practice");
	await click(page, "Hint");
	await page
		.getByPlaceholder("Your answer")
		.fill(
			"Overfitting means fitting noise or idiosyncrasies of training examples rather than generalizable signal. A high-capacity deep tree might memorize tiny leaves, with near-zero training error but a widening gap to higher validation error. Underfitting has high errors on both. Split first by entity or time as appropriate, fit preprocessing within each training fold to prevent leakage, and use cross-validation to estimate held-out performance. Compare learning curves and tune regularization on validation folds: an L2 penalty discourages large weights, reducing variance at a cost of possible bias. Early stopping when validation loss stops improving limits fitting noise. More representative data, dropout or pruning can also help. Reserve an untouched test set for final generalization estimates.",
		);
	const first = await click(page, "Submit answer");
	await expect(
		page.getByText("Reference answer", { exact: true }),
	).toBeVisible();
	expect(first.current.level).toBe(
		first.rounds[0].score >= 80
			? "Advanced"
			: first.rounds[0].score < 50
				? "Beginner"
				: "Intermediate",
	);
	await page
		.getByPlaceholder("Your answer")
		.fill(
			"The training score alone always guarantees perfect future performance. There is no need to validate.",
		);
	const second = await click(page, "Submit answer");
	expect(second.rounds[1].score).toBeLessThan(first.rounds[0].score);
	await finish(page);
	await snap(page, "report");
});
test("DSA code Simulation", async ({ page }) => {
	await page
		.getByLabel("Target role")
		.fill("Python developer specializing in binary search on sorted arrays");
	await page.getByRole("button", { name: "Python", exact: true }).click();
	await page
		.getByRole("button", {
			name: "Data Structures and Algorithms",
			exact: true,
		})
		.click();
	await page.getByLabel("Interview mode").selectOption("Simulation");
	await page.getByLabel("Difficulty").selectOption("Intermediate");
	await click(page, "Start interview");
	await page.getByTitle("Theme").click();
	await expect(page.locator(".shell")).toHaveClass(/dark/);
	await page.setViewportSize({ width: 390, height: 844 });
	await page
		.getByPlaceholder("Your answer")
		.fill(
			"def search(a, x):\n    lo, hi = 0, len(a)-1\n    while lo <= hi:\n        m = (lo+hi)//2\n        if a[m] == x: return m\n        if a[m] < x: lo = m+1\n        else: hi = m-1\n    return -1\nSorted order means a possible target remains in the inclusive interval, which halves every iteration. O(log n) time, O(1) extra space.",
		);
	await snap(page, "mobile");
	const result = await click(page, "Submit answer");
	expect(result.rounds[0].score).toBeUndefined();
	await expect(page.getByText("Reference answer", { exact: true })).toHaveCount(
		0,
	);
	await expect(
		page.getByRole("button", { name: "Hint", exact: true }),
	).toHaveCount(0);
	await finish(page);
	await expect(
		page.getByText("Reference answer", { exact: true }),
	).toBeVisible();
});
test("Resume project", async ({ page }) => {
	await page.getByLabel("Interview type").selectOption("Resume");
	await page
		.locator("input[type=file]")
		.setInputFiles("../sample_resumes/student.md");
	await page
		.getByRole("textbox", { name: "skills", exact: true })
		.fill("Python\nSQLite\nReact");
	await page.getByText("Save and select").click();
	await page.getByLabel("AI model").selectOption(advanced);
	await click(page, "Start interview");
	await page
		.getByPlaceholder("Your answer")
		.fill(
			"I implemented the FastAPI endpoint for the Study Timer. React sends elapsed seconds and an idempotency key. A unique constraint prevents double inserts on retries. SQLite suits one local writer. I tested duplicate submissions and negative durations with an isolated database.",
		);
	await click(page, "Submit answer");
	await finish(page);
});
test("Job requirements", async ({ page }) => {
	await page.getByLabel("Interview type").selectOption("Job description");
	await page
		.getByLabel("Paste job description")
		.fill(
			"Role: Database engineer\nRequired: SQL, PostgreSQL\nResponsibilities: Diagnose slow queries\nTopics: Index design, Query planning",
		);
	await page.getByText("Extract requirements").click();
	await page.getByLabel("I reviewed").check();
	await click(page, "Start interview");
	await page
		.getByPlaceholder("Your answer")
		.fill(
			"I would compare EXPLAIN ANALYZE plans on representative data, checking actual rows and buffers. For equality on tenant and range on time use a composite B-tree (tenant_id, created_at) to seek one tenant then scan only the requested range. Indexes cost storage and extra writes. Low selectivity may favor sequential scans.",
		);
	await click(page, "Submit answer");
	await finish(page);
});
