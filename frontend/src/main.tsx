import { useState, useEffect, useCallback } from "react";
import { createRoot } from "react-dom/client";
import {
	BrowserRouter,
	Routes,
	Route,
	Link,
	NavLink,
	useLocation,
} from "react-router-dom";
import {
	LayoutDashboard,
	MessageSquare,
	BookOpen,
	Blocks,
	Settings,
	ArrowUpRight,
	SquareTerminal,
	Menu,
	Moon,
	Sun,
	ChevronRight,
} from "lucide-react";
import { api, date, type Item, type Ready, type Prefs } from "./api";
import { Context, useApp, useData } from "./common";
import { Repository, Code } from "./Workbench";
import { CodeXml, GitBranch } from "lucide-react";
import { lazy, Suspense } from "react";
import { ChartNoAxesCombined } from "lucide-react";
import { Studio } from "./Studio";
import { GraduationCap } from "lucide-react";
import { Chat, LibraryPage } from "./Chat";
import "highlight.js/styles/github-dark.css";
import "./style.css";

const Performance = lazy(() => import("./Performance"));
const pages = [
	["/", LayoutDashboard, "Overview", "Your workspace"],
	[
		"/chat",
		MessageSquare,
		"AI assistant",
		"Ask a question or work through a problem.",
	],
	["/library", BookOpen, "Knowledge base", "Find answers in your documents."],
	[
		"/studio",
		GraduationCap,
		"Interview studio",
		"Practice with personalized questions.",
	],
	[
		"/repo",
		GitBranch,
		"GitHub analyzer",
		"Read public files at a specific commit.",
	],
	[
		"/code",
		CodeXml,
		"Coding assistant",
		"Explain code and explore alternatives.",
	],
	[
		"/performance",
		ChartNoAxesCombined,
		"Performance",
		"Track progress and plan your study.",
	],
	["/tools", Blocks, "Integrations", "Manage trusted tools and MCP servers."],
	["/settings", Settings, "Settings", "Models and preferences"],
] as const;

function Activity({
	kind,
	label,
	to,
}: {
	kind: string;
	label: string;
	to: string;
}) {
	const [list] = useData<Item[]>("/items/" + kind, []);
	return (
		<section>
			<h3>
				{label}
				<span>{list.length}</span>
			</h3>
			{list.slice(0, 4).map((i) => (
				<Link className="line" key={i.id} to={to + "?id=" + i.id}>
					{i.name}
					<small>{date(i.updated)}</small>
				</Link>
			))}
			{!list.length && <p>No {label.toLowerCase()} yet.</p>}
			<Link className="more" to={to}>
				Open {label.toLowerCase()} <ChevronRight />
			</Link>
		</section>
	);
}
function Home() {
	return (
		<>
			<div className="hero">
				<div>
					<small>DEVMENTOR AI</small>
					<h1>
						Build skills.
						<br />
						Practice interviews.
					</h1>
					<p>Your AI-powered developer mentor and personal interview coach.</p>
					<Link className="primary" to="/chat">
						Start a conversation <ArrowUpRight />
					</Link>
				</div>
				<Landscape />
			</div>
			<h2>Quick start</h2>
			<div className="grid3">
				{pages.slice(1, -2).map(([path, Icon, title, sub]) => (
					<Link className="card" key={path} to={path}>
						<ArrowUpRight className="float-right" />
						<Icon />
						<h3>{title}</h3>
						<p>{sub}</p>
					</Link>
				))}
			</div>
			<h2>Recent activity</h2>
			<div className="grid3">
				<Activity kind="chat" label="Conversations" to="/chat" />
				<Activity kind="doc" label="Documents" to="/library" />
				<Activity kind="interview" label="Interviews" to="/studio" />
			</div>
		</>
	);
}

function Landscape() {
	return (
		<svg aria-hidden="true" viewBox="0 0 470 270" className="scene">
			<defs>
				<pattern id="dots" width="18" height="18" patternUnits="userSpaceOnUse">
					<circle cx="2" cy="2" r="1" fill="#a7ccc2" />
				</pattern>
			</defs>
			<path fill="url(#dots)" d="M0 0H470V270H0Z" />
			<circle cx="300" cy="112" r="82" fill="#ffc471" />
			{[0, 1, 2, 3, 4, 5, 6].map((i) => (
				<path
					key={110 + i * 17}
					stroke="#fff1cb"
					strokeWidth={2 + i}
					d={"M212 " + (112 + 10 * i) + "h180"}
				/>
			))}
			<path
				fill="#84c9b8"
				d="M10 270L151 103L205 153L313 62L393 142L470 80V270Z"
			/>
			<path
				fill="#35998a"
				d="M10 270L151 103L131 194L205 153L313 62L284 164L373 185L470 80V270Z"
			/>
			<path fill="#e7fff7" d="M245 119L313 62L355 104L322 90L310 112L303 89Z" />
			<path fill="#176a64" d="M30 270L201 142L271 200L403 120L470 156V270Z" />
			<path fill="#103c3c" d="M0 270L156 212L245 232L470 155V270Z" />
			{Array.from({ length: 23 }, (_, i) => i).map((i) => (
				<path
					key={110 + i * 17}
					fill="#103c3c"
					transform={
						"translate(" +
						(110 + i * 17) +
						" " +
						(240 - Math.max(0, i - 7) * 5) +
						") scale(" +
						(0.45 + Math.sin(i * 5) * 0.24) +
						")"
					}
					d="M0 0L-23 0L-10 -25H-18L0 -76L18 -25H10L23 0Z"
				/>
			))}
			<path
				d="M240 270Q348 233 279 220T342 190Q256 207 306 216T346 270Z"
				fill="#9ae7cd"
			/>
		</svg>
	);
}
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
							I agree to send messages, recent history, selected document
							excerpts, resumes, interview answers and repository content to
							Groq for generation. Embeddings stay local. Uncheck and save to
							revoke.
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
function Tools() {
	const { prefs, save, error } = useApp();
	const [pending, setPending] = useState<Prefs>();
	const [connections, refresh] = useData<{
		servers: Record<string, string>;
		tools: Record<string, { function: { description: string } }>;
		search: boolean;
	} | null>("/integrations", null);
	const tools = connections?.tools ?? {};
	return (
		<>
			<h1>Integrations</h1>
			<section>
				<p>
					Enabled tools may be called automatically during chat. Document mode
					uses only selected files.
				</p>
				{(["tools", "mcp", "external"] as const).map((k, i) => (
					<label key={k} className="line">
						<input
							type="checkbox"
							checked={(pending ?? prefs)[k]}
							disabled={!!pending}
							onChange={(event) => {
								const next = { ...prefs, [k]: event.target.checked };
								setPending(next);
								save(next)
									.then(refresh)
									.catch(error)
									.finally(() => setPending(undefined));
							}}
						/>
						{
							[
								"Local tools · arithmetic, time, document and interview search",
								"MCP · packaged server and configured loopback server",
								"Allow external queries · weather, public GitHub and configured web search. Queries may contain chat data.",
							][i]
						}
					</label>
				))}
			</section>
			<h2>MCP servers</h2>
			<section>
				{connections
					? Object.entries(connections.servers).map(([name, status]) => (
							<p key={name}>
								<b>{name}</b> · {status}
							</p>
						))
					: "Checking connections…"}
				{connections && !connections.search && (
					<small>
						Web and documentation search unavailable. Configure DM_SEARCH_KEY to
						use Brave.
					</small>
				)}
			</section>
			<h2>Available tools</h2>
			<section>
				{Object.entries(tools).map(([k, v]) => (
					<p key={k}>
						<b>{k}</b> · {v.function.description}
					</p>
				))}
				{!Object.keys(tools).length && "No tools connected."}
				<button type="button" onClick={refresh}>
					Refresh connections
				</button>
			</section>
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
		<div className="shell light p-8">
			<section className="fields mx-auto">
				<h1>DevMentor AI</h1>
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
				<p>{msg}</p>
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
				<nav className={menu ? "open" : ""}>
					<Link className="brand" to="/">
						<SquareTerminal />
						DevMentor <em>AI</em>
					</Link>
					<small>WORKSPACE</small>
					{pages.map(([path, Icon, label]) => (
						<NavLink key={path} to={path} onClick={() => toggle(false)}>
							<Icon />
							{label}
						</NavLink>
					))}
					{ready.auth && (
						<button
							type="button"
							onClick={() =>
								run(async () => {
									await api("/auth/logout", {});
									window.location.replace("/");
								})
							}
						>
							Sign out
						</button>
					)}
					<div className="model">
						{prefs.provider === "groq"
							? ready.groq
								? "Groq key configured"
								: "Groq key missing"
							: prefs.provider === "hosted"
								? "Hosted provider"
								: ready.ready
									? "Ollama ready"
									: "Check Ollama"}
						<small>{prefs.model}</small>
					</div>
				</nav>
				<main>
					<header>
						<button type="button" title="Menu" onClick={() => toggle(!menu)}>
							<Menu />
						</button>
						{pages.find((a) => a[0] === location.pathname)?.[2]}
						<span />
						{busy && "Working…"}
						{prefs.provider === "groq"
							? "Groq · online"
							: prefs.provider === "hosted"
								? "Hosted · data leaves this device"
								: "Local inference"}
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
							{prefs.theme === "light" ? <Moon /> : <Sun />}
						</button>
					</header>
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
							<Route path="/" element={<Home />} />
							<Route path="/chat" element={<Chat />} />
							<Route path="/library" element={<LibraryPage />} />
							<Route path="/settings" element={<SettingsPage />} />
							<Route path="/studio" element={<Studio />} />
							<Route path="/repo" element={<Repository />} />
							<Route path="/code" element={<Code />} />
							<Route
								path="/performance"
								element={
									<Suspense fallback="Loading…">
										<Performance />
									</Suspense>
								}
							/>
							<Route path="/tools" element={<Tools />} />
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
