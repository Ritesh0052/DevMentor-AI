// @vitest-environment jsdom
import { render, fireEvent } from "@testing-library/react";
import { it, expect } from "vitest";
import { Answer } from "./common";
it("renders evidence without loading untrusted images or scripts", () => {
	const { container, getByText } = render(
		<Answer
			text={
				"![track](https://example.org/a)\n\n<script>alert(1)</script>\n\n**Hello**"
			}
			sources={[
				{
					filename: "book",
					page: 2,
					section: "Part",
					chunk: "0",
					text: "Evidence",
				},
			]}
		/>,
	);
	expect(container.querySelector("script,img")).toBeNull();
	expect(getByText("Hello").tagName).toBe("STRONG");
	expect(getByText(/book/).textContent).toContain("p. 2");
});

it("opens only the cited excerpt and does not make an unknown reference clickable", () => {
	const { container, getByRole } = render(
		<Answer
			text="[Source 1](#source-1) [Unknown](#source-9)"
			sources={[
				{
					filename: "manual.md",
					section: "Timing",
					page: 3,
					chunk: "0",
					source_id: "S1",
					text: "Exactly 3 days.",
				},
			]}
		/>,
	);
	const panel = container.querySelector("details")!;
	panel.scrollIntoView = () => {};
	fireEvent.click(getByRole("button", { name: "Source 1" }));
	expect(panel.open).toBe(true);
	expect(panel.textContent).toContain("Exactly 3 days.");
	expect(container.querySelectorAll(".cite").length).toBe(1);
});
