import { useState } from "react";
import { api } from "./api";
import { useApp, Answer } from "./common";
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
			<h1>GitHub Project Interviewer</h1>
			{!prefs.external || !prefs.mcp ? (
				<p>
					Enable public GitHub inspection in Settings to inspect public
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
