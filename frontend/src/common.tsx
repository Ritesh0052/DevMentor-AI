import {
	useState,
	useEffect,
	useCallback,
	createContext,
	useContext,
	useRef,
	type ReactNode,
	isValidElement,
} from "react";
import Markdown from "react-markdown";
import remarkGfm from "remark-gfm";
import highlight from "rehype-highlight";
import { Copy, Check, UploadCloud } from "lucide-react";
import { api, type Prefs, type Ready, type Source } from "./api";
export const Context = createContext<{
	prefs: Prefs;
	ready: Ready;
	save: (p: Prefs) => Promise<void>;
	error: (e: unknown) => void;
	busy: boolean;
	run: (f: () => Promise<void>) => void;
} | null>(null);
export function useApp() {
	const v = useContext(Context);
	if (!v) throw Error("Missing context");
	return v;
}
export function useData<T>(path: string, initial: T) {
	const { error } = useApp();
	const fallback = useRef(initial);
	const [data, set] = useState<T>(initial);
	const [version, refresh] = useState(0);
	useEffect(() => {
		let live = true;
		if (path)
			api<T>(`${path}${path.includes("?") ? "&" : "?"}refresh=${version}`)
				.then((v) => {
					if (live) set(v);
				})
				.catch(error);
		else set(fallback.current);
		return () => {
			live = false;
		};
	}, [path, version, error]);
	return [data, useCallback(() => refresh((x) => x + 1), []), set] as const;
}
export function CopyButton({
	value,
	label = "Copy",
}: {
	value: () => string;
	label?: string;
}) {
	const [ok, set] = useState(false);
	const { error } = useApp();
	return (
		<button
			type="button"
			title={ok ? "Copied" : label}
			aria-label={ok ? "Copied" : label}
			onClick={() =>
				navigator.clipboard
					.writeText(value())
					.then(() => {
						set(true);
						setTimeout(() => set(false), 1600);
					})
					.catch(error)
			}
		>
			{ok ? <Check /> : <Copy />}
		</button>
	);
}
function Code({ children }: { children?: ReactNode }) {
	const ref = useRef<HTMLPreElement>(null);
	return (
		<div className="code">
			<div className="language">
				{(isValidElement<{ className?: string }>(children) &&
					children.props.className?.match(/language-([\w+#.-]+)/)?.[1]) ||
					"code"}
				<CopyButton
					label="Copy code"
					value={() => ref.current?.textContent ?? ""}
				/>
			</div>
			<pre ref={ref}>{children}</pre>
		</div>
	);
}
export function Answer({
	text,
	sources = [],
}: {
	text: string;
	sources?: Source[];
}) {
	const root = useRef<HTMLDivElement>(null);
	return (
		<div className="answer" ref={root}>
			<Markdown
				skipHtml
				remarkPlugins={[remarkGfm]}
				rehypePlugins={[highlight]}
				components={{
					pre: Code,
					img: () => null,
					a: ({ href, children }) => {
						const match = href?.match(/^#source-(\d+)$/);
						if (!match) return <a href={href}>{children}</a>;
						const n = Number(match[1]) - 1;
						if (!sources[n]) return <span>{children}</span>;
						return (
							<button
								type="button"
								className="cite"
								title={sources[n].filename}
								onClick={() => {
									const panel =
										root.current?.querySelectorAll<HTMLDetailsElement>(
											"details.evidence",
										)[n];
									if (panel) {
										panel.open = true;
										panel.querySelector("summary")?.focus();
										panel.scrollIntoView({ block: "nearest" });
									}
								}}
							>
								{children}
							</button>
						);
					},
				}}
			>
				{text}
			</Markdown>
			{sources.map((s, i) => (
				<details
					className="evidence"
					key={(s.source_id ?? s.filename) + s.chunk + s.text}
				>
					<summary>
						{i + 1}. {s.filename} · {s.page ? "p. " + s.page + " · " : ""}
						{s.section || "Passage"} #{+s.chunk + 1}
					</summary>
					<small>{s.source_id}</small>
					<div className="extracted">{s.text}</div>
				</details>
			))}
		</div>
	);
}
export function Drop({
	onFile,
	label,
}: {
	onFile: (file: File) => void;
	label: string;
}) {
	const { busy } = useApp();
	return (
		<label
			className="drop"
			onDragOver={(e) => e.preventDefault()}
			onDrop={(e) => {
				e.preventDefault();
				if (!busy && e.dataTransfer.files[0]) onFile(e.dataTransfer.files[0]);
			}}
		>
			<UploadCloud />
			{label}
			<small>PDF, TXT, DOCX or MD · up to 5 MB</small>
			<input
				className="sr-only"
				type="file"
				disabled={busy}
				accept=".pdf,.txt,.docx,.md"
				onChange={(e) => {
					if (e.target.files?.[0]) onFile(e.target.files[0]);
					e.target.value = "";
				}}
			/>
		</label>
	);
}
