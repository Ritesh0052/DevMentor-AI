import { defineConfig } from "@playwright/test";
import { randomUUID } from "node:crypto";
const win = process.platform === "win32";
export default defineConfig({
	testDir: "./tests",
	testMatch:
		process.env.LIVE_GROQ === "1"
			? ["**/groq.spec.ts", "**/documents.spec.ts", "**/studio.spec.ts"]
			: ["**/workspace.spec.ts", "**/mentor.spec.ts"],
	workers: 1,
	timeout: 240000,
	expect: { timeout: 15000 },
	use: {
		baseURL: "http://127.0.0.1:5173",
		channel: win ? "msedge" : undefined,
	},
	webServer: [
		{
			command:
				(win ? ".venv\\Scripts\\python.exe" : ".venv/bin/python") +
				" -m uvicorn backend.main:app --host 127.0.0.1 --port 18080",
			cwd: "..",
			env: {
				DM_DATA: (process.env.DM_TEST_TEMP || ".local") + "/" + randomUUID(),
				DM_AUTH: "false",
				DM_PROVIDER: process.env.LIVE_GROQ === "1" ? "groq" : "local",
			},
			url: "http://127.0.0.1:18080/api/health",
			timeout: 90000,
		},
		{
			command: "npm run dev",
			env: { DM_TEST_API: "1" },
			url: "http://127.0.0.1:5173",
		},
	],
});
