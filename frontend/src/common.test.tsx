// @vitest-environment jsdom
import { render } from "@testing-library/react";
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
