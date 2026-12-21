import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import {
	ArrowUpRight,
	CalendarDays,
	ChartNoAxesCombined,
	SlidersHorizontal,
	Target,
} from "lucide-react";
import { api } from "./api";
import "./performance.css";

type Group = { name: string; count: number; average: number };
type Topic = Group & {
	level: string;
	high: boolean;
	latest: number;
	findings: string[];
	strengths: string[];
};
type Session = {
	id: string;
	date: number;
	kind: string;
	role: string;
	assessment: string;
	status: string;
	mode: string;
	difficulty: string;
	provider: string;
	model: string;
	repository: string;
	commit: string;
	cohort: string;
	provenance: string[];
	topics: string[];
	attempted: number;
	scored: number;
	average: number | null;
	earlier_scored: number;
	historical: number | null;
	denominator: number;
	availability: number | null;
};
type Task = {
	topic: string;
	concept: string;
	priority: string;
	reason: string;
	session: string;
	question: number;
	difficulty: string;
	exercise: string;
	objective: string;
	subject: string;
	repository: string;
};
type Stats = {
	options: Record<string, string[]>;
	total: number;
	completed: number;
	attempted: number;
	scored: number;
	average: number | null;
	availability: number | null;
	denominator: number;
	counts: Record<string, number>;
	topics: Topic[];
	criteria: Group[];
	types: Group[];
	plan: Task[];
	history: Session[];
};

const dimensions: Record<string, string> = {
	kind: "Interview type",
	assessment: "Assessment",
	mode: "Mode",
	difficulty: "Difficulty",
	provider: "Provider",
	model: "Model",
	cohort: "Score policy",
	repository: "Repository",
};
const format = new Intl.NumberFormat(undefined, { maximumFractionDigits: 1 });
const score = (n: number | null, suffix = "") =>
	n === null ? "—" : format.format(n) + suffix;
const when = (n: number) =>
	new Date(n * 1000).toLocaleString(undefined, {
		dateStyle: "medium",
		timeStyle: "short",
	});
const link = (id: string) => `/studio?id=${encodeURIComponent(id)}`;
const method = (s: string) =>
	s === "structured"
		? "Structured Practice"
		: s === "exploratory"
			? "AI Exploratory Practice"
			: s;
const provenance = (s: Session) => [s.cohort, ...s.provenance].join(" · ");

function Bars({ groups }: { groups: Group[] }) {
	return groups.length ? (
		groups.map((g) => (
			<div className="pa-bar" key={g.name}>
				<div>
					<span>{g.name}</span>
					<strong>
						{score(g.average)} <small>n={g.count}</small>
					</strong>
				</div>
				<progress
					aria-label={`${g.name} average`}
					max={100}
					value={g.average}
				/>
			</div>
		))
	) : (
		<p>No compatible ratings in this selection.</p>
	);
}

function Trend({ history }: { history: Session[] }) {
	const points = history
		.filter((s) => s.status === "complete" && s.average !== null)
		.slice(0, 20)
		.reverse();
	return (
		<section>
			<h2>
				<ChartNoAxesCombined /> Session scores
			</h2>
			<p>
				{points.length === 0
					? "Complete a scored interview to see its result here."
					: points.length === 1
						? "One completed estimate. More sessions are needed for a trend."
						: "Up to 20 latest completed estimates, oldest first. Each bar represents one session."}
			</p>
			{!!points.length && (
				<div className="pa-plot">
					{points.map((s) => (
						<Link
							key={s.id}
							to={link(s.id)}
							aria-label={[
								when(s.date),
								s.kind,
								s.repository,
								`${score(s.average)} out of 100`,
								`${s.scored} scored`,
								provenance(s),
							].join(", ")}
							title={`${when(s.date)} · ${provenance(s)}`}
						>
							<strong>{score(s.average)}</strong>
							<div className="pa-track">
								<span style={{ height: `${s.average}%` }} />
							</div>
							<small>
								{new Date(s.date * 1000).toLocaleDateString(undefined, {
									month: "short",
									day: "numeric",
								})}
							</small>
							<small>
								{new Date(s.date * 1000).toLocaleTimeString(undefined, {
									hour: "2-digit",
									minute: "2-digit",
								})}
							</small>
							<b>{s.kind}</b>
							<small>n={s.scored}</small>
						</Link>
					))}
				</div>
			)}
			<small>
				4.5 estimates · 0–100. Select a bar for the report. Difficulty and
				interview type affect comparisons.
			</small>
		</section>
	);
}

function HistoryList({ items }: { items: Session[] }) {
	const [query, search] = useState("");
	const [sort, order] = useState("Newest");
	const [limit, more] = useState(12);
	const rows = items.filter((s) =>
		[s.kind, s.role, s.repository, s.commit, s.status, ...s.topics]
			.join(" ")
			.toLowerCase()
			.includes(query.trim().toLowerCase()),
	);
	if (sort === "Oldest") rows.reverse();
	if (sort === "Highest estimate")
		rows.sort((a, b) => (b.average ?? -1) - (a.average ?? -1));
	return (
		<section id="history">
			<h2>
				<CalendarDays /> Interview history
			</h2>
			<div className="pa-controls">
				<input
					aria-label="Search interviews"
					placeholder="Topic, role, repository or status"
					type="search"
					value={query}
					onChange={(e) => {
						search(e.target.value);
						more(12);
					}}
				/>
				<select
					aria-label="Sort interviews"
					value={sort}
					onChange={(e) => order(e.target.value)}
				>
					{["Newest", "Oldest", "Highest estimate"].map((k) => (
						<option key={k}>{k}</option>
					))}
				</select>
			</div>
			{!rows.length && <p>No matching interviews.</p>}
			{rows.slice(0, limit).map((s) => (
				<article className="pa-record" key={s.id}>
					<div>
						<Link className="pa-title" to={link(s.id)}>
							{s.repository || s.role || s.kind} <ArrowUpRight />
						</Link>
						<small>
							{when(s.date)} · {s.kind} · {s.status} · {s.difficulty}
						</small>
						<small>
							{method(s.assessment)} · {s.mode} · {s.provider} / {s.model}
						</small>
						{s.commit && <small>Revision {s.commit}</small>}
						<small>
							{s.topics.slice(0, 3).join(" · ")}
							{s.topics.length > 3 ? " …" : ""}
						</small>
						<small>{provenance(s)}</small>
					</div>
					<div>
						<strong>
							{s.cohort === "Withheld"
								? "Hidden until completion"
								: s.historical !== null
									? `Historical · ${score(s.historical, " / 100")}`
									: s.average !== null
										? score(s.average, " / 100")
										: "No current estimate"}
						</strong>
						<small>
							{s.attempted} attempted{" "}
							{s.cohort !== "Withheld" && ` · ${s.scored} current scores`}
							{s.earlier_scored > 0 && ` · ${s.earlier_scored} earlier scores`}
						</small>
						<small>
							Availability {score(s.availability, "%")}
							{s.denominator > 0 && ` · ${s.scored}/${s.denominator}`}
						</small>
						<Link className="more" to={link(s.id)}>
							{s.status === "complete" ? "Open report" : "Resume interview"}
						</Link>
					</div>
				</article>
			))}
			{rows.length > limit && (
				<button type="button" onClick={() => more(limit + 12)}>
					Show more interviews
				</button>
			)}
		</section>
	);
}

function Planner({ tasks }: { tasks: Task[] }) {
	return (
		<section>
			<h2>
				<Target /> Personalized study plan
			</h2>
			<p>
				Up to five activities from the selected estimates. Check the linked
				evidence before treating a finding as a mistake.
			</p>
			{!tasks.length && <p>No scored topic evidence yet.</p>}
			{tasks.map((t, i) => (
				<article key={t.topic} className="pa-task" data-priority={t.priority}>
					<div>
						<small>
							{String(i + 1).padStart(2, "0")} · {t.priority}
							{t.difficulty && ` · Practice at ${t.difficulty}`}
						</small>
						<h3>{t.topic}</h3>
						<strong>{t.concept}</strong>
						<p>{t.reason}</p>
					</div>
					<div>
						{t.exercise}
						<p>Goal · {t.objective}</p>
						<div className="pa-controls">
							<Link to={link(t.session)}>Review question {t.question} ↗</Link>
							<Link
								to={
									t.repository
										? "/repo"
										: t.subject
											? `/studio?subject=${encodeURIComponent(t.subject)}`
											: "/studio"
								}
							>
								{t.repository ? "Open project setup" : "Start practice"}
							</Link>
						</div>
					</div>
				</article>
			))}
		</section>
	);
}

function Results({ stats: s }: { stats: Stats }) {
	const metrics = [
		[
			"Interview sessions",
			s.total,
			`${s.completed} complete · ${s.total - s.completed} in progress`,
		],
		["Questions attempted", s.attempted, `${s.scored} current scores`],
		[
			"Average estimate",
			score(s.average, " / 100"),
			`${s.scored} answers · equal weight`,
		],
		[
			"Evaluation availability",
			score(s.availability, "%"),
			s.denominator
				? `${s.scored} of ${s.denominator} assessable attempts`
				: "Insufficient data",
		],
	];
	return (
		<>
			<div className="pa-metrics">
				{metrics.map(([title, value, detail]) => (
					<section key={title}>
						<small>{title}</small>
						<strong>{value}</strong>
						<small>{detail}</small>
					</section>
				))}
			</div>
			<div className="pa-split">
				<Trend history={s.history} />
				<section>
					<h2>Evaluation availability</h2>
					<p>
						Current scores divided by assessable submissions with known
						numerical intent. Failures affect availability only.
					</p>
					{[
						"Scored",
						"Feedback only",
						"Uncertain",
						"Unavailable",
						"Non-assessable",
						"Skipped",
						"Unanswered",
						"Pending",
						"Withheld",
						"Earlier scores",
					].map((k) => (
						<div className="pa-count" data-outcome={k} key={k}>
							<span>{k}</span>
							<b>{s.counts[k] ?? 0}</b>
						</div>
					))}
					<small>
						Includes planned questions. Feedback only includes reference
						answers. Unfinished Simulation results stay hidden.
					</small>
				</section>
			</div>
			<section>
				<h2>Topic performance</h2>
				<p>
					All eligible answers in the selection. Labels use the latest five,
					with at least three required. High estimates begin at 80.
				</p>
				{!s.topics.length && <p>No scored topics yet.</p>}
				{s.topics.map((t) => (
					<div key={t.name} className="pa-topic" data-level={t.level}>
						<div>
							<b>{t.name}</b>
							<small>
								{when(t.latest)} · {t.count} scored
							</small>
						</div>
						<div>
							<strong>{score(t.average)} / 100</strong>
							<small>
								{t.high ? "High estimate · " : ""}
								{t.level}
							</small>
						</div>
						<div>
							{t.findings.length ? (
								<span>Revisit · {t.findings.join(" · ")}</span>
							) : (
								<small>No open finding recorded</small>
							)}
							<small>
								{t.strengths.length
									? `${t.strengths.length} answers with explicit credit`
									: "No explicit credit recorded"}
							</small>
						</div>
					</div>
				))}
			</section>
			<div className="pa-split">
				<section>
					<h2>Criterion averages</h2>
					<Bars groups={s.criteria} />
				</section>
				<section>
					<h2>By interview type</h2>
					<Bars groups={s.types} />
				</section>
			</div>
			<Planner tasks={s.plan} />
			<HistoryList items={s.history} />
		</>
	);
}

export default function Performance() {
	const [request, submit] = useState({ params: "" });
	const params = request.params;
	const apply = (query: string) => submit({ params: query });
	const [stats, set] = useState<Stats>();
	const [failed, fail] = useState(false);
	const [busy, loading] = useState(true);

	useEffect(() => {
		let active = true;
		loading(true);
		fail(false);
		api<Stats>(request.params ? `/analytics?${request.params}` : "/analytics")
			.then((s) => {
				if (active) set(s);
			})
			.catch(() => {
				if (active) fail(true);
			})
			.finally(() => {
				if (active) loading(false);
			});
		return () => {
			active = false;
		};
	}, [request]);
	return (
		<div className="analytics">
			<header>
				<div>
					<h1>Performance Analytics</h1>
					<p>
						AI-estimated practice scores can be wrong. They do not measure
						mastery, employability or hiring readiness.
					</p>
				</div>
				<Link className="primary" to="/studio">
					New interview <ArrowUpRight />
				</Link>
			</header>
			{stats && (
				<details className="pa-filter">
					<summary>
						<SlidersHorizontal />
						{params ? "Filters applied" : "Filter interviews"}
					</summary>
					<form
						onReset={() => apply("")}
						onSubmit={(event) => {
							event.preventDefault();
							const q = new URLSearchParams();
							for (const [k, value] of new FormData(event.currentTarget)) {
								if (typeof value !== "string" || !value) continue;
								if (k === "start" || k === "end") {
									const d = new Date(`${value}T00:00:00`);
									if (k === "end") d.setDate(d.getDate() + 1);
									q.set(k, String(d.getTime() / 1000));
								} else q.set(k, value);
							}
							apply(q.toString());
						}}
					>
						<label>
							From
							<input type="date" name="start" />
						</label>
						<label>
							Through
							<input type="date" name="end" />
						</label>
						{Object.entries(dimensions).map(([k, label]) => (
							<label key={k}>
								{label}
								<select name={k}>
									<option value="">All</option>
									{stats.options[k]?.map((v) => (
										<option key={v} value={v}>
											{method(v)}
										</option>
									))}
								</select>
							</label>
						))}
						<button type="submit" className="primary">
							Apply filters
						</button>
						<button type="reset">Clear filters</button>
					</form>
				</details>
			)}
			{busy ? (
				<p role="status">Loading practice history…</p>
			) : failed ? (
				<section role="alert">
					Could not load analytics. Check the date range and connection.
					<button type="button" onClick={() => apply(params)}>
						Retry
					</button>
				</section>
			) : (
				stats &&
				(stats.total ? (
					<>
						<div className="pa-controls">
							<span>Latest activity · {when(stats.history[0].date)}</span>
							<a href="#history">Interview history ↓</a>
						</div>
						<Results stats={stats} />
					</>
				) : (
					<section>
						<h2>
							{params
								? "No interviews match these filters"
								: "No interviews yet"}
						</h2>
						<p>
							{params
								? "Change or clear the filters to see more sessions."
								: "Start an interview to build your practice history. Estimates appear after an eligible answer."}
						</p>
						<Link className="more" to="/studio">
							Open Interview Studio
						</Link>
					</section>
				))
			)}
		</div>
	);
}
