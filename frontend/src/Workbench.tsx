import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api } from "./api";
import { useApp, useData } from "./common";
import type { Session } from "./Studio";

export type Project = {
	repo: string;
	description: string;
	branch: string;
	commit: string;
	truncated: boolean;
	skipped: number;
	files: {
		path: string;
		language: string | null;
		kind: string;
		mentions: string[];
		symbols: string[];
		evidence: string;
		first?: number | null;
		partial?: boolean;
	}[];
};

export function ProjectSummary({ project }: { project: Project }) {
	const readme = project.files.find((f) => f.kind === "README");
	const languages = [
		...new Set(project.files.map((f) => f.language).filter(Boolean)),
	];
	const roles = [
		["Source imports", ["Source", "Possible entry point"]],
		["Test imports", ["Tests"]],
		["Manifest mentions", ["Dependencies"]],
		["Supporting files", ["Supporting"]],
	] as const;
	return (
		<div className="project-summary">
			<h2>{project.repo}</h2>
			<small>
				{project.branch} · {project.commit}
			</small>
			<h3>Project purpose</h3>
			{readme ? (
				<p>
					{readme.path} · {readme.evidence}
				</p>
			) : (
				project.description && (
					<p>Repository description · {project.description}</p>
				)
			)}
			{!readme && !project.description && (
				<p>The sample does not establish a project purpose.</p>
			)}
			<h3>Languages and technology mentions</h3>
			<p>Languages · {languages.join(", ") || "Unknown"}</p>
			{roles.map(([label, kinds]) => {
				const names = [
					...new Set(
						project.files
							.filter((f) => kinds.some((k) => k === f.kind))
							.flatMap((f) => f.mentions),
					),
				];
				return names.length ? (
					<p key={label}>
						{label} · {names.join(", ")}
					</p>
				) : null;
			})}
			<h3>Implementation and inspected files</h3>
			{project.files.map((f) => (
				<div className="studio-evidence" key={f.path}>
					<b>{f.path}</b>
					<p>
						{[f.kind, f.language, ...f.mentions].filter(Boolean).join(" · ")}
					</p>
					{!!f.symbols?.length && (
						<p>Declarations in this sample · {f.symbols.join(", ")}</p>
					)}
					{f.kind !== "README" && f.evidence && (
						<details>
							<summary>
								{f.first
									? `Lines ${f.first}–${f.first + f.evidence.split("\n").length - 1}${f.partial ? " · filtered or partial" : ""}`
									: "Selected lines"}
							</summary>
							<pre>{f.evidence}</pre>
						</details>
					)}
					{!f.evidence && !f.mentions.length && (
						<small>
							No implementation details identified in the sampled text.
						</small>
					)}
				</div>
			))}
			<p className="sample-note">
				Partial analysis of {project.files.length} files. Roles are inferred
				from paths. Excerpts may omit code, documentation or literal values (…).
				Technology mentions do not confirm runtime use.{" "}
				{project.truncated && "The file listing was truncated."}{" "}
				{!!project.skipped &&
					"Some selected files were unavailable or omitted."}
			</p>
		</div>
	);
}

export function Repository() {
	const { prefs, ready, run, busy } = useApp();
	const [history] = useData<Session[]>("/items/interview", []);
	const [url, setUrl] = useState("");
	const [sample, setSample] = useState<Project & { id: string }>();
	const [mode, setMode] = useState("Practice");
	const [level, setLevel] = useState("Adaptive");
	const [count, setCount] = useState(5);
	const [pending, setPending] = useState("");
	const navigate = useNavigate();
	const cloud = prefs.provider === "groq";
	const allowed = cloud
		? prefs.groq_consent && ready.groq
		: prefs.provider === "local";
	const projects = history.filter((s) => s.body.repository);
	function analyze() {
		run(async () => {
			setPending("Reading public files…");
			setSample(undefined);
			try {
				setSample(await api("/repository/import", { url: url.trim() }));
			} finally {
				setPending("");
			}
		});
	}
	function start() {
		if (!sample) return;
		run(async () => {
			setPending("Preparing your first question…");
			try {
				const item = await api<Session>("/studio", {
					repository: sample.id,
					kind: "Technical",
					assessment: "exploratory",
					role: "Software developer",
					topics: ["Software Engineering"],
					count,
					mode,
					level,
					provider: prefs.provider,
					model: prefs.model,
					request: crypto.randomUUID(),
				});
				navigate(`/studio?id=${item.id}`);
			} finally {
				setPending("");
			}
		});
	}
	return (
		<div className="studio workspace4">
			<h1>GitHub Project Interviewer</h1>
			<p>
				Practice explaining design decisions, implementation and trade-offs
				using a small sample from a public repository.
			</p>
			{!prefs.mcp || !prefs.external ? (
				<p>
					Enable MCP and public GitHub inspection in Settings to analyze a
					repository.
				</p>
			) : (
				<>
					<section>
						<label>
							Public GitHub repository URL
							<input
								placeholder="https://github.com/owner/repository"
								value={url}
								disabled={busy}
								onChange={(e) => {
									setUrl(e.target.value);
									setSample(undefined);
								}}
							/>
						</label>
						<p className="sample-note">
							Read-only · Default branch · Up to five small files. Analysis runs
							locally without executing code.
						</p>
						<button
							type="button"
							className="primary"
							disabled={busy || !url.trim()}
							onClick={analyze}
						>
							Analyze repository
						</button>
						{pending && <p role="status">{pending}</p>}
					</section>
					{sample && (
						<section>
							<ProjectSummary project={sample} />
							<h2>Project interview</h2>
							<div className="studio-fields">
								<label>
									Difficulty
									<select
										value={level}
										onChange={(e) => setLevel(e.target.value)}
									>
										{["Adaptive", "Beginner", "Intermediate", "Advanced"].map(
											(x) => (
												<option key={x}>{x}</option>
											),
										)}
									</select>
								</label>
								<label>
									Questions
									<select
										value={count}
										onChange={(e) => setCount(Number(e.target.value))}
									>
										{[1, 3, 5, 10, 15, 20].map((n) => (
											<option key={n}>{n}</option>
										))}
									</select>
								</label>
								<label>
									Interview mode
									<select
										value={mode}
										onChange={(e) => setMode(e.target.value)}
									>
										<option>Practice</option>
										<option>Simulation</option>
									</select>
								</label>
							</div>
							<p>
								{cloud
									? "Starting sends the displayed sample and your answers to Groq."
									: "Use local inference for the interview."}{" "}
								{prefs.model} · AI-estimated practice scores
							</p>
							{!allowed && (
								<p>
									Choose a configured local model or enable Groq consent in
									Settings.
								</p>
							)}
							<button
								className="primary"
								type="button"
								disabled={busy || !allowed}
								onClick={start}
							>
								Start Project Interview
							</button>
						</section>
					)}
				</>
			)}
			<section>
				<h2>Project interviews</h2>
				{!projects.length && (
					<p>Your saved interviews and reports will appear here.</p>
				)}
				{projects.map((s) => (
					<Link className="line" key={s.id} to={`/studio?id=${s.id}`}>
						{s.body.repository?.repo} · {s.body.repository?.commit.slice(0, 8)}{" "}
						· {s.body.report ? "Open report" : "Resume interview"}
					</Link>
				))}
			</section>
		</div>
	);
}
