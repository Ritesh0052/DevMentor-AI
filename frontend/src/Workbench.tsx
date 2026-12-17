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
	"Identify potential bugs and security issues to verify",
	"Suggest a project interview question",
];
type Finding = {
	path: string;
	start: number;
	end: number;
	excerpt: string;
	explanation: string;
};
type TreeProps = {
	paths: string[];
	prefix: string;
	selected: string[];
	toggle: (path: string) => void;
	load: (path: string) => void;
	busy: boolean;
};
function Tree(props: TreeProps) {
	const folders = new Map<string, string[]>();
	const leaves: string[] = [];
	for (const path of props.paths) {
		const relative = path.slice(props.prefix.length);
		const cut = relative.indexOf("/");
		if (cut < 0) {
			leaves.push(path);
			continue;
		}
		const dir = relative.slice(0, cut + 1);
		if (!folders.has(dir)) folders.set(dir, []);
		folders.get(dir)?.push(path);
	}
	return (
		<div className="pl-2">
			{leaves.map((path) => (
				<div className="row" key={path}>
					<input
						aria-label={"Include " + path}
						type="checkbox"
						checked={props.selected.includes(path)}
						disabled={
							props.busy ||
							(!props.selected.includes(path) && props.selected.length === 3)
						}
						onChange={() => props.toggle(path)}
					/>
					<button
						type="button"
						disabled={props.busy}
						onClick={() => props.load(path)}
					>
						{path.slice(props.prefix.length)}
					</button>
				</div>
			))}
			{Array.from(folders, ([dir, paths]) => (
				<details key={dir} className="folder">
					<summary>
						{dir} ({paths.length})
					</summary>
					<Tree {...props} prefix={props.prefix + dir} paths={paths} />
				</details>
			))}
		</div>
	);
}
export function Repository() {
	const [selected, select] = useState<string[]>([]);
	const [notes, review] = useState<
		{ id: string; question: string; findings: Finding[] }[]
	>([]);
	const [filter, search] = useState("");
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
								select([]);
								review([]);
								search("");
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
									select([]);
									review([]);
									show(undefined);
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
								<input
									placeholder="Filter repository files"
									value={filter}
									onChange={(e) => search(e.target.value)}
								/>
								<div className="max-h-80 overflow-auto">
									<Tree
										paths={repo.files.filter((f) =>
											f.toLowerCase().includes(filter.toLowerCase()),
										)}
										prefix=""
										busy={busy}
										selected={selected}
										load={load}
										toggle={(path) => {
											review([]);
											select(
												selected.includes(path)
													? selected.filter((p) => p !== path)
													: [...selected, path],
											);
										}}
									/>
								</div>
								<p>
									Check up to three files to review together. Includes the first
									3,000 characters of each file.
								</p>
								{selected.length > 0 && (
									<>
										<small>{selected.join(" · ")}</small>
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
												aria-label="Question for selected files"
												value={question}
												onChange={(e) => ask(e.target.value)}
											/>
											<button
												type="button"
												className="primary"
												disabled={busy || !question.trim()}
												onClick={() =>
													run(async () => {
														const r = await api<{ findings: Finding[] }>(
															"/repository/analysis",
															{
																url,
																commit: repo.commit,
																paths: selected,
																question,
															},
														);
														review((previous) =>
															[
																{
																	id: crypto.randomUUID(),
																	question,
																	findings: r.findings,
																},
																...previous,
															].slice(0, 6),
														);
													})
												}
											>
												Review selection
											</button>
										</div>
									</>
								)}
								{notes.map((turn) => (
									<div key={turn.id}>
										<h3>{turn.question}</h3>
										<small>
											Model interpretation · verify against the quoted source
										</small>
										{turn.findings.map((n) => (
											<article key={n.path + n.start + n.explanation}>
												<button
													type="button"
													disabled={busy}
													onClick={() => load(n.path)}
												>
													{n.path} · lines {n.start}–{n.end}
												</button>
												<pre>{n.excerpt}</pre>
												<Answer text={n.explanation} />
											</article>
										))}
									</div>
								))}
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
											aria-label="Question for open file"
											value={question}
											onChange={(e) => ask(e.target.value)}
										/>
										<button
											type="button"
											disabled={busy || !question.trim()}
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
				<input
					aria-label="Coding task"
					value={task}
					onChange={(e) => ask(e.target.value)}
				/>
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
