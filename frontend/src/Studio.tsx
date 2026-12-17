import { useState } from "react";
import { useSearchParams, Link } from "react-router-dom";
import { Drop, useApp, useData } from "./common";
import { api, upload, date, type Item } from "./api";

type Profile = Item<Record<string, string[]>>;
type Round = {
	question: string;
	topic: string;
	answer: string;
	score?: number;
	feedback?: string;
	review?: string;
	reference?: string;
};
export type Session = Item<{
	setup: { count: number };
	rounds: Round[];
	current: { question: string; hint?: string };
	level: string;
	status: string;
	report?: {
		overall: number | null;
		topics: Record<string, number>;
		strengths: string[];
		weaknesses: string[];
		recommendations: string[];
	};
}>;
const kinds = [
	"Resume",
	"Project",
	"Technical",
	"DSA",
	"Core CS",
	"AI/ML",
	"System design",
	"HR",
	"Job description",
];
export function Studio() {
	const { run, busy } = useApp();
	const [profiles, refresh] = useData<Profile[]>("/items/resume", []);
	const [sessions, reload] = useData<Session[]>("/items/interview", []);
	const [params, nav] = useSearchParams();
	const [edit, set] = useState<Profile>();
	const [answer, type] = useState("");
	const [setup, update] = useState({
		role: "Software developer",
		kind: "Technical",
		count: 5,
		level: "Intermediate",
		topics: "",
		description: "",
		resume: "",
		immediate: true,
	});
	const current = sessions.find((x) => x.id === params.get("id"));
	function open(s: Session) {
		reload();
		type("");
		nav({ id: s.id });
	}
	function action(op: string) {
		if (current)
			run(async () => {
				const s = await api<Session>("/interviews/" + current.id, {
					action: op,
					answer,
					revision: current.updated,
				});
				reload();
				if (op === "answer" || op === "skip") type("");
				nav({ id: s.id });
			});
	}
	if (current) {
		const b = current.body,
			r = b.report;
		return (
			<>
				<button type="button" onClick={() => nav({})}>
					← All interviews
				</button>
				<h1>{current.name}</h1>
				<p>
					{b.status} · {b.rounds.length} of {b.setup.count} completed ·{" "}
					{b.level}
				</p>
				{r ? (
					<section>
						<h2>{r.overall === null ? "No answers" : r.overall + " / 100"}</h2>
						<p>AI practice feedback only. Scores are not hiring decisions.</p>
						{Object.entries(r.topics).map(([k, v]) => (
							<div className="line" key={k}>
								{k} · {v}/100
							</div>
						))}
						<p>Strengths · {r.strengths.join(", ") || "—"}</p>
						<p>Review · {r.weaknesses.join(", ") || "—"}</p>
						{r.recommendations.map((t) => (
							<p key={t}>{t}</p>
						))}
						<Link className="more" to="/performance">
							Performance history
						</Link>
					</section>
				) : (
					<section>
						{b.status === "paused" ? (
							<button
								type="button"
								className="primary"
								disabled={busy}
								onClick={() => action("resume")}
							>
								Resume interview
							</button>
						) : (
							<>
								<h3>{b.current.question}</h3>
								<p>{b.current.hint}</p>
								<textarea
									placeholder="Your answer"
									value={answer}
									maxLength={5000}
									onChange={(e) => type(e.target.value)}
								/>
								<div className="row">
									<button
										type="button"
										className="primary"
										disabled={busy || !answer.trim()}
										onClick={() => action("answer")}
									>
										Submit answer
									</button>
									{["hint", "skip", "pause"].map((op) => (
										<button
											type="button"
											key={op}
											disabled={busy}
											onClick={() => action(op)}
										>
											{op}
										</button>
									))}
								</div>
							</>
						)}
						<button
							type="button"
							disabled={busy}
							onClick={() => {
								if (confirm("Finish this interview now?")) action("end");
							}}
						>
							End interview
						</button>
					</section>
				)}
				{b.rounds
					.slice()
					.reverse()
					.map((q) => (
						<section key={q.question}>
							<h3>{q.question}</h3>
							<p>{q.answer || "Skipped"}</p>
							{q.score !== undefined && (
								<>
									<b>
										{q.score}/100 · {q.topic}
									</b>
									<p>{q.feedback}</p>
									<b>Reference answer</b>
									<p>{q.reference}</p>
									<p>{q.review}</p>
								</>
							)}
						</section>
					))}
			</>
		);
	}
	return (
		<>
			<h1>Interview Studio</h1>
			<section>
				<h3>Resume profiles</h3>
				<Drop
					label="Upload a resume for review"
					onFile={(file) =>
						run(async () => {
							const profile = await upload<Profile>("/resumes", file);
							refresh();
							set(profile);
						})
					}
				/>
				{profiles.map((p) => (
					<div key={p.id} className="line">
						{p.name}
						<button type="button" onClick={() => set(p)}>
							Review
						</button>
						<button
							type="button"
							onClick={() => {
								if (
									confirm(
										"Delete this profile? Existing interviews will keep their history and continue without it.",
									)
								)
									run(async () => {
										await api("/items/resume/" + p.id, undefined, "DELETE");
										reload();
										refresh();
										set(undefined);
										update({ ...setup, resume: "" });
									});
							}}
						>
							Delete
						</button>
					</div>
				))}
				{edit && (
					<div className="fields">
						<p>Check the extracted details. Enter one value per line.</p>
						{Object.entries(edit.body).map(([key, values]) => (
							<label key={key}>
								{key}
								<textarea
									value={values.join("\n")}
									onChange={(e) =>
										set({
											...edit,
											body: { ...edit.body, [key]: e.target.value.split("\n") },
										})
									}
								/>
							</label>
						))}
						<button
							type="button"
							className="primary"
							disabled={busy}
							onClick={() =>
								run(async () => {
									await api("/resumes/" + edit.id, edit.body, "PUT");
									update({ ...setup, resume: edit.id, kind: "Resume" });
									set(undefined);
									refresh();
								})
							}
						>
							Save and select
						</button>
					</div>
				)}
			</section>
			<h2>Start a session</h2>
			<section className="fields">
				<label>
					Target role
					<input
						value={setup.role}
						onChange={(e) => update({ ...setup, role: e.target.value })}
					/>
				</label>
				<label>
					Resume
					<select
						value={setup.resume}
						onChange={(e) => update({ ...setup, resume: e.target.value })}
					>
						<option value="">None</option>
						{profiles.map((p) => (
							<option key={p.id} value={p.id}>
								{p.name}
							</option>
						))}
					</select>
				</label>
				<label>
					Interview type
					<select
						value={setup.kind}
						onChange={(e) => update({ ...setup, kind: e.target.value })}
					>
						{kinds.map((k) => (
							<option key={k}>{k}</option>
						))}
					</select>
				</label>
				<label>
					Difficulty
					<select
						value={setup.level}
						onChange={(e) => update({ ...setup, level: e.target.value })}
					>
						{["Beginner", "Intermediate", "Advanced"].map((k) => (
							<option key={k}>{k}</option>
						))}
					</select>
				</label>
				<label>
					Questions
					<input
						type="number"
						min={1}
						max={20}
						value={setup.count}
						onChange={(e) =>
							update({ ...setup, count: Number(e.target.value) })
						}
					/>
				</label>
				<label>
					Topics
					<input
						value={setup.topics}
						onChange={(e) => update({ ...setup, topics: e.target.value })}
					/>
				</label>
				<label>
					Job description
					<textarea
						value={setup.description}
						onChange={(e) => update({ ...setup, description: e.target.value })}
					/>
				</label>
				<label>
					<input
						type="checkbox"
						checked={setup.immediate}
						onChange={() => update({ ...setup, immediate: !setup.immediate })}
					/>
					Show feedback after each answer
				</label>
				<button
					type="button"
					disabled={busy}
					className="primary"
					onClick={() => run(async () => open(await api("/interviews", setup)))}
				>
					Start interview
				</button>
			</section>
			<h2>Session history</h2>
			{sessions.map((s) => (
				<div className="line" key={s.id}>
					<button type="button" onClick={() => open(s)}>
						{s.name} · {s.body.status} · {date(s.updated)}
					</button>
					<button
						type="button"
						onClick={() => {
							if (confirm("Delete session and report?"))
								run(async () => {
									await api("/items/interview/" + s.id, undefined, "DELETE");
									reload();
								});
						}}
					>
						Delete
					</button>
				</div>
			))}
		</>
	);
}
