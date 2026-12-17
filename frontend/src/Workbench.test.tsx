// @vitest-environment jsdom
import { fireEvent, render } from "@testing-library/react";
import { expect, it, vi } from "vitest";
import { Repository } from "./Workbench";
import { api } from "./api";

vi.mock("./common", () => ({
	useApp: () => ({
		prefs: { external: true, mcp: true },
		busy: false,
		run: (f: () => Promise<void>) => f(),
	}),
	Answer: ({ text }: { text: string }) => <p>{text}</p>,
}));
vi.mock("./api", () => ({ api: vi.fn() }));

it("keeps review evidence scoped to the inspected revision", async () => {
	const url = "https://github.com/example/demo";
	const commit = "c".repeat(40);
	const repo = { repo: "example/demo", commit, files: ["readme.md"] };
	vi.mocked(api)
		.mockResolvedValueOnce(repo)
		.mockResolvedValueOnce({
			findings: [
				{
					path: "readme.md",
					start: 1,
					end: 1,
					excerpt: "Example text",
					explanation: "Check this detail",
				},
			],
		})
		.mockResolvedValueOnce({ ...repo, commit: "d".repeat(40) });
	const view = render(<Repository />);
	fireEvent.change(view.getByPlaceholderText(/github.com/), {
		target: { value: url },
	});
	fireEvent.click(view.getByText("Inspect repository"));
	fireEvent.click(await view.findByLabelText("Include readme.md"));
	fireEvent.click(view.getByText("Review selection"));
	await view.findByText("Example text");
	expect(api).toHaveBeenCalledWith(
		"/repository/analysis",
		expect.objectContaining({ commit, url, paths: ["readme.md"] }),
	);
	fireEvent.click(view.getByText("Inspect repository"));
	await view.findByText(/dddddddd/);
	expect(view.queryByText("Example text")).toBeNull();
	expect(view.queryByText("Review selection")).toBeNull();
});
