export interface Prefs {
	provider: "local" | "hosted" | "groq";
	groq_consent: boolean;
	model: string;
	embed: string;
	style: string;
	deep: boolean;
	k: number;
	tools: boolean;
	mcp: boolean;
	external: boolean;
	theme: "light" | "dark";
}
export interface Ready {
	upload_bytes: number;
	models: string[];
	ready: boolean;
	auth: boolean;
	hosted: boolean;
	groq: boolean;
	groq_models: string[];
	chat: string;
	embed: string;
}
export type Item<T = Record<string, unknown>> = {
	name: string;
	id: string;
	kind: string;
	updated: number;
	created: number;
	body: T;
};
export type Source = {
	source_id?: string;
	filename: string;
	section: string;
	page: number;
	text: string;
	chunk: string;
};
export type Turn = {
	workflow?: "ask" | "study" | "summary" | "compare";
	finish_reason?: "stop" | "length";
	completion_tokens?: number;
	reasoning_tokens?: number;
	request: string;
	question: string;
	answer: string;
	ids: string[];
	sources: Source[];
	model: string;
	deep: boolean;
};
export type Library = Item<{
	size?: number;
	page_count?: number;
	state?: string;
	model: string;
	chunks: number;
	dimension: number;
	config: string;
	pdf_layout?: number;
}>;
export async function request(
	path: string,
	data?: unknown,
	method = data === undefined ? "GET" : "POST",
	signal?: AbortSignal,
) {
	const form = data instanceof FormData;
	const r = await fetch("/api" + path, {
		method,
		signal:
			signal ??
			(path === "/documents" || path.startsWith("/documents/")
				? AbortSignal.timeout(660000)
				: path === "/chat" ||
						path === "/settings" ||
						path.startsWith("/chat/") ||
						path.startsWith("/items/") ||
						path === "/ready"
					? AbortSignal.timeout(30000)
					: undefined),
		body: form ? data : JSON.stringify(data),
		headers: form ? {} : { "Content-Type": "application/json" },
	});
	if (!r.ok) {
		if (r.status === 401) window.dispatchEvent(new Event("signedout"));
		throw Error(
			(await r.json().catch(() => null))?.detail ??
				"Cannot reach service. Check backend.",
		);
	}
	return r;
}
export async function api<T>(
	path: string,
	data?: unknown,
	method?: string,
): Promise<T> {
	return (await request(path, data, method)).json();
}
export function upload<T>(path: string, file: File) {
	const data = new FormData();
	data.set("file", file);
	return api<T>(path, data);
}
export async function stream(
	path: string,
	data: unknown,
	signal: AbortSignal,
	update: (type: string, value: string | Source[]) => void,
) {
	const reader = (await request(path, data, "POST", signal)).body
		?.pipeThrough(new TextDecoderStream())
		.getReader();
	if (!reader) throw Error("Streaming unavailable");
	let buffer = "";
	for (;;) {
		const { done, value } = await reader.read();
		if (done) throw Error("Stream interrupted. Please retry.");
		buffer += value;
		const events = buffer.split("\n\n");
		buffer = events.pop() ?? "";
		for (const event of events) {
			const { type, value } = JSON.parse(event.slice(6));
			if (type === "error") throw Error(value);
			if (type === "done") return;
			update(type, value);
		}
	}
}
export function date(n: number) {
	return new Date(n * 1000).toLocaleDateString(undefined, {
		month: "short",
		day: "numeric",
	});
}
