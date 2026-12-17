import { afterEach, expect, it, vi } from "vitest";
import { stream } from "./api";
afterEach(() => vi.unstubAllGlobals());
function respond(body: string) {
	const bytes = new TextEncoder().encode(body);
	vi.stubGlobal(
		"fetch",
		async () =>
			new Response(
				new ReadableStream({
					start(controller) {
						for (const byte of bytes) controller.enqueue(Uint8Array.of(byte));
						controller.close();
					},
				}),
			),
	);
}
it("joins split UTF-8 characters and delivers tokens before completion", async () => {
	respond(
		'data: {"type":"token","value":"λ"}\n\ndata: {"type":"done","value":true}\n\n',
	);
	const update = vi.fn();
	await stream("/chat", {}, new AbortController().signal, update);
	expect(update).toHaveBeenCalledExactlyOnceWith("token", "λ");
});
it("rejects truncated streams instead of claiming success", async () => {
	respond('data: {"type":"token","value":"incomplete"}\n\n');
	await expect(
		stream("/chat", {}, new AbortController().signal, vi.fn()),
	).rejects.toThrow("interrupted");
});
it("surfaces provider errors", async () => {
	respond('data: {"type":"error","value":"provider offline"}\n\n');
	await expect(
		stream("/chat", {}, new AbortController().signal, vi.fn()),
	).rejects.toThrow("provider offline");
});

it("delivers incomplete status and still requires confirmation of persistence", async () => {
	const partial =
		'data: {"type":"token","value":"partial"}\n\ndata: {"type":"incomplete","value":"token limit"}\n\n';
	const update = vi.fn();
	respond(partial + 'data: {"type":"done","value":true}\n\n');
	await stream("/chat", {}, new AbortController().signal, update);
	expect(update.mock.calls).toEqual([
		["token", "partial"],
		["incomplete", "token limit"],
	]);
	respond(partial);
	await expect(
		stream("/chat", {}, new AbortController().signal, vi.fn()),
	).rejects.toThrow("interrupted");
});
