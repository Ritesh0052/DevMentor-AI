// @vitest-environment jsdom
import { cleanup, fireEvent, render, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, it, expect, vi } from "vitest";
import Performance from "./Performance";
import { api } from "./api";

vi.mock("./api", () => ({ api: vi.fn() }));
const fetchStats = vi.mocked(api);
afterEach(() => {
	cleanup();
	fetchStats.mockReset();
});
const empty = { total: 0, options: { kind: ["Technical", "Resume"] } };
const history = [
	{
		id: "one",
		date: 100,
		kind: "Technical",
		role: "Developer",
		status: "complete",
		mode: "Practice",
		provider: "local",
		assessment: "exploratory",
		topics: ["Python"],
		cohort: "4.5 estimates",
		provenance: ["4.5"],
		attempted: 5,
		scored: 4,
		average: 78.775,
		availability: 80,
		denominator: 5,
		historical: null,
	},
];
const stats = {
	...empty,
	history,
	total: 1,
	completed: 1,
	attempted: 5,
	scored: 4,
	average: 78.775,
	availability: 80,
	denominator: 5,
	counts: { Unavailable: 1, Scored: 4 },
	topics: [],
	criteria: [],
	types: [],
	plan: [],
};
const show = () =>
	render(
		<MemoryRouter>
			<Performance />
		</MemoryRouter>,
	);

it("shows loading, failure, retry and an empty workspace without zero estimates", async () => {
	fetchStats.mockRejectedValueOnce(Error()).mockResolvedValueOnce(empty);
	const v = show();
	expect(v.getByRole("status")).toBeTruthy();
	await v.findByRole("alert");
	fireEvent.click(v.getByText("Retry"));
	await v.findByText("No interviews yet");
	expect(v.queryByText("0 / 100")).toBeNull();
});

it("shows answer-weighted rounding, a single observation, filters and report navigation", async () => {
	fetchStats.mockResolvedValueOnce(stats).mockResolvedValueOnce(empty);
	const v = show();
	await v.findByText(/One completed estimate/);
	expect(v.getAllByText("78.8 / 100")).toHaveLength(2);
	expect(v.getByText("80%")).toBeTruthy();
	expect(v.getByText("Open report").getAttribute("href")).toBe(
		"/studio?id=one",
	);
	fireEvent.change(v.getByLabelText("Search interviews"), {
		target: { value: "Java" },
	});
	expect(v.getByText("No matching interviews.")).toBeTruthy();
	fireEvent.click(v.getByText("Filter interviews"));
	fireEvent.change(v.getByRole("combobox", { name: "Interview type" }), {
		target: { value: "Resume" },
	});
	fireEvent.click(v.getByText("Apply filters"));
	await v.findByText("No interviews match these filters");
	expect(fetchStats).toHaveBeenLastCalledWith("/analytics?kind=Resume");
});

it("keeps historical scores out of the trend and links back to saved sessions", async () => {
	fetchStats.mockResolvedValueOnce({
		...stats,
		history: [
			{
				...history[0],
				average: null,
				cohort: "Earlier scores",
				historical: 85,
				scored: 0,
				availability: null,
				denominator: 0,
			},
		],
		average: null,
		scored: 0,
		availability: null,
		denominator: 0,
	});
	const v = show();
	await v.findByText("Historical · 85 / 100");
	expect(v.getByText("Open report").getAttribute("href")).toBe(
		"/studio?id=one",
	);
	expect(v.queryByText(/One completed/)).toBeNull();
	await waitFor(() => expect(fetchStats).toHaveBeenCalledTimes(1));
});
