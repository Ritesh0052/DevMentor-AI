import { useState } from "react";
import { api } from "./api";
import { useApp, Answer, CopyButton } from "./common";
type Repo = {
	description: string;
	repo: string;
	branch: string;
	commit: string;
	language: string;
	files: string[];
	truncated: boolean;
};
type FileData = {
	text: string;
	path: string;
	finding?: { start: number; end: number; explanation: string };
};
const prompts = [
	"Explain the architecture and purpose visible here",
	"Identify frameworks and dependencies",
	"Review quality and suggest improvements",
	"Suggest a project interview question",
];
export function Repository() {
	const { prefs, run, busy } = useApp();
	const [url, set] = useState(""),
		[repo, show] = useState<Repo>(),
		[file, read] = useState<FileData>(),
		[question, ask] = useState(prompts[0]);
	function load(path: string, q = "") {
		run(async () => {
			read(
				await api("/repository", {
					url,
					commit: repo?.commit,
					path,
					question: q,
				}),
			);
		});
	}
	return (
		<>
			<h1>GitHub analyzer</h1>
			{!prefs.external || !prefs.mcp ? (
				<p>
					Enable MCP and external queries in Integrations to inspect public
					repositories.
				</p>
			) : (
				<>
					<div className="row">
						<input
							className="grow"
							placeholder="https://github.com/owner/repository"
							value={url}
							disabled={busy}
							onChange={(e) => {
								set(e.target.value);
								show(undefined);
								read(undefined);
							}}
						/>
						<button
							type="button"
							disabled={busy}
							className="primary"
							onClick={() =>
								run(async () => {
									read(undefined);
									show(await api("/repository", { url }));
								})
							}
						>
							Inspect repository
						</button>
					</div>
					{repo && (
						<>
							<section>
								<h3>
									{repo.repo} · {repo.language}
								</h3>
								<p>{repo.description}</p>
								<small>
									{repo.branch} · {repo.commit}
								</small>
								<p>
									Choose a README, dependency manifest or source file. Only
									small files are listed. {repo.truncated && "Partial tree."}
								</p>
								<div className="max-h-56 overflow-auto">
									{repo.files.map((f) => (
										<button
											type="button"
											key={f}
											disabled={busy}
											onClick={() => load(f)}
										>
											{f}
										</button>
									))}
								</div>
							</section>
							{file && (
								<section>
									<h3>{file.path}</h3>
									<pre className="max-h-80">
										{file.text
											.split("\n")
											.map((s, i) => i + 1 + "  " + s)
											.join("\n")}
									</pre>
									<p>
										Analysis covers the first 9,000 characters of this file.
										Verify suggested interpretations against the source.
									</p>
									<div className="row">
										{prompts.map((t) => (
											<button type="button" key={t} onClick={() => ask(t)}>
												{t}
											</button>
										))}
									</div>
									<div className="row">
										<input
											className="grow"
											value={question}
											onChange={(e) => ask(e.target.value)}
										/>
										<button
											type="button"
											disabled={busy}
											className="primary"
											onClick={() => load(file.path, question)}
										>
											Ask about file
										</button>
									</div>
									{file.finding && (
										<>
											<b>
												{file.path} · lines {file.finding.start}–
												{file.finding.end}
											</b>
											<Answer text={file.finding.explanation} />
										</>
									)}
								</section>
							)}
						</>
					)}
				</>
			)}
		</>
	);
}
export function Code() {
	const [code, set] = useState(""),
		[language, choose] = useState("Python"),
		[task, ask] = useState("Explain this code"),
		[answer, show] = useState("");
	const { run, busy } = useApp();
	return (
		<>
			<h1>Coding assistant</h1>
			<p>
				Review suggested changes before using them. Code is never executed here.
			</p>
			<section className="fields">
				<label>
					Language
					<input value={language} onChange={(e) => choose(e.target.value)} />
				</label>
				<label>
					Open a text source file
					<input
						type="file"
						onChange={(e) => {
							const f = e.target.files?.[0];
							if (f)
								run(async () => {
									if (f.size > 40000) throw Error("Choose a smaller file");
									const text = await f.text();
									if (text.length > 10000 || text.includes("\0"))
										throw Error("Use text under 10,000 characters");
									set(text);
								});
						}}
					/>
				</label>
				<textarea
					className="font-mono h-64"
					placeholder="Paste code or describe a task below"
					maxLength={10000}
					value={code}
					onChange={(e) => set(e.target.value)}
				/>
				<div className="row">
					{[
						"Explain this code",
						"Debug",
						"Optimize",
						"Give DSA hints",
						"Analyze time and space",
						"Write edge-case tests",
						"Review quality",
						"Translate to Python",
					].map((k) => (
						<button type="button" key={k} onClick={() => ask(k)}>
							{k}
						</button>
					))}
				</div>
				<input value={task} onChange={(e) => ask(e.target.value)} />
				<button
					type="button"
					className="primary"
					disabled={busy || !task.trim()}
					onClick={() =>
						run(async () => {
							show("");
							show(
								(
									await api<{ answer: string }>("/code", {
										code,
										task,
										language,
									})
								).answer,
							);
						})
					}
				>
					Ask DevMentor
				</button>
			</section>
			{answer && (
				<section>
					<Answer text={answer} />
					<CopyButton value={() => answer} />
				</section>
			)}
		</>
	);
}
