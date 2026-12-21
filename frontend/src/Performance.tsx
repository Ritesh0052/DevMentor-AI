import { Link } from "react-router-dom";
import { useData } from "./common";
import { date } from "./api";
import type { Session } from "./Studio";
type Stats = {
	completed: number;
	unfinished: number;
};
export default function Performance() {
	const [stats] = useData<Stats | null>("/performance", null);
	const [history] = useData<Session[]>("/items/interview", []);
	if (!stats) return <p>Loading performance…</p>;
	return (
		<>
			<h1>Practice history</h1>
			<p>
				Reopen an interview to review your answers and feedback. AI-estimated
				practice scores stay in their individual reports.
			</p>
			<div className="grid3">
				<section>
					Completed<h2>{stats.completed}</h2>
				</section>
				<section>
					Unfinished<h2>{stats.unfinished}</h2>
				</section>
			</div>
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
