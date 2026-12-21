// @vitest-environment jsdom
import { fireEvent, render, waitFor } from "@testing-library/react";
import { MemoryRouter, Routes, Route } from "react-router-dom";
import { expect, it, vi } from "vitest";
import { Repository } from "./Workbench";
import { api } from "./api";
vi.mock("./common", () => ({
	useApp: () => ({
		prefs: { external: true, mcp: true, provider: "local", model: "sample" },
		ready: {},
		busy: false,
		run: (fn: () => Promise<void>) => fn(),
	}),
	useData: () => [
		[
			{
				id: "saved",
				body: {
					repository: { repo: "previous/project", commit: "abcd1234" },
					report: {},
				},
			},
		],
	],
}));
vi.mock("./api", () => ({ api: vi.fn() }));

it("resets the project on edit and starts Studio with only a server preview id", async () => {
	const sample = {
		id: "preview",
		repo: "example/demo",
		commit: "c".repeat(40),
		branch: "main",
		files: [
			{
				path: "main.py",
				language: "Python",
				kind: "Source",
				symbols: ["shipping"],
				mentions: ["fastapi"],
				evidence: "def shipping(weight):",
			},
		],
	};
	vi.mocked(api)
		.mockResolvedValueOnce(sample)
		.mockResolvedValueOnce({ ...sample, id: "new-preview" })
		.mockResolvedValueOnce({ id: "started" });
	const v = render(
		<MemoryRouter initialEntries={["/repo"]}>
			<Routes>
				<Route path="/repo" element={<Repository />} />
				<Route path="/studio" element={<p>Studio started</p>} />
			</Routes>
		</MemoryRouter>,
	);
	expect(v.getByText(/Open report/).getAttribute("href")).toBe(
		"/studio?id=saved",
	);
	const input = v.getByLabelText(/Public GitHub/);
	fireEvent.change(input, {
		target: { value: "https://github.com/example/demo" },
	});
	fireEvent.click(v.getByText("Analyze repository"));
	await v.findByText("main.py");
	expect(v.getAllByText(/Python · fastapi/)[0]).toBeTruthy();
	fireEvent.change(input, {
		target: { value: "https://github.com/example/demo.git" },
	});
	expect(v.queryByText("main.py")).toBeNull();
	fireEvent.click(v.getByText("Analyze repository"));
	await v.findByText("main.py");
	fireEvent.change(v.getByLabelText("Questions"), { target: { value: "3" } });
	fireEvent.click(v.getByText("Start Project Interview"));
	await waitFor(() => expect(v.getByText("Studio started")).toBeTruthy());
	const [path, body] = vi.mocked(api).mock.calls[2];
	expect(path).toBe("/studio");
	expect(body).toMatchObject({
		repository: "new-preview",
		count: 3,
		assessment: "exploratory",
	});
	expect(JSON.stringify(body)).not.toContain("shipping");
});
