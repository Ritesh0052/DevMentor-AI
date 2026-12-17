import {
	useState,
	useEffect,
	useRef,
	useLayoutEffect,
	useCallback,
} from "react";
import { Practice, sourceText, extensions } from "./Practice";
import { Link, useLocation, useSearchParams } from "react-router-dom";
import {
	Send,
	Square,
	Plus,
	RefreshCw,
	Trash2,
	Pencil,
	Download,
	MessageSquare,
	PanelLeft,
	ArrowDown,
	Search,
	Terminal,
	FileCode,
	Files,
	X,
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
			<h1>Document Intelligence</h1>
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
	const [params] = useSearchParams();
	const drafts = useRef(new Map<string, string>());
	const [history, setHistory] = useState(() => window.innerWidth > 760);
	const [filter, search] = useState("");
	const [items, refresh] = useData<Item[]>("/items/chat", []);
	const key = params.toString();
	return (
		<Conversation
			key={key}
			drafts={drafts.current}
			history={history}
			setHistory={setHistory}
			filter={filter}
			search={search}
			items={items}
			refresh={refresh}
		/>
	);
}

function Conversation({
	drafts,
	history,
	setHistory,
	filter,
	search,
	items,
	refresh,
}: {
	drafts: Map<string, string>;
	history: boolean;
	setHistory: (v: boolean) => void;
	filter: string;
	search: (s: string) => void;
	items: Item[];
	refresh: () => void;
}) {
	const [params, nav] = useSearchParams();
	const uid = params.get("id") ?? "";
	const { state: routeState } = useLocation();
	const reviewPosition = useRef<number | undefined>(routeState?.review);
	const created = useRef("");
	const key = params.toString();
	const { prefs, save, ready } = useApp();
	const blocked =
		prefs.provider === "groq" && (!ready.groq || !prefs.groq_consent);
	const [switching, setSwitching] = useState(false);
	const [docs] = useData<Library[]>("/items/doc", []);
	const [turns, setTurns] = useState<Turn[]>([]);
	const [loading, load] = useState(!!uid);
	const [problem, report] = useState("");
	const error = (e: unknown) =>
		report(
			e instanceof TypeError
				? "Connection failed. Check the local server and retry."
				: e instanceof Error
					? e.message
					: String(e),
		);
	const [text, setText] = useState(drafts.get(key) ?? "");
	function type(value: string) {
		if (value) drafts.set(key, value);
		else drafts.delete(key);
		setText(value);
	}
	const [status, state] = useState(""),
		[reply, display] = useState(""),
		[question, ask] = useState("");
	const [ids, select] = useState<string[]>(
		params.get("docs")?.split(",") ?? [],
	);
	const control = useRef<AbortController | null>(null);
	const alive = useRef(true);
	const input = useRef<HTMLTextAreaElement>(null);
	const thread = useRef<HTMLDivElement>(null);
	const follow = useRef(true);
	const [jump, setJump] = useState(false);
	const [picker, setPicker] = useState(false);
	const current = items.find((i) => i.id === uid);
	const matches = items.filter((i) =>
		i.name.toLowerCase().includes(filter.toLowerCase()),
	);
	const busy = !!status || switching || loading;
	useEffect(() => {
		alive.current = true;
		if (uid)
			api<Turn[]>("/chat/" + encodeURIComponent(uid))
				.then((rows) => {
					if (alive.current) {
						setTurns(rows);
						select(rows.at(-1)?.ids ?? []);
						load(false);
					}
				})
				.catch((e) => {
					if (alive.current) {
						report("Unable to load conversation. " + e.message);
						load(false);
					}
				});
		return () => {
			alive.current = false;
			control.current?.abort();
		};
	}, [uid]);
	const bottom = useCallback(() => {
		const el = thread.current;
		if (el) el.scrollTop = el.scrollHeight;
		follow.current = true;
		setJump(false);
	}, []);
	useLayoutEffect(() => {
		if (
			turns.length &&
			thread.current &&
			reviewPosition.current !== undefined
		) {
			const viewport = thread.current;
			viewport.scrollTop = reviewPosition.current;
			reviewPosition.current = undefined;
			follow.current =
				viewport.scrollHeight - viewport.scrollTop - viewport.clientHeight < 56;
			setJump(!follow.current);
			return;
		}
		if (follow.current && (turns.length || question || reply || status))
			bottom();
	}, [turns, question, reply, status, bottom]);
	async function run(fn: () => Promise<void>) {
		report("");
		setSwitching(true);
		try {
			await fn();
		} catch (e) {
			error(e);
		} finally {
			setSwitching(false);
		}
	}
	async function send(q: string, regenerate = false, preserve = false) {
		if (!q.trim() || control.current || blocked || busy) return;
		const c = new AbortController();
		control.current = c;
		const timer = window.setTimeout(
			() => c.abort("timeout"),
			prefs.provider === "groq" && !ids.length ? 60000 : 660000,
		);
		report("");
		state("Connecting");
		ask(q);
		display("");
		setPicker(false);
		follow.current = true;
		if (!preserve) setText("");
		const request = crypto.randomUUID();
		let id = uid || created.current;
		let saved = false;
		try {
			if (!id)
				id = (
					await api<Item>("/chat", {
						name: q.trim().split("\n")[0].slice(0, 70),
					})
				).id;
			created.current = id;
			if (c.signal.aborted) throw Error("Stopped");
			await stream(
				"/chat/" + id + "/stream",
				{
					question: q,
					request,
					regenerate,
					ids,
					mentor: true,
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
			saved = true;
			if (!preserve) type("");
			if (uid) {
				state("Saving");
				const rows = await api<Turn[]>("/chat/" + id);
				if (alive.current) setTurns(rows);
			} else if (alive.current)
				nav(
					{ id },
					{
						state: follow.current
							? null
							: { review: thread.current?.scrollTop },
					},
				);
		} catch (e) {
			if (!alive.current) return;
			if (saved) report("Saved. Reload to view the latest answer.");
			else {
				if (c.signal.aborted)
					report(
						c.signal.reason === "timeout"
							? "Response timed out. Try again."
							: "Generation stopped.",
					);
				else error(e);
				if (!preserve) type(q);
			}
		} finally {
			clearTimeout(timer);
			if (alive.current) {
				state("");
				ask("");
				display("");
				control.current = null;
				refresh();
			}
		}
	}
	function open(id?: string) {
		if (control.current || switching) return;
		if (window.innerWidth <= 760) setHistory(false);
		report("");
		setPicker(false);
		if (!id) {
			search("");
			if (!key) {
				created.current = "";
				select([]);
				type("");
			}
		}
		nav(id ? { id } : {});
	}
	const model = (
		<div className="models">
			<span>
				{prefs.provider === "groq"
					? "Groq"
					: prefs.provider === "local"
						? "Ollama"
						: "Hosted · external"}
			</span>
			<select
				aria-label="Model"
				disabled={busy}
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
					disabled={busy}
					type="button"
					onClick={() => run(() => save({ ...prefs, deep: !prefs.deep }))}
				>
					{prefs.deep ? "Deep" : "Fast"}
				</button>
			)}
		</div>
	);
	return (
		<div className={"chat" + (history ? " expanded" : "")}>
			{history && (
				<>
					<button
						type="button"
						className="veil"
						aria-label="Close history"
						onClick={() => setHistory(false)}
					/>
					<aside aria-label="Conversation history">
						<div className="history-title">
							Conversations
							<button
								type="button"
								title="Collapse history"
								onClick={() => setHistory(false)}
							>
								<PanelLeft />
							</button>
						</div>
						<button
							type="button"
							disabled={!!status}
							className="primary"
							onClick={() => open()}
						>
							<Plus />
							New chat
						</button>
						<label className="search">
							<Search />
							<input
								aria-label="Search chats"
								placeholder="Search chats"
								value={filter}
								onChange={(e) => search(e.target.value)}
							/>
						</label>
						<div className="recent">Recent</div>
						<div className="records">
							{!matches.length && (
								<small>
									{filter
										? "No matching chats."
										: "Your conversations will appear here."}
								</small>
							)}
							{matches.map((i) => (
								<button
									type="button"
									key={i.id}
									disabled={!!status}
									className={uid === i.id ? "chosen" : ""}
									title={i.name}
									onClick={() => open(i.id)}
								>
									<MessageSquare />
									<span>{i.name}</span>
								</button>
							))}
						</div>
					</aside>
				</>
			)}
			<section>
				<div className="toolbar">
					<button
						className="expand"
						type="button"
						title="Open history"
						onClick={() => setHistory(true)}
					>
						<PanelLeft />
					</button>
					<button
						className="expand"
						type="button"
						title="New chat"
						disabled={!!status}
						onClick={() => open()}
					>
						<Plus />
					</button>
					<b title={current?.name}>{current?.name ?? "Technical Mentor"}</b>
					{current && (
						<>
							<button
								type="button"
								title="Rename"
								disabled={busy}
								onClick={() => {
									const name = prompt("Chat title", current.name);
									if (name?.trim())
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
								disabled={busy}
								onClick={() => {
									if (confirm("Delete chat?"))
										run(async () => {
											await api("/items/chat/" + uid, undefined, "DELETE");
											drafts.delete(key);
											nav({});
											refresh();
										});
								}}
							>
								<Trash2 />
							</button>
						</>
					)}
					{model}
				</div>
				<div className="scrollbox">
					<div
						className="thread"
						ref={thread}
						role="log"
						aria-live="off"
						aria-label="Conversation"
						// biome-ignore lint/a11y/noNoninteractiveTabindex: Keyboard scrolling for the message viewport
						tabIndex={0}
						onScroll={(e) => {
							const el = e.currentTarget;
							follow.current =
								el.scrollHeight - el.scrollTop - el.clientHeight < 56;
							setJump(!follow.current);
						}}
					>
						<div className="reading">
							{blocked && (
								<p role="alert">
									{ready.groq
										? "Review Groq data sharing before sending."
										: "Groq key missing. Configure the backend or choose offline mode."}{" "}
									<Link to="/settings">Open Settings</Link>
								</p>
							)}
							{loading && <p role="status">Loading conversation…</p>}
							{!turns.length && !question && !loading && (
								<Practice
									choose={(q) => {
										type(q);
										input.current?.focus();
									}}
									disabled={!!text}
								/>
							)}
							{turns.map((t, i) => (
								<article key={t.request}>
									<div className="asked">
										<CopyButton
											label="Copy question"
											value={() => t.question}
										/>
										<blockquote>{t.question}</blockquote>
									</div>
									<div className="byline">
										<Terminal /> DevMentor <small>{t.model}</small>
									</div>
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
																false,
																true,
															)
														}
													>
														Continue answer
													</button>
												)}
										</p>
									)}
									<div className="row">
										<CopyButton label="Copy response" value={() => t.answer} />
										{i === turns.length - 1 && !status && (
											<button
												type="button"
												title="Regenerate"
												disabled={blocked || busy}
												onClick={() => send(t.question, true, true)}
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
									<small role="status">{status}…</small>
								</>
							)}
						</div>
					</div>
					{jump && (
						<button
							className="jump"
							title="Scroll to bottom"
							type="button"
							onClick={bottom}
						>
							<ArrowDown />
						</button>
					)}
				</div>
				<div className="dock">
					{problem && (
						<div role={problem === "Generation stopped." ? "status" : "alert"}>
							{problem}
							<button title="Dismiss" type="button" onClick={() => report("")}>
								<X />
							</button>
						</div>
					)}
					<div className="composer">
						{picker && (
							<div className="picker">
								{docs.map((d) => (
									<label key={d.id}>
										<input
											type="checkbox"
											checked={ids.includes(d.id)}
											disabled={
												busy || (!ids.includes(d.id) && ids.length >= 10)
											}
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
							</div>
						)}
						<textarea
							ref={input}
							aria-label="Message DevMentor"
							disabled={!!status}
							readOnly={switching}
							rows={2}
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

						<div className="actions">
							<label className="source" title="Attach source file">
								<FileCode />
								<span>Attach code</span>
								<input
									className="sr-only"
									type="file"
									aria-label="Attach source file"
									disabled={busy || !!ids.length}
									accept={extensions}
									onChange={async (e) => {
										const file = e.target.files?.[0];
										e.target.value = "";
										if (!file) return;
										await run(async () => {
											const content = await sourceText(file, text);
											type(content);
											input.current?.focus();
											report("");
										});
									}}
								/>
							</label>
							<button
								type="button"
								title="Attach documents"
								aria-expanded={picker}
								disabled={busy}
								onClick={() => setPicker(!picker)}
							>
								<Files />
								{ids.length ? ids.length + " selected" : <span>Documents</span>}
							</button>
							<small>Shift + Enter for a new line</small>
							{status ? (
								<button
									type="button"
									title="Stop"
									disabled={status === "Saving"}
									onClick={() => control.current?.abort()}
								>
									<Square />
								</button>
							) : (
								<button
									type="button"
									className="primary"
									title="Send"
									disabled={!text.trim() || blocked || busy}
									onClick={() => send(text)}
								>
									<Send />
								</button>
							)}
						</div>
					</div>
					<small className="notice">
						{prefs.provider === "groq"
							? "Groq · online"
							: prefs.provider === "local"
								? "Local inference"
								: "Hosted · external"}{" "}
						· Remove secrets before sending. Verify generated code.
					</small>
				</div>
			</section>
		</div>
	);
}
