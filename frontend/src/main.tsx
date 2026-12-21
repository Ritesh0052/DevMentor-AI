import { NeuralCode } from "./NeuralCode";
import { useState, useEffect, useCallback } from "react";
import { createRoot } from "react-dom/client";
import {
	BrowserRouter,
	Routes,
	Route,
	Navigate,
	NavLink,
	useLocation,
} from "react-router-dom";
import {
	MessageSquare,
	BookOpen,
	Settings,
	Menu,
	Moon,
	Sun,
	LogOut,
} from "lucide-react";
import { api, type Ready, type Prefs } from "./api";
import { Context, useApp, useData } from "./common";
import { Repository } from "./Workbench";
import { GitBranch } from "lucide-react";
import { lazy, Suspense } from "react";
import { ChartNoAxesCombined } from "lucide-react";
import { Studio } from "./Studio";
import { GraduationCap } from "lucide-react";
import { Chat } from "./Chat";
import { LibraryPage } from "./Library";
import "./style.css";
import "./documents.css";

const Performance = lazy(() => import("./Performance"));
const pages = [
	["/chat", MessageSquare, "Technical Mentor"],
	["/library", BookOpen, "Document Intelligence"],
	["/studio", GraduationCap, "Interview Studio"],
	["/repo", GitBranch, "GitHub Project Interviewer"],
	["/performance", ChartNoAxesCombined, "Performance Analytics"],
] as const;
function SettingsPage() {
	const { prefs, ready, save, run, busy } = useApp();
	const [p, set] = useState(prefs);
	const [usage] = useData<
		Record<
			string,
			{
				attempts: number;
				reported_tokens: number;
				reports: number;
				rate_limits: number;
				rpm_cap: number;
				last_remaining: { requests?: number; tokens?: number };
			}
		>
	>(ready.auth ? "" : "/usage", {});
	const meter = usage[p.model];
	return (
		<>
			<h1>Settings</h1>
			<section className="fields">
				<label>
					Provider
					<select
						value={p.provider}
						onChange={(e) =>
							set({
								...p,
								provider: e.target.value as Prefs["provider"],
								groq_consent: false,
								model:
									e.target.value === "groq"
										? ready.groq_models[0]
										: e.target.value === "local"
											? ready.chat
											: "",
								deep: false,
							})
						}
					>
						<option value="groq">Groq · online</option>
						<option value="local">Local Ollama · offline</option>
						<option value="hosted" disabled={!ready.hosted}>
							Hosted {ready.hosted ? "" : "(configure DM_KEY)"}
						</option>
					</select>
				</label>
				{p.provider === "groq" && (
					<>
						<label>
							Chat model
							<select
								value={p.model}
								onChange={(e) => set({ ...p, model: e.target.value })}
							>
								{ready.groq_models.map((m, i) => (
									<option key={m} value={m}>
										{i === 0 ? "Fast" : "Advanced"} · {m}
									</option>
								))}
							</select>
						</label>
						<small>
							Fast uses low reasoning effort. Choose Advanced for complex
							problems. It may consume more quota. Groq chat does not run agent
							tools.
						</small>
						{!ready.groq && (
							<p role="alert">
								Set GROQ_API_KEY on the backend and restart, or select Local
								Ollama.
							</p>
						)}
						<label>
							<input
								type="checkbox"
								checked={p.groq_consent}
								onChange={(e) => set({ ...p, groq_consent: e.target.checked })}
							/>{" "}
							I agree to send messages, attached code, recent history, selected
							document excerpts, resumes, interview answers and repository
							content to Groq for generation. Embeddings stay local. Uncheck and
							save to revoke.
						</label>
						{meter && (
							<small>
								Since server start · {meter.attempts} requests ·{" "}
								{meter.reported_tokens} tokens reported across {meter.reports}{" "}
								responses · {meter.rate_limits} rate limits. Local cap{" "}
								{meter.rpm_cap} requests/min. Last Groq headers · daily requests
								remaining {meter.last_remaining.requests ?? "unknown"} · minute
								tokens remaining {meter.last_remaining.tokens ?? "unknown"}.
							</small>
						)}
					</>
				)}
				{p.provider === "hosted" && (
					<p>
						Hosted inference sends messages, history, retrieved content, resumes
						and interview data to your configured provider. Embeddings stay
						local.
					</p>
				)}
				{(["model", "embed", "style"] as const).map((k, i) =>
					k === "model" && p.provider === "groq" ? null : (
						<label key={k}>
							{
								[
									"Chat model",
									"Local embedding model · re-index after changes",
									"Response preferences",
								][i]
							}
							<input
								value={p[k]}
								onChange={(e) => set({ ...p, [k]: e.target.value })}
							/>
						</label>
					),
				)}
				<label>
					<input
						type="checkbox"
						checked={p.mcp && p.external}
						onChange={(e) =>
							set({ ...p, mcp: e.target.checked, external: e.target.checked })
						}
					/>{" "}
					Allow public GitHub inspection
					<small>
						Enables the existing MCP and external query permissions, including
						legacy API tools. Repository paths go to the configured service.
						Technical Mentor never calls these tools.
					</small>
				</label>
				<label>
					Retrieved chunks (1–10)
					<input
						type="number"
						value={p.k}
						onChange={(e) => set({ ...p, k: Number(e.target.value) })}
					/>
				</label>
				{p.provider === "local" && (
					<label>
						<input
							type="checkbox"
							checked={p.deep}
							onChange={() => set({ ...p, deep: !p.deep })}
						/>
						Deep thinking
					</label>
				)}
				<button
					type="button"
					className="primary"
					disabled={busy}
					onClick={() =>
						run(async () => {
							await save(p);
							window.alert("Settings saved");
						})
					}
				>
					Save preferences
				</button>
			</section>
			<p>
				Delete chats, files, resumes and interviews from their respective pages.
			</p>
		</>
	);
}
function Login() {
	const [username, user] = useState(""),
		[password, pass] = useState(""),
		[msg, set] = useState("");
	async function submit(op: string) {
		try {
			await api("/auth/" + op, { username, password });
			window.location.replace("/");
		} catch (e) {
			set(String(e));
		}
	}
	return (
		<div
			className={`shell auth ${window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light"}`}
		>
			<section className="fields mx-auto">
				<h1 className="brand">
					<NeuralCode />
					DevMentor <em>AI</em>
				</h1>
				<label>
					Username · 3–40 lowercase letters, digits, _ or -
					<input value={username} onChange={(e) => user(e.target.value)} />
				</label>
				<label>
					Password · 10–128 characters
					<input
						type="password"
						value={password}
						onChange={(e) => pass(e.target.value)}
					/>
				</label>
				{msg && <p role="alert">{msg}</p>}
				<div className="row">
					<button
						type="button"
						className="primary"
						onClick={() => submit("login")}
					>
						Sign in
					</button>
					<button type="button" onClick={() => submit("register")}>
						Create local account
					</button>
				</div>
			</section>
		</div>
	);
}
function App() {
	const [signedOut, signOut] = useState(false);
	const [ready, setReady] = useState<Ready>(),
		[prefs, set] = useState<Prefs>(),
		[msg, notify] = useState(""),
		[busy, wait] = useState(false),
		[menu, toggle] = useState(false);
	const location = useLocation();
	const error = useCallback(
		(e: unknown) => notify(e instanceof Error ? e.message : String(e)),
		[],
	);
	useEffect(() => {
		const reset = () => {
			set(undefined);
			signOut(true);
		};
		window.addEventListener("signedout", reset);
		api<Ready>("/ready").then(setReady).catch(error);
		api<Prefs>("/settings").then(set).catch(error);
		return () => window.removeEventListener("signedout", reset);
	}, [error]);
	async function save(p: Prefs) {
		set(await api<Prefs>("/settings", p, "PUT"));
	}
	function run(f: () => Promise<void>) {
		notify("");
		wait(true);
		f()
			.catch(error)
			.finally(() => wait(false));
	}
	if (signedOut) return <Login />;
	if (!prefs || !ready)
		return (
			<div className="empty">
				{msg || "Opening workspace…"}
				{msg && (
					<button type="button" onClick={() => window.location.reload()}>
						Retry
					</button>
				)}
			</div>
		);
	return (
		<Context.Provider value={{ prefs, save, error, run, busy, ready }}>
			<div className={"shell " + prefs.theme}>
				<header className="topbar">
					<button
						type="button"
						title="Menu"
						aria-expanded={menu}
						onClick={() => toggle(!menu)}
					>
						<Menu />
					</button>
					<div className="brand">
						<NeuralCode />
						DevMentor <em>AI</em>
					</div>
					<nav aria-label="Primary" className={menu ? "open" : ""}>
						{pages.map(([path, Icon, label]) => (
							<NavLink key={path} to={path} onClick={() => toggle(false)}>
								<Icon />
								{label}
							</NavLink>
						))}
					</nav>
					<span />
					{busy && <small role="status">Working…</small>}
					<button
						type="button"
						title="Theme"
						onClick={() =>
							save({
								...prefs,
								theme: prefs.theme === "dark" ? "light" : "dark",
							}).catch(error)
						}
					>
						{prefs.theme === "dark" ? <Sun /> : <Moon />}
					</button>
					<NavLink
						className="utility"
						title="Settings"
						aria-label="Settings"
						to="/settings"
						onClick={() => toggle(false)}
					>
						<Settings />
					</NavLink>
					{ready.auth && (
						<button
							type="button"
							title="Sign out"
							onClick={() =>
								run(async () => {
									await api("/auth/logout", {});
									window.location.replace("/");
								})
							}
						>
							<LogOut />
						</button>
					)}
				</header>
				{menu && (
					<button
						type="button"
						className="veil"
						aria-label="Close menu"
						onClick={() => toggle(false)}
					/>
				)}
				<main
					className={
						["/chat", "/library"].includes(location.pathname) ? "mentor" : ""
					}
				>
					{msg && (
						<div role="alert">
							{msg}
							<button type="button" onClick={() => notify("")}>
								Dismiss
							</button>
						</div>
					)}
					<div className="content">
						<Routes>
							<Route path="*" element={<Navigate replace to="/chat" />} />
							<Route path="/chat" element={<Chat />} />
							<Route path="/library" element={<LibraryPage />} />
							<Route path="/settings" element={<SettingsPage />} />
							<Route path="/studio" element={<Studio />} />
							<Route path="/repo" element={<Repository />} />

							<Route
								path="/performance"
								element={
									<Suspense fallback="Loading…">
										<Performance />
									</Suspense>
								}
							/>
						</Routes>
					</div>
				</main>
			</div>
		</Context.Provider>
	);
}
const root = document.getElementById("root");
if (!root) throw Error("Missing application root");
createRoot(root).render(
	<BrowserRouter>
		<App />
	</BrowserRouter>,
);
