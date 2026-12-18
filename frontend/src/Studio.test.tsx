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
afterEach(cleanup);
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
