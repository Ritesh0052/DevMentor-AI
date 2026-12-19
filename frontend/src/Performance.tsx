import {
	LineChart,
	Line,
	ResponsiveContainer,
	XAxis,
	YAxis,
	Tooltip,
	CartesianGrid,
} from "recharts";
import { Link } from "react-router-dom";
import { useData } from "./common";
import { date } from "./api";
import type { Session } from "./Studio";
type Stats = {
	overall: number | null;
	trend: { id: string; score: number; updated: number }[];
	topics: Record<string, number>;
	misses: Record<string, number>;
	strengths: string[];
	weaknesses: string[];
	completed: number;
	unfinished: number;
	recommendations: string[];
};
export default function Performance() {
	const [stats] = useData<Stats | null>("/performance", null);
	const [history] = useData<Session[]>("/items/interview", []);
	if (!stats) return <p>Loading performance…</p>;
	return (
		<>
			<h1>Performance Analytics</h1>
			<p>
				Exploratory and legacy practice estimates. Structured results appear in
				individual reports. Each scored answer counts equally. Skips, unscored
				answers and earlier Studio grades are excluded from new Studio averages.
				Knowledge recommendations use responsive answers.
			</p>
			<div className="grid3">
				<section>
					Average score<h2>{stats.overall ?? "—"}</h2>
				</section>
				<section>
					Completed<h2>{stats.completed}</h2>
				</section>
				<section>
					Unfinished<h2>{stats.unfinished}</h2>
				</section>
			</div>
			{stats.trend.length ? (
				<>
					<h2>Score history</h2>
					<section>
						{stats.trend.length > 1 ? (
							<ResponsiveContainer width="100%" height={230}>
								<LineChart
									data={stats.trend.map((t) => ({
										...t,
										day: date(t.updated),
									}))}
								>
									<CartesianGrid
										vertical={false}
										stroke="#a0abb5"
										strokeDasharray="4 4"
									/>
									<XAxis dataKey="day" />
									<YAxis domain={[0, 100]} />
									<Tooltip />
									<Line dataKey="score" stroke="#11967b" strokeWidth={3} />
								</LineChart>
							</ResponsiveContainer>
						) : (
							<p>Complete another scored interview to see a trend.</p>
						)}
					</section>
					<h2>Topics</h2>
					<section>
						{Object.entries(stats.topics).map(([name, value]) => (
							<div className="line" key={name}>
								{name} · {value}/100 · {stats.misses[name] ?? 0} below 60
							</div>
						))}
						<p>Strengths · {stats.strengths.join(", ") || "—"}</p>
						<p>Needs practice · {stats.weaknesses.join(", ") || "—"}</p>
						<h3>Study next</h3>
						{Array.from(new Set(stats.recommendations)).map((t) => (
							<p key={t}>{t}</p>
						))}
					</section>
				</>
			) : (
				<p>Complete an interview to see topic scores and recommendations.</p>
			)}
			<h2>Recent interviews</h2>
			{history.map((i) => (
				<Link key={i.id} className="line" to={"/studio?id=" + i.id}>
					{i.name} · {i.body.status} · {date(i.updated)}
				</Link>
			))}
			<Link className="primary" to="/studio">
				Open interview studio
			</Link>
		</>
	);
}
