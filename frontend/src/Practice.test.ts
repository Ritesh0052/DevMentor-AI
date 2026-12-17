import { expect, it } from "vitest";
import { sourceText } from "./Practice";
it("preserves a multiline draft and fences embedded Markdown safely", async () => {
	const file = new File(["print('```')"], "demo.py");
	expect(await sourceText(file, "Debug\nplease")).toBe(
		"Debug\nplease\ndemo.py\n````py\nprint('```')\n````",
	);
});
it("rejects hidden files, invalid text, unsupported files and excessive input", async () => {
	for (const file of [
		new File(["private"], ".env"),
		new File(["hidden"], ".secret.js"),
		new File([new Uint8Array([255])], "broken.py"),
		new File(["\0"], "null.ts"),
		new File(["a".repeat(10001)], "big.java"),
	]) {
		await expect(sourceText(file, "")).rejects.toThrow();
	}
	await expect(
		sourceText(new File(["x"], "app.py"), "q".repeat(14000)),
	).rejects.toThrow("too long");
});
