import { useState, useRef, useEffect } from "react";
import { useSearchParams } from "react-router-dom";
import {
	UploadCloud,
	FileText,
	RefreshCw,
	Trash2,
	Eye,
	X,
	Search,
	LibraryBig,
	Check,
} from "lucide-react";
import { api, upload, type Library, type Source } from "./api";
import { useApp, useData } from "./common";
import { Chat } from "./Chat";

type Job = { id: string; done: number; total: number; name: string };
function status(d: Library) {
	return d.body.state ?? (d.body.chunks ? "Ready" : "Failed");
}
export function LibraryPage() {
	const { ready } = useApp();
	const [docs, refresh] = useData<Library[]>("/items/doc", []);
	const [params, nav] = useSearchParams();
	const scope = params.get("docs") ?? "";
	const [ids, setIds] = useState(() => scope.split(",").filter(Boolean));
	useEffect(() => {
		setIds(scope.split(",").filter(Boolean));
		setHits(undefined);
	}, [scope]);
	const selected = docs.filter(
		(d) => ids.includes(d.id) && status(d) === "Ready",
	);
	const [filter, search] = useState("");
	const [query, setQuery] = useState("");
	const [hits, setHits] = useState<Source[]>();
	const [busy, setBusy] = useState(false);
	const [streaming, setStreaming] = useState(false);
	const [queue, setQueue] = useState<
		{ id: string; name: string; state: string }[]
	>([]);
	const [jobs, show] = useState<Job[]>([]);
	const [message, setMessage] = useState("");
	const [preview, setPreview] = useState<{
		name: string;
		pages: string[];
		pdf: boolean;
	}>();
	const dialog = useRef<HTMLDialogElement>(null);
	const input = useRef<HTMLDivElement>(null);
	const [mobile, toggle] = useState(
		() => window.innerWidth <= 820 && !ids.length,
	);
	const locked = busy || streaming;
	function choose(next: string[]) {
		setIds(next);
		setHits(undefined);
		setQuery("");
		setMessage("");
		nav(next.length ? { docs: next.join(",") } : {});
	}
	useEffect(() => {
		if (!busy && !docs.some((d) => status(d) === "Processing")) return;
		const tick = setInterval(
			() =>
				api<Job[]>("/documents/progress")
					.then((rows) => {
						show(rows);
						if (!busy && !rows.length) refresh();
					})
					.catch(() =>
						setMessage("Progress unavailable. Check the local server."),
					),
			700,
		);
		return () => clearInterval(tick);
	}, [busy, docs, refresh]);
	useEffect(() => {
		if (preview) dialog.current?.showModal();
	}, [preview]);
	async function run(action: () => Promise<void>) {
		if (locked) return;
		setMessage("");
		setBusy(true);
		try {
			await action();
		} catch (e) {
			setMessage(e instanceof Error ? e.message : "Document operation failed.");
		} finally {
			setBusy(false);
			show([]);
			refresh();
		}
	}
	function add(files: File[]) {
		if (!files.length || locked) return;
		if (files.length > 10) {
			setMessage("Choose up to ten files at once.");
			return;
		}
		const batch = files.map((f) => ({
			id: crypto.randomUUID(),
			name: f.name,
			state: "Pending",
		}));
		setQueue(batch);
		void run(async () => {
			for (const [i, file] of files.entries()) {
				batch[i].state = "Processing";
				setQueue([...batch]);
				try {
					if (!file.size || file.size > ready.upload_bytes)
						throw Error("Check file size and content.");
					await upload("/documents", file);
					batch[i].state = "Ready";
				} catch (e) {
					batch[i].state =
						"Failed · " +
						(e instanceof Error ? e.message : "Upload interrupted.");
				}
				refresh();
				setQueue([...batch]);
			}
			setQueue(batch.filter((x) => x.state !== "Ready"));
		});
	}
	return (
		<div className={"documents" + (mobile ? " showing" : "")}>
			<button
				className="library-toggle"
				type="button"
				aria-expanded={mobile}
				onClick={() => toggle(!mobile)}
			>
				<LibraryBig />
				Document library · {selected.length} files
			</button>
			<div className="library">
				<h1>Document Intelligence</h1>
				<label
					className="drop"
					onDragOver={(e) => e.preventDefault()}
					onDrop={(e) => {
						e.preventDefault();
						add(Array.from(e.dataTransfer.files));
					}}
				>
					<UploadCloud />
					<strong>Drop files or browse</strong>
					<small>
						PDF, DOCX, TXT, MD · {ready.upload_bytes / 1000000} MB each
					</small>
					<input
						type="file"
						aria-label="Upload documents"
						multiple
						className="sr-only"
						disabled={locked}
						accept=".pdf,.docx,.txt,.md"
						onChange={(e) => {
							add(Array.from(e.target.files ?? []));
							e.target.value = "";
						}}
					/>
				</label>
				{busy && <small role="status">Working locally…</small>}
				{queue.map((x) => (
					<small key={x.id} role="status">
						{x.name} · {x.state}
					</small>
				))}
				{jobs.map((job) => (
					<label key={job.id}>
						{job.name} · {job.done}/{job.total}
						<progress value={job.done} max={job.total || 1} />
					</label>
				))}
				{message && <div role="alert">{message}</div>}
				<div className="library-head">
					<b>Library · {docs.length}</b>
					{!!ids.length && (
						<button disabled={locked} type="button" onClick={() => choose([])}>
							Clear selection
						</button>
					)}
				</div>
				<label className="search">
					<Search />
					<input
						placeholder="Filter files"
						aria-label="Filter files"
						value={filter}
						onChange={(e) => search(e.target.value)}
					/>
				</label>
				{!docs.length && (
					<p>No documents yet. Upload a file to start indexing.</p>
				)}
				{docs
					.filter((d) => d.name.toLowerCase().includes(filter.toLowerCase()))
					.map((d) => {
						const active = ids.includes(d.id);
						return (
							<div
								className={"document" + (active ? " picked" : "")}
								key={d.id}
							>
								<label>
									<input
										type="checkbox"
										checked={active}
										disabled={
											locked ||
											status(d) !== "Ready" ||
											(!active && ids.length >= 10)
										}
										onChange={() =>
											choose(
												active ? ids.filter((i) => i !== d.id) : [...ids, d.id],
											)
										}
									/>
									<b>{d.name}</b>
								</label>
								<small>
									{d.body.size ? Math.ceil(d.body.size / 1024) + " KB · " : ""}
									{d.body.page_count ? d.body.page_count + " pages · " : ""}
									{d.body.chunks ?? 0} chunks ·{" "}
									{new Date(d.created * 1000).toLocaleDateString()}
								</small>
								{d.name.toLowerCase().endsWith(".pdf") &&
									!d.body.pdf_layout && (
										<label>
											Older PDF layout. Choose the original PDF to refresh
											tables and headings.
											<input
												type="file"
												accept=".pdf"
												aria-label={"Refresh layout " + d.name}
												disabled={locked}
												onChange={(event) => {
													const file = event.target.files?.[0];
													event.target.value = "";
													if (file)
														void run(async () => {
															await upload(
																"/documents/" + d.id + "/refresh",
																file,
															);
															setHits(undefined);
														});
												}}
											/>
										</label>
									)}
								<div className="doc-buttons">
									<span
										data-state={status(d)}
										title={d.body.model}
										className={status(d) === "Ready" ? "ready" : ""}
									>
										{status(d) === "Ready" && <Check />}
										{status(d)}
									</span>
									<button
										type="button"
										title={"Preview " + d.name}
										disabled={locked}
										onClick={() =>
											run(async () =>
												setPreview({
													name: d.name,
													pdf: !!d.body.page_count,
													...(await api<{ pages: string[] }>(
														"/documents/" + d.id + "/preview",
													)),
												}),
											)
										}
									>
										<Eye />
									</button>
									<button
										type="button"
										title={"Re-index " + d.name}
										disabled={locked}
										onClick={() =>
											run(async () => {
												await api("/documents/" + d.id + "/index", {});
												setHits(undefined);
												setQueue([]);
											})
										}
									>
										<RefreshCw />
									</button>
									<button
										type="button"
										title={"Delete " + d.name}
										disabled={locked}
										onClick={() => {
											if (
												confirm(
													"Delete " +
														d.name +
														" and its local index? Saved chat excerpts remain.",
												)
											)
												void run(async () => {
													await api("/items/doc/" + d.id, undefined, "DELETE");
													if (active) choose(ids.filter((i) => i !== d.id));
													setQueue([]);
												});
										}}
									>
										<Trash2 />
									</button>
								</div>
							</div>
						);
					})}
				{selected.length > 0 && (
					<>
						<button
							type="button"
							className="primary"
							onClick={() => {
								toggle(false);
								input.current?.querySelector("textarea")?.focus();
							}}
						>
							Ask about {selected.length}{" "}
							{selected.length === 1 ? "file" : "files"}
						</button>
						<div className="lookup">
							<input
								placeholder="Search selected documents"
								aria-label="Search selected documents"
								value={query}
								onChange={(e) => setQuery(e.target.value)}
							/>
							<button
								type="button"
								disabled={locked || !query.trim()}
								onClick={() =>
									run(async () =>
										setHits(await api("/search", { ids, question: query })),
									)
								}
							>
								Search content
							</button>
						</div>
						{hits?.map((h) => (
							<details key={h.source_id}>
								<summary>
									{h.filename} · {h.section || "Passage"} #{+h.chunk + 1}
								</summary>
								{h.text}
							</details>
						))}
					</>
				)}
			</div>
			<div className="doc-main" ref={input}>
				<div className="scope">
					<FileText />
					<b>{selected.length} selected</b>
					{selected.map((d) => (
						<span key={d.id} title={d.name}>
							{d.name}
						</span>
					))}
				</div>
				<Chat
					library={{
						selected:
							scope === ids.join(",") && selected.length === ids.length
								? selected
								: [],
						setStreaming,
					}}
				/>
			</div>
			<dialog
				ref={dialog}
				className="preview"
				onClose={() => setPreview(undefined)}
			>
				<div className="library-head">
					<b>{preview?.name}</b>
					<button
						type="button"
						title="Close preview"
						onClick={() => dialog.current?.close()}
					>
						<X />
					</button>
				</div>
				{preview?.pages.map((page, i) => (
					// biome-ignore lint/suspicious/noArrayIndexKey: Page numbers are immutable in this snapshot.
					<div key={i}>
						{preview.pdf && <h3>Page {i + 1}</h3>}
						<div className="extracted">{page}</div>
					</div>
				))}
			</dialog>
		</div>
	);
}
