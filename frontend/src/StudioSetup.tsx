import { useState } from "react";
import { Link } from "react-router-dom";
import { ArrowRight, SlidersHorizontal } from "lucide-react";
import { api, upload, date, type Item } from "./api";
import { useData, useApp } from "./common";

type Fields = Record<string, string[]>;
type Profile = Item<Fields>;

const kinds = [
	"Technical",
	"Resume",
	"Job description",
	"Mixed placement",
	"HR",
];
const profileKeys = [
	"skills",
	"languages",
	"frameworks",
	"technologies",
	"tools",
	"databases",
	"soft_skills",
	"spoken",
	"projects",
	"education",
	"experience",
	"internships",
	"certifications",
	"achievements",
	"github",
	"links",
];
const jobKeys = [
	"eligibility",
	"required",
	"preferred",
	"responsibilities",
	"experience",
	"topics",
	"qualifications",
	"education",
	"behavioral",
];
const blank = (keys: string[]) => Object.fromEntries(keys.map((k) => [k, []]));
const lines = (v: string[]) => v.map((x) => x.trim()).filter(Boolean);
const labels: Record<string, string> = {
	eligibility: "Eligibility",
	education: "Education",
	languages: "Programming languages",
	frameworks: "Frameworks and libraries",
	tools: "Developer tools",
	soft_skills: "Soft skills",
	spoken: "Spoken languages",
	github: "GitHub URLs",
	links: "Other profile and certificate URLs",
	required: "Required technical skills",
	preferred: "Preferred technical skills",
	behavioral: "Behavioral expectations",
	topics: "Technical topics",
	experience: "Experience",
	qualifications: "Qualifications",
};
const groups: Record<string, string[]> = {
	"Technical background": [
		"skills",
		"languages",
		"frameworks",
		"technologies",
		"tools",
		"databases",
	],
	"Projects and experience": [
		"projects",
		"experience",
		"internships",
		"achievements",
	],
	"Education and credentials": ["education", "certifications"],
	"Communication and links": ["soft_skills", "spoken", "github", "links"],
};
function Editor({
	fields,
	set,
}: {
	fields: Fields;
	set: (next: Fields) => void;
}) {
	return (
		<>
			<p>One entry per line. Leave unknown details blank.</p>
			{Object.entries(
				"required" in fields
					? {
							"Skills and duties": [
								"required",
								"preferred",
								"topics",
								"responsibilities",
							],
							"Candidate requirements": [
								"eligibility",
								"education",
								"qualifications",
								"experience",
								"behavioral",
							],
						}
					: groups,
			).map(([name, keys]) => (
				<fieldset key={name}>
					<legend>{name}</legend>
					<div className="studio-fields">
						{keys.map((key) => (
							<label key={key}>
								{labels[key] ?? key}
								<textarea
									rows={
										[
											"experience",
											"projects",
											"required",
											"responsibilities",
										].includes(key)
											? 5
											: 3
									}
									maxLength={14000}
									value={(fields[key] ?? []).join("\n")}
									placeholder="Not listed"
									onChange={(e) =>
										set({ ...fields, [key]: e.target.value.split("\n") })
									}
								/>
							</label>
						))}
					</div>
				</fieldset>
			))}
		</>
	);
}
function tidy(fields: Fields) {
	return Object.fromEntries(
		Object.entries(fields).map(([k, v]) => [k, lines(v)]),
	);
}
function valid(fields: Fields) {
	return Object.values(fields).every(
		(v) => v.length <= 60 && v.every((entry) => entry.length <= 1200),
	);
}
export function StudioSetup({
	start,
	subject,
}: {
	subject?: string | null;
	start: (setup: object) => void;
}) {
	const { prefs, ready, busy, run } = useApp();
	const [options] = useData<string[]>("/studio/options", []);
	const [coverage] = useData<Record<string, Record<string, number>>>(
		"/studio/coverage",
		{},
	);
	const [assessment, method] = useState("exploratory");
	const structured = assessment === "structured";
	const subjects = structured ? Object.keys(coverage) : options;
	const [profiles, refresh] = useData<Profile[]>("/items/resume", []);
	const [role, target] = useState("Software developer");
	const [kind, choose] = useState("Technical");
	const [selection, pick] = useState<string[]>();
	const topics = selection ?? [
		subject && options.includes(subject) ? subject : "Python",
	];
	const [level, difficulty] = useState("Adaptive");
	const [count, limit] = useState(5);
	const [mode, switchMode] = useState("Practice");
	const [model, select] = useState(prefs.model);
	const [resume, attach] = useState("");
	const [warnings, setWarnings] = useState<string[]>([]);
	const [edit, setEdit] = useState<Fields>();
	const [editing, setEditing] = useState("");
	const [text, paste] = useState("");
	const [job, change] = useState<Fields>();
	const [approved, approve] = useState(false);
	const [reviewed, review] = useState(false);
	const technical = kind === "Technical" || kind === "Mixed placement";
	const needsJob = kind === "Job description";
	const useProfile =
		needsJob || kind === "Resume" || kind === "Mixed placement";
	const selected = useProfile
		? profiles.find((x) => x.id === resume)
		: undefined;
	const online = prefs.provider === "groq";
	const models = online ? ready.groq_models : [prefs.model];
	const allowed = online
		? prefs.groq_consent && ready.groq
		: prefs.provider === "local";
	const jobValid =
		job &&
		valid(job) &&
		[...job.required, ...job.responsibilities, ...job.topics].some((v) =>
			v.trim(),
		);
	function available(t: string, l: string) {
		const counts = coverage[t] ?? {};
		return l === "Adaptive"
			? Object.values(counts).reduce((sum, n) => sum + n, 0)
			: (counts[l] ?? 0);
	}
	const capacity = topics.reduce((sum, t) => sum + available(t, level), 0);
	const supported =
		!structured ||
		(capacity >= count && topics.every((t) => available(t, level) > 0));
	const canStart =
		supported &&
		allowed &&
		role.trim() &&
		models.includes(model) &&
		(!technical || topics.length) &&
		(!needsJob || (approved && jobValid)) &&
		(kind !== "Resume" || selected) &&
		(!selected || reviewed) &&
		!(useProfile && edit);
	function save() {
		if (!edit) return;
		run(async () => {
			const item = await api<Profile>(
				"/studio/profiles" + (editing ? "?uid=" + editing : ""),
				tidy(edit),
			);
			refresh();
			attach(item.id);
			setEdit(undefined);
			review(true);
		});
	}
	return (
		<section>
			<h2>
				<SlidersHorizontal /> New interview
			</h2>
			<label>
				Assessment method
				<select
					value={assessment}
					onChange={(e) => {
						method(e.target.value);
						choose("Technical");
						pick(["Python"]);
						difficulty("Adaptive");
						limit(5);
						attach("");
						review(false);
						setEdit(undefined);
					}}
				>
					<option value="exploratory">AI Exploratory Practice</option>
					<option value="structured">Structured Practice</option>
				</select>
			</label>
			<p>
				{structured
					? "Practice with curated technical questions, reference explanations and AI-estimated practice scores."
					: "Practice with personalized AI-generated questions, detailed feedback and AI-estimated practice scores."}
			</p>

			<div className="studio-fields">
				<label>
					Interview type
					<select
						value={kind}
						disabled={structured}
						onChange={(e) => {
							choose(e.target.value);
							review(false);
							attach("");
							setEdit(undefined);
						}}
					>
						{kinds.map((k) => (
							<option key={k}>{k}</option>
						))}
					</select>
				</label>
				<label>
					Target role
					<input
						maxLength={120}
						value={role}
						onChange={(e) => {
							target(e.target.value);
							approve(false);
						}}
					/>
				</label>
				<label>
					Difficulty
					<select value={level} onChange={(e) => difficulty(e.target.value)}>
						{["Adaptive", "Beginner", "Intermediate", "Advanced"].map((x) => (
							<option
								key={x}
								disabled={structured && topics.some((t) => !available(t, x))}
							>
								{x}
							</option>
						))}
					</select>
				</label>
				<label>
					Questions
					<select
						aria-label="Questions"
						value={count}
						onChange={(e) => limit(Number(e.target.value))}
					>
						{(structured ? [1, 3, 5, 10, 15, 20] : [5, 10, 15, 20]).map((n) => (
							<option key={n} disabled={structured && n > capacity}>
								{n}
							</option>
						))}
					</select>
				</label>
				<label>
					Interview mode
					<select value={mode} onChange={(e) => switchMode(e.target.value)}>
						<option>Practice</option>
						<option>Simulation</option>
					</select>
				</label>
				<label>
					AI model
					<select value={model} onChange={(e) => select(e.target.value)}>
						{models.map((x) => (
							<option value={x} key={x}>
								{online
									? x.endsWith("120b")
										? "Advanced · "
										: "Fast · "
									: "Local · "}
								{x}
							</option>
						))}
					</select>
				</label>
			</div>
			<p>
				{mode === "Practice"
					? "Hints and feedback after each answer."
					: "Feedback stays private until the final report."}{" "}
				Follow-ups and skips use one question each.
			</p>
			{technical && (
				<fieldset>
					<legend>Technical subjects</legend>
					{structured && (
						<p role="status">
							{capacity} curated questions available. Adaptive uses the nearest
							available difficulty.{" "}
							{!supported &&
								"Reduce the count, select other subjects or choose Adaptive."}
						</p>
					)}
					<div className="row">
						{subjects.map((t) => (
							<button
								key={t}
								type="button"
								aria-pressed={topics.includes(t)}
								onClick={() =>
									pick(
										topics.includes(t)
											? topics.filter((x) => x !== t)
											: [...topics, t],
									)
								}
							>
								{t}
								{structured && ` (${available(t, level)})`}
							</button>
						))}
					</div>
					<button
						type="button"
						onClick={() =>
							pick(topics.length === subjects.length ? [] : subjects)
						}
					>
						{" "}
						{topics.length === subjects.length
							? "Clear subjects"
							: "Mix all subjects"}
					</button>
					{!topics.length && <p>Choose at least one subject.</p>}
					{topics.length > count && (
						<p>
							The plan starts with the first {count} selected subjects.
							Behavioral questions also take slots in Mixed placement.
						</p>
					)}
				</fieldset>
			)}
			{needsJob && (
				<div className="studio-block">
					<h3>Job requirements</h3>
					<label>
						Paste job description
						<textarea
							maxLength={14000}
							value={text}
							onChange={(e) => {
								paste(e.target.value);
								approve(false);
								change(undefined);
							}}
						/>
					</label>
					<div className="row">
						<button
							type="button"
							disabled={!text.trim() || busy}
							onClick={() =>
								run(async () => {
									const { role: title, ...fields } = await api<{
										role: string;
										required: string[];
										preferred: string[];
										experience: string[];
										topics: string[];
										responsibilities: string[];
									}>("/studio/job", { text });
									if (title) target(title);
									change(fields);
									approve(false);
								})
							}
						>
							Extract requirements
						</button>
						<button
							type="button"
							onClick={() => {
								change(blank(jobKeys));
								approve(false);
							}}
						>
							Enter manually
						</button>
					</div>
					{job && (
						<>
							<p>
								Keep one complete requirement on each line. Check topics after
								editing requirements. Leave out contact details.
							</p>
							<Editor
								fields={job}
								set={(v) => {
									change(v);
									approve(false);
								}}
							/>
							{!jobValid && (
								<p>
									Enter a requirement, responsibility or topic. Limit each field
									to 60 lines of 1,200 characters.
								</p>
							)}
							<label>
								<input
									type="checkbox"
									checked={approved}
									onChange={(e) => approve(e.target.checked)}
								/>
								I reviewed the requirements and target role
							</label>
						</>
					)}
				</div>
			)}
			{useProfile && (
				<div className="studio-block">
					<h3>Candidate profile {kind !== "Resume" && "· optional"}</h3>
					<p>
						Extraction runs locally. Remove personal details before saving.
						Review a saved profile to use it here.
					</p>
					<label>
						Upload resume · PDF, DOCX, TXT or Markdown
						<input
							type="file"
							accept=".pdf,.docx,.txt,.md"
							disabled={busy}
							onChange={(e) => {
								const file = e.target.files?.[0];
								e.target.value = "";
								if (file)
									run(async () => {
										const { warnings: notes, ...fields } = await upload<Fields>(
											"/studio/profile",
											file,
										);
										setEditing("");
										setWarnings(notes ?? []);
										setEdit(fields);
										review(false);
									});
							}}
						/>
					</label>
					<button
						type="button"
						onClick={() => {
							setEditing("");
							setWarnings([]);
							setEdit(blank(profileKeys));
						}}
					>
						Add manually
					</button>
					{profiles.map((p) => (
						<div className="line" key={p.id}>
							<span>
								{selected?.id === p.id ? "Selected · " : ""}
								{p.body.skills.slice(0, 3).join(", ") || p.name} ·{" "}
								{date(p.updated)}
							</span>
							<button
								type="button"
								onClick={() => {
									setEditing(p.id);
									setWarnings([]);
									setEdit({ ...blank(profileKeys), ...p.body });
								}}
							>
								Review
							</button>
							<button
								type="button"
								disabled={busy}
								onClick={() => {
									if (
										confirm(
											"Delete this profile? Existing interview history will remain.",
										)
									)
										run(async () => {
											await api("/items/resume/" + p.id, undefined, "DELETE");
											refresh();
											setEdit(undefined);
											attach("");
										});
								}}
							>
								Delete
							</button>
						</div>
					))}
					{selected && (
						<button type="button" onClick={() => attach("")}>
							Remove selection
						</button>
					)}
					{edit && (
						<>
							<p>
								Check section boundaries, wrapped lines and link targets before
								saving. Link targets stay local.
							</p>
							{warnings.map((w) => (
								<p role="status" key={w}>
									{w}
								</p>
							))}
							<Editor fields={edit} set={setEdit} />
							{!valid(edit) && (
								<p>Limit fields to 60 lines of 1,200 characters each.</p>
							)}
							<div className="row">
								<button
									type="button"
									className="primary"
									disabled={busy || !valid(edit)}
									onClick={save}
								>
									Save and select
								</button>
								<button type="button" onClick={() => setEdit(undefined)}>
									Cancel
								</button>
							</div>
						</>
					)}
				</div>
			)}
			<div className="studio-block">
				<p>
					{online
						? "Groq receives the role, relevant confirmed profile and job fields, questions and answers. Remove sensitive details before submitting."
						: "Questions and answers use your local Ollama model."}
				</p>
				{!allowed && (
					<p>
						Choose local Ollama or configure Groq and acknowledge data sharing
						in <Link to="/settings">Settings</Link>.
					</p>
				)}
				<button
					type="button"
					className="primary"
					disabled={busy || !canStart}
					onClick={() =>
						start({
							assessment,
							role,
							kind,
							level,
							count,
							model,
							mode,
							provider: prefs.provider,
							topics: technical ? topics : [],
							resume: selected?.id ?? "",
							profile_revision: selected?.updated,
							job: needsJob && job ? { ...tidy(job), role } : null,
							request: crypto.randomUUID(),
						})
					}
				>
					Start interview <ArrowRight />
				</button>
			</div>
		</section>
	);
}
