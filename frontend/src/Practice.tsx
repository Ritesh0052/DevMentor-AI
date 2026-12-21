import { NeuralCode } from "./NeuralCode";
import { Bug, Braces, Network, Layers3, ArrowUpRight } from "lucide-react";
const prompts = [
	[
		Braces,
		"Solve a DSA problem",
		"Practice arrays and hash maps",
		"Give me a two-sum interview problem and one hint. Wait for my approach before showing a solution.",
	],
	[
		Bug,
		"Debug Python",
		"Find the bug in a short function",
		"Show me a short Python function with a subtle bug. Give me a failing input and let me diagnose it.",
	],
	[
		Network,
		"Design a system",
		"Explore architecture and trade-offs",
		"Walk me through a system design interview for a rate limiter. Start by asking me about requirements.",
	],
	[
		Layers3,
		"Review a concept",
		"Compare SQL joins with examples",
		"Explain INNER JOIN and LEFT JOIN with a small example that includes an unmatched row. Then quiz me.",
	],
] as const;
export function Practice({
	choose,
	disabled,
}: {
	choose: (q: string) => void;
	disabled: boolean;
}) {
	return (
		<div className="practice">
			<div className="mark">
				<NeuralCode />
			</div>
			<h1>What would you like to practice?</h1>
			<p>
				Work through an interview question, review code or explore a concept.
			</p>
			<div className="suggestions">
				{prompts.map(([Icon, title, hint, q]) => (
					<button
						key={title}
						type="button"
						disabled={disabled}
						onClick={() => choose(q)}
					>
						<Icon />
						<span>
							{title}
							<small>{hint}</small>
						</span>
						<ArrowUpRight />
					</button>
				))}
			</div>
		</div>
	);
}
export const extensions =
	".py,.js,.jsx,.ts,.tsx,.java,.go,.rs,.c,.h,.cpp,.hpp,.cs,.rb,.php,.sql,.kt,.swift,.html,.css,.sh";
export async function sourceText(file: File, draft: string) {
	const ext = file.name.slice(file.name.lastIndexOf(".")).toLowerCase();
	if (
		!extensions.split(",").includes(ext) ||
		file.name.startsWith(".") ||
		/[\r\n`]/.test(file.name)
	)
		throw Error(
			"Select a supported source file such as .py, .ts, .js or .java.",
		);
	if (file.size > 40000)
		throw Error("Source file exceeds 40 KB. Paste a smaller excerpt.");
	let code: string;
	try {
		code = new TextDecoder("utf-8", { fatal: true }).decode(
			await file.arrayBuffer(),
		);
	} catch {
		throw Error("Unable to read this source file. Choose UTF-8 text.");
	}
	if (!code.trim() || code.includes("\0"))
		throw Error("Choose a nonempty UTF-8 text file.");
	if (code.length > 10000)
		throw Error("Choose an excerpt under 10,000 characters.");
	const fence = "`".repeat(
		1 + Math.max(2, ...(code.match(/`+/g) ?? []).map((s) => s.length)),
	);
	const text = [
		draft || "Review this code for correctness, complexity and edge cases.",
		file.name,
		fence + ext.slice(1),
		code,
		fence,
	].join("\n");
	if (text.length > 14000)
		throw Error(
			"Message too long. Shorten your draft or paste a smaller excerpt.",
		);
	return text;
}
