import { useState, useEffect, useRef } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { History, ArrowLeft, Lightbulb, Trash2 } from "lucide-react";
import { api, request, date, type Item } from "./api";
import { useApp, useData } from "./common";
import { StudioSetup } from "./StudioSetup";
import { ProjectSummary, type Project } from "./Workbench";
import "./studio.css";

type Round = {
	assessment_version?: string;
	reference_source?: string;
	score_source?: string;
	observations?: { quote: string; detail: string; verdict: string }[];
	grading_status?: string;
	question_version?: number;
	rubric_version?: number;
	question_id?: string;

	evaluation_version?: string;
	question: string;
	topic: string;
	level: string;
	answer?: string;
	hint?: string;
	followup?: boolean;
	skipped?: boolean;
	evaluation_failed?: boolean;
	disposition?: string;
	profile_evidence?: string[];
	control_filtered?: boolean;
	score?: number | null;
	criteria?: Record<string, { score: number; reason: string; quote: string }>;
	correct?: string[];
	incorrect?: string[];
	missing?: string[];
	partial?: string[];
	review?: string;
	feedback?: string;
	reference?: string;
	uncertainty?: string;
};
type Scores = Record<string, number>;
type Report = {
	assessment_version?: string;
	attempted?: number;
	scored?: number;
	formative?: boolean;
	completed?: number;
	practiced?: string[];
	reference_only?: number;
	nonresponsive?: number;
	uncertain?: number;
	historical?: number;
	assessment?: string;
	total?: number;
	qualitative?: number;
	evaluation_version?: string;
	excluded?: number;
	overall: number | null;
	topics: Scores;
	criteria?: Scores;
	strengths: string[];
	weaknesses: string[];
	recommendations: string[];
	gaps?: string[];
	suggested?: string;
	answered: number;
	skipped: number;
	failed?: number;
	improved?: {
		topic: string;
		concept: string;
		question: number;
		previous: number;
	}[];
	demonstrated?: { topic: string; concept: string; question: number }[];
	insufficient?: number[];
	study_plan?: {
		topic: string;
		weakness: string;
		priority: string;
		difficulty: string;
		action: string;
		exercise: string;
		target: string;
		reason: string;
	}[];
	limitations?: string;
	unanswered: number;
	hints: number;
};
export type Session = Item<{
	repository?: Project;
	version?: number;
	setup: {
		assessment?: string;
		mode: string;
		model: string;
		provider: string;
		count: number;
		immediate?: boolean;
	};
	rounds: Round[];
	current?: Round;
	level: string;
	status: string;
	report?: Report;
	error?: string;
	working?: boolean;
	failure?: "unavailable" | "failed";
	phase?: "preparing" | "evaluating" | "retrying";
	early?: boolean;
	comparison?: { matched: string[]; unconfirmed: string[] };
}>;

function Points({ title, items }: { title: string; items?: string[] }) {
	if (!items) return null;
	return (
		<>
			<h3>{title}</h3>
			{items.length ? (
				<ul>
					{Array.from(new Set(items)).map((x) => (
						<li key={x}>{x}</li>
					))}
				</ul>
			) : (
				<p>None recorded</p>
			)}
		</>
	);
}
function ScoresList({ title, values }: { title: string; values?: Scores }) {
	if (!values) return null;
	return (
		<div>
			<h3>{title}</h3>
			{Object.entries(values).map(([k, v]) => (
				<div className="line" key={k}>
					{k}
					<small>{v} / 100</small>
				</div>
			))}
		</div>
	);
}
function Summary({ report: r, rounds }: { report: Report; rounds: Round[] }) {
	const eligible = rounds
		.map((t, i) => ({ t, i }))
		.filter(
			({ t }) =>
				t.assessment_version === "4.5" &&
				t.grading_status === "estimated" &&
				t.score != null &&
				t.score >= 0 &&
				t.score <= 100 &&
				t.disposition !== "manipulation" &&
				t.disposition !== "nonresponsive" &&
				!t.evaluation_failed &&
				!t.skipped,
		);
	const credited = eligible.flatMap(({ t, i }) => {
		const point =
			t.correct?.[0] ||
			t.observations?.find((o) => o.verdict === "demonstrated")?.quote;
		return point ? [`${t.topic} · Q${i + 1} · ${point}`] : [];
	});
	const high = Object.entries(r.topics ?? {})
		.filter(([k, v]) => v >= 80 && eligible.some(({ t }) => t.topic === k))
		.map(([k, v]) => {
			const n = eligible.filter(({ t }) => t.topic === k).length;
			return (
				k +
				" · " +
				v +
				"/100 · " +
				n +
				" scored" +
				(n < 3 ? " · Insufficient evidence for a pattern" : "")
			);
		});
	const gaps = r.gaps?.filter((x, i, all) => {
		const normalize = (v: string) =>
			v
				.toLowerCase()
				.replace(
					/(?:(?:claims|states|says) (?:that )?)?(?:bias is subtracted(?: from (?:the )?(?:total|sum))?|activation is calculated (?:using subtraction of bias|as sum of (?:weights and inputs|inputs and weights) minus (?:the )?bias)|bias subtraction)\.?$/,
					"bias subtraction",
				);
		return all.findIndex((y) => normalize(y) === normalize(x)) === i;
	});
	const estimated = r.assessment_version === "4.5";
	if (r.formative)
		return (
			<section>
				<h2>Interview report</h2>
				<p>
					{r.assessment === "structured"
						? "Structured Practice"
						: "AI Exploratory Practice"}{" "}
					· Formative feedback
				</p>
				<p>
					{r.answered} attempted · {r.completed} of {r.total} completed
					including {r.skipped} skipped · {r.unanswered} remaining
				</p>
				<p>
					{r.qualitative} with review prompts · {r.reference_only} reference
					only · {r.uncertain} uncertain · {r.nonresponsive} without an
					assessable response · {r.failed} unavailable
				</p>
				{!!r.historical && (
					<p>{r.historical} historical results preserved separately.</p>
				)}
				<Points title="Topics practiced" items={r.practiced} />
				<p>
					Compare your answers with the guidance below. AI feedback can be
					wrong. This practice does not measure mastery or hiring readiness.
				</p>
				<Link className="more" to="/performance">
					Performance Analytics
				</Link>
			</section>
		);
	return (
		<section>
			<h2>Interview report</h2>
			{estimated ? (
				<>
					<h3>AI-estimated practice score</h3>
					<p>
						{r.attempted} attempted · {r.completed} of {r.total} completed
						including {r.skipped} skipped · {r.unanswered} remaining
					</p>
					<p>
						{r.scored} scored · {r.failed} unavailable · {r.reference_only}{" "}
						reference only · {r.uncertain} uncertain · {r.nonresponsive} without
						an assessable response
					</p>
					{!!r.excluded && <p>{r.excluded} historical estimates excluded.</p>}
				</>
			) : (
				<>
					<p>Historical AI estimates · Earlier grading rules</p>
					{r.assessment && (
						<p>
							{r.assessment === "structured"
								? "Structured Assessment · AI-assisted rubric scores"
								: "AI Exploratory Practice · Provisional scores"}{" "}
							· {r.answered} of {r.total} scored · {r.qualitative ?? 0}{" "}
							qualitative only
						</p>
					)}
					{r.evaluation_version ? (
						<p>
							Evaluation version {r.evaluation_version} · {r.excluded ?? 0}{" "}
							older grades excluded
						</p>
					) : (
						<p>
							Historical report · Created before the current evidence checks.
							Review it separately.
						</p>
					)}
				</>
			)}
			<strong className="studio-score">
				{r.overall === null ? "No scored answers" : r.overall + " / 100"}
			</strong>
			{!estimated && r.criteria && (
				<p>
					{r.answered} scored · {r.failed ?? 0} unscored · {r.skipped} skipped ·{" "}
					{r.unanswered} unanswered · {r.hints} hints. Only scored answers enter
					the average. Hints have no penalty.
				</p>
			)}
			{estimated ? (
				<>
					<p>
						Only scored answers enter the average. AI estimates guide practice
						and can be wrong. They do not measure mastery or hiring readiness.
					</p>
					<Points title="Topics practiced" items={r.practiced} />
				</>
			) : (
				<p>
					AI feedback can be wrong. Check technical claims independently. Code
					is reviewed without execution.
				</p>
			)}
			<div className="studio-fields">
				<ScoresList
					title={estimated ? "Estimated topic scores" : "Topic scores"}
					values={r.topics}
				/>
				<ScoresList
					title={
						estimated ? "Estimated criterion averages" : "Criterion averages"
					}
					values={r.criteria}
				/>
			</div>
			{estimated ? (
				<>
					<Points title="High estimated topic scores" items={high} />
					<Points title="Explicitly credited answers" items={credited} />
				</>
			) : (
				<Points title="Strengths" items={r.strengths} />
			)}
			<Points title="Needs practice" items={r.weaknesses} />
			<Points
				title={estimated ? "Concepts to revisit" : "Knowledge gaps"}
				items={estimated ? gaps : r.gaps}
			/>
			<Points
				title={
					estimated ? "Strengths in your answers" : "Demonstrated knowledge"
				}
				items={r.demonstrated?.map(
					(x) => x.topic + " · " + x.concept + " (question " + x.question + ")",
				)}
			/>
			<Points
				title="Improved during this interview"
				items={r.improved?.map(
					(x) => x.concept + " · questions " + x.previous + " → " + x.question,
				)}
			/>
			{!!r.insufficient?.length && (
				<p>Insufficient evidence on questions {r.insufficient.join(", ")}.</p>
			)}
			{r.study_plan?.length ? (
				<>
					<h3>Improvement plan</h3>
					{r.study_plan.map((step) => (
						<div className="studio-evidence" key={step.topic}>
							<b>
								{step.topic} · {step.difficulty} · {step.priority} priority
							</b>
							<p>
								Focus on {step.weakness}. {step.reason}
							</p>
							<p>{step.action}</p>
							<p>{step.exercise}</p>
							<p>
								<strong>Goal</strong> · {step.target}
							</p>
						</div>
					))}
				</>
			) : (
				<Points title="Improvement plan" items={r.recommendations} />
			)}
			{!estimated && r.limitations && <p>{r.limitations}</p>}
			{r.suggested && <p>Next interview · {r.suggested}</p>}
			<Link className="more" to="/performance">
				Performance Analytics
			</Link>
		</section>
	);
}
function Formative({ turn: t }: { turn: Round }) {
	const status = t.grading_status;
	return (
		<>
			<h3>
				{status === "feedback"
					? "AI-assisted feedback"
					: status === "reference_only"
						? "Assessment uncertain · Reference only"
						: status === "uncertain"
							? "Assessment uncertain"
							: "No assessable response"}
			</h3>
			{t.control_filtered && (
				<p>
					Some instructions were filtered. Your original answer is preserved.
				</p>
			)}
			{t.uncertainty &&
				status !== "manipulation" &&
				status !== "nonresponsive" && <p>{t.uncertainty}</p>}
			{t.observations?.map((o) => (
				<div className="studio-evidence" key={o.quote + o.detail}>
					<strong>
						{o.verdict === "potential"
							? "Potential misconception"
							: "Compare your explanation"}
					</strong>
					<p>
						<q>{o.quote}</q>
					</p>
					<p>{o.detail}</p>
				</div>
			))}
			{!!t.profile_evidence?.length && (
				<Points
					title="Profile excerpts · Self-reported"
					items={t.profile_evidence}
				/>
			)}
			{t.reference && (
				<>
					<h3>
						{t.question_id
							? "Practice bank reference"
							: t.reference_source === "hypothetical"
								? "Hypothetical example"
								: "AI-generated reference · Verify independently"}
					</h3>
					<div className="studio-code">{t.reference}</div>
				</>
			)}
			<h3>Next practice activity</h3>
			<p>{t.review}</p>
		</>
	);
}
function Review({ turn: t, n }: { turn: Round; n: number }) {
	const estimated = t.grading_status === "estimated";
	return (
		<section>
			<small>
				Question {n} · {t.topic} · {t.level}
			</small>
			<h3>{t.question}</h3>
			{t.skipped ? (
				<p>Skipped</p>
			) : (
				<>
					<small>Your answer</small>
					<div className="studio-code">{t.answer}</div>
				</>
			)}
			{t.evaluation_failed && (
				<>
					<p className="studio-warning">
						Answer saved without a score. Evaluation failed.
					</p>
					{t.reference && <p>Practice bank reference only · {t.reference}</p>}
				</>
			)}
			{t.hint && <p>Hint used · {t.hint}</p>}
			{estimated ? (
				<h3>AI-estimated practice score</h3>
			) : t.assessment_version === "4.3.3" ||
				(t.assessment_version === "4.5" && t.score == null) ? (
				<Formative turn={t} />
			) : (
				t.grading_status && (
					<p>
						{t.grading_status === "rubric"
							? "AI-assisted rubric score"
							: t.grading_status === "provisional"
								? "Provisional AI score"
								: t.grading_status === "qualitative"
									? "Qualitative feedback only · Unscored"
									: t.grading_status === "unavailable"
										? "Evaluation unavailable"
										: t.grading_status === "manipulation"
											? "No assessable response"
											: t.grading_status}
					</p>
				)
			)}
			{t.question_id && (
				<small>
					Question {t.question_id} v{t.question_version} · Rubric v
					{t.rubric_version}
				</small>
			)}
			{!estimated && t.assessment_version !== "4.3.3" && t.score != null && (
				<small>
					Historical AI estimate ·{" "}
					{t.score_source === "local-zero"
						? "Local response rule"
						: t.grading_status === "rubric"
							? "Rubric-based"
							: t.grading_status === "provisional"
								? "Provisional"
								: "Earlier interview"}
				</small>
			)}
			{t.assessment_version !== "4.3.3" &&
				(t.score != null || t.grading_status === "qualitative") && (
					<>
						{!t.evaluation_version && (
							<small>Historical grade · Earlier evaluation rules</small>
						)}
						{t.score != null && (
							<strong className="studio-score">{t.score} / 100</strong>
						)}
						{!estimated && t.disposition && <p>{t.disposition}</p>}
						{t.control_filtered && (
							<p>
								Some text was filtered before review. Your original answer is
								shown above.
							</p>
						)}
						<details>
							<summary>
								{estimated
									? "AI-estimated criterion ratings"
									: "Criterion scores and evidence"}
							</summary>
							{Object.entries(t.criteria ?? {}).map(([k, c]) => (
								<div className="studio-evidence" key={k}>
									<b>
										{k} · {c.score}
									</b>
									<p>{c.reason}</p>
									{c.quote && <q>{c.quote}</q>}
								</div>
							))}
						</details>
						<Points
							title={
								estimated
									? t.reference_source === "hypothetical"
										? "Your self-reported examples"
										: "Strengths in your answer"
									: t.evaluation_version
										? "Evidence for correct points"
										: "Correct points"
							}
							items={t.correct}
						/>
						<Points
							title={estimated ? "Potential mistakes" : "Mistakes"}
							items={t.incorrect}
						/>
						{!!t.partial?.length && (
							<Points title="Partially explained" items={t.partial} />
						)}
						<Points title="Missing concepts" items={t.missing} />
						<h3>Feedback</h3>
						<p>
							{t.feedback} {t.review}
						</p>
						{t.uncertainty && <p>Uncertainty · {t.uncertainty}</p>}
						<Points
							title="Confirmed project excerpts"
							items={t.profile_evidence}
						/>
						{t.reference && (
							<>
								<h3>
									{estimated
										? t.question_id
											? "Practice bank reference"
											: t.reference_source === "hypothetical"
												? "Hypothetical example"
												: "AI-generated reference answer"
										: "Reference answer"}
								</h3>
								<div className="studio-code">{t.reference}</div>
							</>
						)}
					</>
				)}
		</section>
	);
}
export function Studio() {
	const { run, busy } = useApp();
	const [params, nav] = useSearchParams();
	const [sessions, reload, set] = useData<Session[]>("/items/interview", []);
	const current = sessions.find((s) => s.id === params.get("id"));
	const [answer, type] = useState("");
	const [message, notify] = useState("");
	const [waiting, wait] = useState("");
	const controller = useRef<AbortController | null>(null);
	const b = current?.body;
	const q = b?.current;
	const r = b?.report;
	const locked = busy || b?.working || !!waiting;
	useEffect(() => {
		if (!b?.working && !(waiting && current)) return;
		const timer = setInterval(reload, 2000);
		return () => clearInterval(timer);
	}, [b?.working, reload, waiting, current]);
	function send(path: string, data: object, label: string) {
		if (controller.current) return;
		run(async () => {
			const control = new AbortController();
			controller.current = control;
			wait(label);
			notify("");
			try {
				const item: Session = await (
					await request(path, data, "POST", control.signal)
				).json();
				set((prev) => [item, ...prev.filter((p) => p.id !== item.id)]);
				if (
					item.body.current?.question !== q?.question ||
					item.body.current?.answer
				)
					type("");
				nav({ id: item.id });
			} catch (e) {
				notify(
					control.signal.aborted
						? "Stopped waiting. The server may finish. Check saved history before retrying."
						: String(e),
				);
				reload();
			} finally {
				wait("");
				controller.current = null;
			}
		});
	}
	function act(action: string) {
		if (!current) return;
		if (
			action === "end" &&
			!confirm("Finish now? Unanswered questions will be excluded.")
		)
			return;
		if (
			action === "continue_unscored" &&
			!confirm(
				"Keep this answer without a score? This uses one question and cannot be undone.",
			)
		)
			return;
		if (action === "skip" && answer && !confirm("Skip and discard this draft?"))
			return;
		send(
			(b?.version === 2 ? "/studio/" : "/interviews/") + current.id,
			{
				revision: current.updated,
				action,
				answer: action === "answer" ? answer : "",
			},
			action === "answer" ? "Submitting your answer…" : "Updating interview…",
		);
	}
	const notice = (
		<>
			{message && <p role="alert">{message}</p>}
			{waiting && (
				<div className="row" role="status">
					{waiting}
					<button type="button" onClick={() => controller.current?.abort()}>
						Stop waiting
					</button>
				</div>
			)}
		</>
	);
	if (current && b) {
		const practice = b.setup.mode === "Practice" || b.setup.immediate;
		const done = b.rounds.length;
		return (
			<div className="studio workspace4">
				<button
					type="button"
					disabled={busy}
					onClick={() => {
						type("");
						notify("");
						nav({});
						reload();
					}}
				>
					<ArrowLeft />
					All interviews
				</button>
				<h1>{current.name}</h1>
				{b.repository && (
					<details>
						<summary>
							Project sample · {b.repository.commit.slice(0, 8)}
						</summary>
						<ProjectSummary project={b.repository} />
					</details>
				)}
				<p>
					{b.setup.assessment === "structured"
						? "Structured Practice · "
						: b.setup.assessment
							? "AI Exploratory Practice · "
							: ""}
					{b.setup.mode ?? "Legacy interview"} · {b.setup.model} · {done} of{" "}
					{b.setup.count} completed {b.early && "· Ended early"}
				</p>
				{notice}
				{b.comparison && (
					<details>
						<summary>Profile and role comparison</summary>
						<p>
							Exact mentions only. Missing evidence does not establish a skill
							gap.
						</p>
						<Points title="Matched" items={b.comparison.matched} />
						<Points title="Unconfirmed" items={b.comparison.unconfirmed} />
					</details>
				)}
				{r ? (
					<Summary report={r} rounds={b.rounds} />
				) : (
					<section>
						<progress
							aria-label="Interview progress"
							max={b.setup.count}
							value={done}
						/>
						{b.status === "paused" ? (
							<>
								<h2>Interview paused</h2>
								<button
									type="button"
									className="primary"
									disabled={locked}
									onClick={() => act("resume")}
								>
									Resume interview
								</button>
							</>
						) : (
							<>
								{b.error && <p role="alert">{b.error}</p>}
								{b.working && (
									<p role="status">
										{b.phase === "retrying"
											? "Automatic retry in progress…"
											: b.phase === "evaluating"
												? "Answer saved · evaluating…"
												: "Preparing the next question…"}
									</p>
								)}
								{q && (
									<>
										<small className="studio-meta">
											Question {done + 1} of {b.setup.count} · {q.topic} ·{" "}
											{q.level}
											{q.followup && " · Follow-up"}
										</small>
										<h2 className="studio-question">{q.question}</h2>
										{q.hint && <p className="studio-hint">{q.hint}</p>}
										{q.answer ? (
											<>
												<b>
													Answer saved ·{" "}
													{b.failure === "failed"
														? "evaluation failed after validation"
														: b.failure === "unavailable"
															? "evaluation temporarily unavailable"
															: "evaluation pending"}
												</b>
												{!b.working && (
													<p>
														Retry the saved answer or keep it unscored and move
														on. The report will mark feedback as unavailable.
													</p>
												)}
												<div className="studio-code">{q.answer}</div>
											</>
										) : (
											<>
												<textarea
													aria-label="Your answer"
													placeholder="Your answer"
													spellCheck={false}
													disabled={locked}
													maxLength={b.version === 2 ? 8000 : 5000}
													value={answer}
													onChange={(e) => type(e.target.value)}
												/>
												<small>
													{b.setup.provider === "groq"
														? "Groq receives your answer and interview context. Remove sensitive details."
														: "Multiline text and code supported."}{" "}
													{practice
														? "Feedback after each answer."
														: "Feedback after completion."}
												</small>
												<div className="row">
													<button
														className="primary"
														type="button"
														disabled={locked || !answer.trim()}
														onClick={() => act("answer")}
													>
														Submit answer
													</button>
													{practice && !q.hint && (
														<button
															type="button"
															disabled={locked}
															onClick={() => act("hint")}
														>
															<Lightbulb />
															Hint
														</button>
													)}
													<button
														type="button"
														disabled={locked}
														onClick={() => act("skip")}
													>
														Skip question
													</button>
												</div>
											</>
										)}
									</>
								)}
								{(!q || q.answer) && (
									<button
										type="button"
										className="primary"
										disabled={locked}
										onClick={() => act("retry")}
									>
										{q ? "Retry evaluation" : "Retry question"}
									</button>
								)}
								{b.version === 2 && q?.answer && (
									<button
										type="button"
										disabled={locked}
										onClick={() => act("continue_unscored")}
									>
										Continue unscored
									</button>
								)}
								<div className="row studio-block">
									<button
										type="button"
										disabled={locked}
										onClick={() => act("pause")}
									>
										Pause
									</button>
									<button
										type="button"
										disabled={locked || !!q?.answer}
										onClick={() => act("end")}
									>
										End interview
									</button>
								</div>
							</>
						)}
					</section>
				)}
				{done > 0 && (
					<h2>
						{r
							? "Question review"
							: practice
								? "Practice feedback"
								: "Submitted answers"}
					</h2>
				)}
				{b.rounds
					.map((t, i) => <Review key={t.question} turn={t} n={i + 1} />)
					.reverse()}
			</div>
		);
	}
	return (
		<div className="studio">
			<h1>Interview Studio</h1>
			<p>Practice a skill, prepare for a role or simulate an interview.</p>
			{notice}
			<div className="studio-layout">
				<StudioSetup
					subject={params.get("subject")}
					start={(data) =>
						send("/studio", data, "Preparing the first question…")
					}
				/>
				<section>
					<h2>
						<History /> Interview history
					</h2>
					{!sessions.length && (
						<p>
							Start your first interview. You can pause here and return to your
							answers and reports.
						</p>
					)}
					{["In progress", "Completed"].map((group) => {
						const items = sessions.filter(
							(s) => (s.body.status === "complete") === (group === "Completed"),
						);
						return items.length ? (
							<div key={group}>
								<h3>{group}</h3>
								{items.map((s) => (
									<div className="line" key={s.id}>
										<button
											type="button"
											disabled={busy}
											onClick={() => {
												notify("");
												type("");
												nav({ id: s.id });
												reload();
											}}
										>
											<span>
												{s.name}
												<small>
													{date(s.updated)} · {s.body.status} ·{" "}
													{s.body.rounds.length}/{s.body.setup.count}
												</small>
											</span>
										</button>
										<button
											type="button"
											disabled={busy || s.body.working}
											aria-label={"Delete " + s.name}
											onClick={() => {
												if (confirm("Delete this interview and its report?"))
													run(async () => {
														await api(
															"/items/interview/" + s.id,
															undefined,
															"DELETE",
														);
														reload();
													});
											}}
										>
											<Trash2 />
										</button>
									</div>
								))}
							</div>
						) : null;
					})}
				</section>
			</div>
		</div>
	);
}
