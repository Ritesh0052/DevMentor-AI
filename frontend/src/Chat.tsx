import { useState, useEffect, useRef } from "react";
import { Link, useSearchParams } from "react-router-dom";
import {
	Send,
	Square,
	Plus,
	RefreshCw,
	Trash2,
	Pencil,
	Download,
	Paperclip,
	MessageSquare,
} from "lucide-react";
import {
	api,
	stream,
	upload,
	date,
	type Turn,
	type Item,
	type Library,
} from "./api";
import { useApp, useData, Answer, CopyButton, Drop } from "./common";

export function LibraryPage() {
	const [docs, refresh] = useData<Library[]>("/items/doc", []);
	const [ids, set] = useState<string[]>([]),
		[filter, search] = useState("");
	const { run, busy, error } = useApp();
	const [jobs, show] = useState<
		{ id: string; name: string; done: number; total: number }[]
	>([]);
	const [query, change] = useState("");
	const [matches, setMatches] = useState<import("./api").Source[]>([]);
	useEffect(() => {
		if (!busy) {
			show([]);
			return;
		}
		const timer = setInterval(
			() => api<typeof jobs>("/documents/progress").then(show).catch(error),
			1000,
		);
		return () => clearInterval(timer);
	}, [busy, error]);
	return (
		<>
			<h1>Knowledge base</h1>
			<p>Choose up to ten documents to ask questions with citations.</p>
			<Drop
				label={busy ? "Processing…" : "Drop a document or browse"}
				onFile={(file) =>
					run(async () => {
						await upload("/documents", file);
						refresh();
					})
				}
			/>
			{busy &&
				jobs.map((j) => (
					<label key={j.id}>
						{j.name} · {j.done}/{j.total} chunks{" "}
						<progress value={j.done} max={j.total || 1} />
					</label>
				))}
			{ids.length > 0 && (
				<>
					<div className="row">
						<input
							placeholder="Search selected documents"
							value={query}
							onChange={(e) => change(e.target.value)}
						/>
						<button
							type="button"
							disabled={busy || !query.trim()}
							onClick={() =>
								run(async () =>
									setMatches(await api("/search", { ids, question: query })),
								)
							}
						>
							Search content
						</button>
					</div>
					{matches.map((m) => (
						<details key={m.filename + m.chunk}>
							<summary>
								{m.filename} · {m.section} {m.page ? "p. " + m.page : ""} · #
								{Number(m.chunk) + 1}
							</summary>
							{m.text}
						</details>
					))}
				</>
			)}
			<div className="row">
				<input
					placeholder="Filter files"
					value={filter}
					onChange={(e) => search(e.target.value)}
				/>
				{!!ids.length && (
					<Link className="primary" to={"/chat?docs=" + ids.join(",")}>
						Ask about {ids.length} files
					</Link>
				)}
			</div>
			<section>
				{docs
					.filter((d) => d.name.toLowerCase().includes(filter.toLowerCase()))
					.map((d) => (
						<div className="line" key={d.id}>
							<label>
								<input
									type="checkbox"
									checked={ids.includes(d.id)}
									disabled={!ids.includes(d.id) && ids.length >= 10}
									onChange={() => {
										setMatches([]);
										set(
											ids.includes(d.id)
												? ids.filter((i) => i !== d.id)
												: [...ids, d.id],
										);
									}}
								/>
								{d.name}
								<small>
									{d.body.model} · {d.body.chunks ?? 0} chunks ·{" "}
									{d.body.dimension} dimensions · {date(d.updated)}
								</small>
							</label>
							<button
								type="button"
								disabled={busy}
								title="Re-index"
								onClick={() =>
									run(async () => {
										await api("/documents/" + d.id + "/index", {});
										refresh();
									})
								}
							>
								<RefreshCw />
							</button>
							<button
								type="button"
								title="Delete"
								disabled={busy}
								onClick={() => {
									if (confirm("Delete document and index?"))
										run(async () => {
											await api("/items/doc/" + d.id, undefined, "DELETE");
											set(ids.filter((i) => i !== d.id));
											refresh();
										});
								}}
							>
								<Trash2 />
							</button>
						</div>
					))}
				{!docs.length && (
					<p>No documents yet. Upload a file to start indexing.</p>
				)}
			</section>
		</>
	);
}

export function Chat() {
	const [params, nav] = useSearchParams(),
		uid = params.get("id") ?? "";
	const { prefs, save, error, ready, run } = useApp();
	const blocked =
		prefs.provider === "groq" && (!ready.groq || !prefs.groq_consent);
	const [switching, setSwitching] = useState(false);
	const [items, refresh] = useData<Item[]>("/items/chat", []);
	const [docs] = useData<Library[]>("/items/doc", []);
	const [turns, update, setTurns] = useData<Turn[]>(
		uid ? "/chat/" + uid : "",
		[],
	);
	const [text, type] = useState(""),
		[filter, search] = useState(""),
		[status, state] = useState(""),
		[reply, display] = useState(""),
		[question, ask] = useState("");
	const [ids, select] = useState<string[]>(
		params.get("docs")?.split(",") ?? [],
	);
	const control = useRef<AbortController | null>(null),
		end = useRef<HTMLDivElement>(null);
	useEffect(() => () => control.current?.abort(), []);
	const lastRequest = turns.at(-1)?.request;
	const lastIds = turns.at(-1)?.ids;
	useEffect(() => {
		if (lastRequest && lastIds) select(lastIds);
	}, [lastRequest, lastIds]);
	useEffect(() => {
		if (reply || turns.length || status)
			end.current?.scrollIntoView({ block: "nearest" });
	}, [reply, turns, status]);
	async function send(q: string, regenerate = false) {
		if (!q.trim() || control.current || blocked || switching) return;
		const c = new AbortController();
		control.current = c;
		state("Connecting");
		ask(q);
		display("");
		type("");
		try {
			const id =
				uid || (await api<Item>("/chat", { name: q.trim().slice(0, 70) })).id;
			if (!uid) {
				nav({ id });
				refresh();
			}
			await stream(
				"/chat/" + id + "/stream",
				{
					question: q,
					request: crypto.randomUUID(),
					regenerate,
					ids,
					model: prefs.model,
					provider: prefs.provider,
					deep: prefs.deep,
				},
				c.signal,
				(kind, v) => {
					if (kind === "token") {
						state("Writing");
						display((t) => t + v);
					} else if (typeof v === "string") state(v);
				},
			);
			update();
			refresh();
		} catch (e) {
			if (!c.signal.aborted) error(e);
			type(q);
		} finally {
			state("");
			ask("");
			control.current = null;
		}
	}
	function open(id?: string) {
		control.current?.abort();
		setTurns([]);
		nav(id ? { id } : {});
		select([]);
		type("");
	}
	const current = items.find((i) => i.id === uid);
	return (
		<div className="chat">
			<aside>
				<button type="button" className="primary" onClick={() => open()}>
					<Plus />
					New chat
				</button>
				<input
					value={filter}
					placeholder="Search chats"
					onChange={(e) => search(e.target.value)}
				/>
				{items
					.filter((i) => i.name.toLowerCase().includes(filter.toLowerCase()))
					.map((i) => (
						<button
							type="button"
							disabled={!!status}
							className={uid === i.id ? "chosen" : ""}
							key={i.id}
							onClick={() => open(i.id)}
						>
							{i.name}
						</button>
					))}
			</aside>
			<section>
				<div className="row">
					<b>{current?.name ?? "AI assistant"}</b>
					{current && (
						<>
							<button
								type="button"
								title="Rename"
								onClick={() => {
									const name = prompt("Chat title", current.name);
									if (name)
										run(async () => {
											await api("/chat/" + uid, { name }, "PATCH");
											refresh();
										});
								}}
							>
								<Pencil />
							</button>
							<a
								title="Export"
								download="conversation.md"
								href={
									"data:text/markdown;charset=utf-8," +
									encodeURIComponent(
										turns
											.map(
												(t) =>
													"## " +
													t.question +
													"\n\n" +
													(t.finish_reason === "length"
														? "[Incomplete · token limit reached]\n\n"
														: "") +
													t.answer +
													"\n" +
													t.sources
														.map((s) => s.filename + " " + s.text)
														.join("\n"),
											)
											.join("\n\n"),
									)
								}
							>
								<Download />
							</a>
							<button
								type="button"
								title="Delete"
								disabled={!!status}
								onClick={() => {
									if (confirm("Delete chat?"))
										run(async () => {
											await api("/items/chat/" + uid, undefined, "DELETE");
											open();
											refresh();
										});
								}}
							>
								<Trash2 />
							</button>
						</>
					)}
				</div>
				<div className="thread">
					{blocked && (
						<p role="alert">
							{ready.groq
								? "Review Groq data sharing before sending."
								: "Groq key missing. Configure the backend or choose offline mode."}{" "}
							<Link to="/settings">Open Settings</Link>
						</p>
					)}
					{!turns.length && !question && (
						<div className="empty">
							<MessageSquare />
							<h2>What are you working on?</h2>
							<p>Explore a concept, debug code or attach a document.</p>
						</div>
					)}
					{turns.map((t, i) => (
						<article key={t.request}>
							<blockquote>{t.question}</blockquote>
							<Answer text={t.answer} sources={t.sources} />
							{t.finish_reason === "length" && (
								<p role="status">
									<strong>Incomplete answer</strong> · Groq reached the
									completion token limit. The partial answer is saved.
									{i === turns.length - 1 &&
										!status &&
										prefs.provider === "groq" &&
										!ids.length && (
											<button
												type="button"
												disabled={blocked || switching}
												onClick={() =>
													send(
														"Continue the previous answer from the cutoff. Complete the remaining parts without repeating earlier sections.",
													)
												}
											>
												Continue answer
											</button>
										)}
								</p>
							)}
							<div className="row">
								<small>{t.model}</small>
								<CopyButton value={() => t.answer} />
								{i === turns.length - 1 && !status && (
									<button
										type="button"
										title="Regenerate"
										onClick={() => send(t.question, true)}
									>
										<RefreshCw />
									</button>
								)}
							</div>
						</article>
					))}
					{question && (
						<>
							<blockquote>{question}</blockquote>
							<Answer text={reply} />
							<small>{status}…</small>
						</>
					)}
					<div ref={end} />
				</div>
				<details open={!!ids.length}>
					<summary>
						<Paperclip />{" "}
						{ids.length
							? ids.length + " selected · grounded answers"
							: "Attach documents"}
					</summary>
					{docs.map((d) => (
						<label key={d.id}>
							<input
								type="checkbox"
								checked={ids.includes(d.id)}
								disabled={!!status || (!ids.includes(d.id) && ids.length >= 10)}
								onChange={() =>
									select(
										ids.includes(d.id)
											? ids.filter((i) => i !== d.id)
											: [...ids, d.id],
									)
								}
							/>
							{d.name}
						</label>
					))}
					{!!ids.length && (
						<button type="button" onClick={() => select([])}>
							Clear selection
						</button>
					)}
					<Link to="/library">Manage documents</Link>
				</details>
				<div className="composer">
					<textarea
						placeholder="Message DevMentor…"
						maxLength={14000}
						value={text}
						onChange={(e) => type(e.target.value)}
						onKeyDown={(e) => {
							if (
								e.key === "Enter" &&
								!e.shiftKey &&
								!e.nativeEvent.isComposing
							) {
								e.preventDefault();
								void send(text);
							}
						}}
					/>
					<div className="row">
						<select
							aria-label="Model"
							disabled={!!status || switching}
							value={prefs.model}
							onChange={(e) => {
								setSwitching(true);
								save({ ...prefs, model: e.target.value, deep: false })
									.catch(error)
									.finally(() => setSwitching(false));
							}}
						>
							{prefs.provider === "groq"
								? ready.groq_models.map((m, i) => (
										<option key={m} value={m}>
											{i === 0 ? "Fast" : "Advanced"} · {m}
										</option>
									))
								: Array.from(
										new Set([
											prefs.model,
											...(prefs.provider === "local"
												? ready.models.filter((m) => !m.includes("embed"))
												: []),
										]),
									).map((m) => <option key={m}>{m}</option>)}
						</select>
						{prefs.provider === "local" && (
							<button
								type="button"
								onClick={() =>
									save({ ...prefs, deep: !prefs.deep }).catch(error)
								}
							>
								{prefs.deep ? "Deep" : "Fast"}
							</button>
						)}
						{status ? (
							<button
								type="button"
								title="Stop"
								onClick={() => control.current?.abort()}
							>
								<Square />
							</button>
						) : (
							<button
								type="button"
								className="primary"
								title="Send"
								disabled={!text.trim() || blocked || switching}
								onClick={() => send(text)}
							>
								<Send />
							</button>
						)}
					</div>
				</div>
			</section>
		</div>
	);
}
