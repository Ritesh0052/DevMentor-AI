// @vitest-environment jsdom
import { fireEvent, render, cleanup } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, expect, it, vi } from "vitest";
import { Studio } from "./Studio";
import { request } from "./api";
const session = vi.hoisted(() => ({
	id: "test",
	name: "Technical",
	updated: 23,
	body: {
		version: 2,
		status: "active",
		setup: { mode: "Simulation", count: 5, provider: "groq" },
		rounds: [],
		current: {
			question: "Explain lazy evaluation",
			topic: "Python",
			level: "Beginner",
			answer: "<img src=x onerror=alert(1)>",
		},
	},
}));
vi.mock("./common", () => ({
	useApp: () => ({
		prefs: { provider: "groq", model: "fast", groq_consent: false },
		ready: { groq: true, groq_models: ["fast"] },
		busy: false,
		run: (fn: () => Promise<void>) => fn(),
	}),
	useData: (path: string) => [
		path === "/items/interview"
			? [session]
			: path === "/studio/options"
				? ["Python"]
				: [],
		vi.fn(),
		vi.fn(),
	],
}));
vi.mock("./api", () => ({ request: vi.fn(), date: () => "Today" }));
const original = structuredClone(session);
afterEach(() => {
	cleanup();
	Object.assign(session, structuredClone(original));
	vi.clearAllMocks();
	vi.restoreAllMocks();
});
it("preserves an ungraded Simulation answer as inert text and retries only its revision", async () => {
	const view = render(
		<MemoryRouter initialEntries={["/studio?id=test"]}>
			<Studio />
		</MemoryRouter>,
	);
	expect(view.getByText(session.body.current.answer)).toBeTruthy();
	expect(view.container.querySelector("img")).toBeNull();
	expect(view.queryByText("Reference answer")).toBeNull();
	expect(view.queryByText("Hint")).toBeNull();
	expect(view.queryByText("Submit answer")).toBeNull();
	vi.mocked(request).mockRejectedValueOnce(new Error("Offline"));
	fireEvent.click(view.getByText("Retry evaluation"));
	await view.findByText(/Offline/);
	expect(request).toHaveBeenCalledWith(
		"/studio/test",
		{ revision: 23, action: "retry", answer: "" },
		"POST",
		expect.anything(),
	);
	expect(view.getByText(session.body.current.answer)).toBeTruthy();
});
it("requires hosted consent and reviewed profile fields", () => {
	const view = render(
		<MemoryRouter>
			<Studio />
		</MemoryRouter>,
	);
	expect(
		view
			.getByRole("button", { name: "Start interview" })
			.hasAttribute("disabled"),
	).toBe(true);
	expect(view.getByText(/acknowledge data sharing/)).toBeTruthy();
	fireEvent.change(view.getByRole("combobox", { name: "Interview type" }), {
		target: { value: "Resume" },
	});
	fireEvent.click(view.getByText("Add manually"));
	const area = view.getByRole("textbox", { name: "skills" });
	fireEvent.change(area, { target: { value: "Java\nSQL" } });
	expect((area as HTMLTextAreaElement).value).toBe("Java\nSQL");
	expect(
		view
			.getByRole("button", { name: "Start interview" })
			.hasAttribute("disabled"),
	).toBe(true);
});

function openSession() {
	return render(
		<MemoryRouter initialEntries={["/studio?id=test"]}>
			<Studio />
		</MemoryRouter>,
	);
}
it("offers explicit unscored recovery and prevents duplicate retry actions", async () => {
	Object.assign(session.body, {
		failure: "failed",
		error: "Invalid structured response",
	});
	const v = openSession();
	expect(v.getByRole("alert").textContent).toContain("Invalid structured");
	vi.spyOn(window, "confirm").mockReturnValue(true);
	let reject!: (e: Error) => void;
	vi.mocked(request).mockImplementationOnce(
		() =>
			new Promise((_, fail) => {
				reject = fail;
			}),
	);
	fireEvent.click(v.getByText("Continue unscored"));
	expect(v.getByText("Retry evaluation").hasAttribute("disabled")).toBe(true);
	fireEvent.click(v.getByText("Retry evaluation"));
	expect(request).toHaveBeenCalledTimes(1);
	expect(request).toHaveBeenCalledWith(
		"/studio/test",
		{ revision: 23, action: "continue_unscored", answer: "" },
		"POST",
		expect.anything(),
	);
	reject(new Error("Disconnected"));
	await v.findByText(/Disconnected/);
	expect(v.getByText(session.body.current.answer)).toBeTruthy();
});
it("prevents duplicate submission and retains an unsaved draft after a connection error", async () => {
	session.body.current.answer = "";
	const v = openSession();
	const area = v.getByLabelText("Your answer") as HTMLTextAreaElement;
	fireEvent.change(area, { target: { value: "my draft" } });
	vi.mocked(request).mockRejectedValueOnce(new Error("Disconnected"));
	const submit = v.getByText("Submit answer");
	fireEvent.click(submit);
	fireEvent.click(submit);
	expect(submit.hasAttribute("disabled")).toBe(true);
	await v.findByText(/Disconnected/);
	expect(request).toHaveBeenCalledTimes(1);
	expect(area.value).toBe("my draft");
});
it("shows server-confirmed retry and pause states", async () => {
	Object.assign(session.body, { working: true, phase: "retrying" });
	const v = openSession();
	expect(v.getByText(/Automatic retry/)).toBeTruthy();
	expect(v.getByRole("progressbar").getAttribute("max")).toBe("5");
	v.unmount();
	Object.assign(session.body, { status: "paused", working: false });
	const paused = openSession();
	vi.mocked(request).mockRejectedValueOnce(new Error("Offline"));
	fireEvent.click(paused.getByText("Resume interview"));
	await paused.findByText(/Offline/);
	expect(request).toHaveBeenCalledWith(
		"/studio/test",
		{ revision: 23, action: "resume", answer: "" },
		"POST",
		expect.anything(),
	);
});
it("renders a scored report and separates failed answers and improvement", () => {
	Object.assign(session.body, {
		status: "complete",
		rounds: [
			{
				question: "First question",
				answer: "Retained",
				evaluation_failed: true,
			},
		],
		report: {
			overall: 77,
			topics: { Python: 77 },
			criteria: { Reasoning: 77 },
			answered: 1,
			failed: 1,
			skipped: 0,
			unanswered: 3,
			hints: 0,
			improved: [{ concept: "iteration", previous: 1, question: 3 }],
			study_plan: [
				{
					topic: "Python",
					weakness: "iteration",
					priority: "High",
					difficulty: "Beginner",
					action: "Trace the loop",
					exercise: "Change a boundary",
					target: "Check both outcomes",
					reason: "Missing boundary",
				},
			],
		},
	});
	const v = openSession();
	expect(v.getByText(/Historical report/)).toBeTruthy();
	expect(v.getByText(/1 unscored/)).toBeTruthy();
	expect(v.getByText(/Check both outcomes/)).toBeTruthy();
	expect(v.getByText(/questions 1/)).toBeTruthy();
	expect(v.getByText(/Evaluation failed/)).toBeTruthy();
});
it("groups editable JD fields and invalidates confirmation on changes", () => {
	const v = render(
		<MemoryRouter>
			<Studio />
		</MemoryRouter>,
	);
	fireEvent.change(v.getByLabelText("Interview type"), {
		target: { value: "Job description" },
	});
	fireEvent.click(v.getByText("Enter manually"));
	expect(v.getByLabelText("Eligibility")).toBeTruthy();
	expect(v.getByLabelText("Education")).toBeTruthy();
	const skills = v.getByLabelText("Required technical skills");
	fireEvent.change(skills, { target: { value: "Python and SQL" } });
	const check = v.getByLabelText(/I reviewed/) as HTMLInputElement;
	fireEvent.click(check);
	expect(check.checked).toBe(true);
	fireEvent.change(v.getByLabelText("Qualifications"), {
		target: { value: "Certificate" },
	});
	expect(check.checked).toBe(false);
	expect((skills as HTMLTextAreaElement).value).toBe("Python and SQL");
});

it("separates assessment method and feedback timing and guards missing coverage", () => {
	const v = render(
		<MemoryRouter>
			<Studio />
		</MemoryRouter>,
	);
	const method = v.getByLabelText("Assessment method") as HTMLSelectElement;
	expect(method.value).toBe("exploratory");
	fireEvent.change(method, { target: { value: "structured" } });
	expect(v.getByLabelText("Interview type").hasAttribute("disabled")).toBe(
		true,
	);
	expect(v.getByText(/Reduce the count/)).toBeTruthy();
	expect(v.getByLabelText("Interview mode").hasAttribute("disabled")).toBe(
		false,
	);
	fireEvent.change(method, { target: { value: "exploratory" } });
	expect(v.getByText(/AI-estimated practice scores/)).toBeTruthy();
});
it.each([
	["rubric", "AI-assisted rubric score"],
	["provisional", "Provisional AI score"],
	["qualitative", "Qualitative feedback only · Unscored"],
])("renders %s status with supported evidence", (grading_status, label) => {
	Object.assign(session.body, {
		setup: { mode: "Practice", count: 5 },
		rounds: [
			{
				grading_status,
				question: "Earlier question",
				topic: "Python",
				answer: "One",
				score: grading_status === "qualitative" ? null : 75,
				review: "Compare the steps",
				evaluation_version: "4.3",
			},
		],
	});
	const v = openSession();
	expect(v.getByText(label)).toBeTruthy();
	expect(v.getByText(/Compare the steps/)).toBeTruthy();
	expect(Boolean(v.queryByText("75 / 100"))).toBe(
		grading_status !== "qualitative",
	);
});

it("shows reference only without a grade or unsupported claims", () => {
	Object.assign(session.body, {
		setup: { mode: "Practice", count: 5 },
		rounds: [
			{
				assessment_version: "4.3.3",
				grading_status: "reference_only",
				question: "Explain FIFO",
				answer: "Queue",
				question_id: "fifo",
				reference: "Oldest leaves first.",
				review: "Trace two items.",
				correct: ["Mastered queues"],
				incorrect: ["Failed reasoning"],
				criteria: { Clarity: { score: 0 } },
			},
		],
	});
	const v = openSession();
	expect(v.getByText(/Assessment uncertain · Reference only/)).toBeTruthy();
	expect(v.getByText("Oldest leaves first.")).toBeTruthy();
	expect(
		v.queryByText(/Mastered queues|Failed reasoning|Clarity|\/ 100/),
	).toBeNull();
});
