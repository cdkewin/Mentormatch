import { useEffect, useState } from "react";
import { api } from "../api";
import StatCard from "../components/StatCard";
import { ErrorBanner, Loading } from "../components/ui";

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api.dashboard().then(setStats).catch((e) => setError(e.message));
  }, []);

  if (error) {
    return (
      <div className="mx-auto max-w-6xl px-6 py-8">
        <ErrorBanner message={error} />
      </div>
    );
  }
  if (!stats) {
    return (
      <div className="mx-auto max-w-6xl px-6">
        <Loading label="Loading insights…" />
      </div>
    );
  }

  const pct = (x) => Math.round((x || 0) * 100);

  return (
    <div className="mx-auto max-w-6xl px-6 py-8">
      <h1 className="text-2xl font-bold text-navy-900">Insights dashboard</h1>
      <p className="text-sm text-navy-600">
        The shared, measurable view of the mentorship network.
      </p>

      <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        <StatCard label="Total students" value={stats.total_students} />
        <StatCard label="Total mentors" value={stats.total_mentors} />
        <StatCard
          label="Students matched"
          value={stats.students_matched}
          sub={`${stats.students_matched} of ${stats.total_students} students`}
          percent={pct(stats.match_rate)}
        />
        <StatCard
          label="Match rate"
          value={`${pct(stats.match_rate)}%`}
          sub="students with ≥1 accepted mentor"
          percent={pct(stats.match_rate)}
        />
        <StatCard
          label="Mentor utilisation"
          value={`${pct(stats.mentor_utilisation)}%`}
          sub={`${stats.unmatched_mentors} mentor(s) with no students`}
          percent={pct(stats.mentor_utilisation)}
        />
        <StatCard
          label="Avg response time"
          value={
            stats.avg_response_time_hours == null
              ? "—"
              : `${stats.avg_response_time_hours.toFixed(1)} h`
          }
          sub="time for mentors to respond"
        />
      </div>
    </div>
  );
}
