import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";
import { Button } from "../components/ui";
import Logo from "../components/Logo";

function MiniStat({ value, label }) {
  return (
    <div className="text-center">
      <div className="text-2xl font-extrabold text-white">{value}</div>
      <div className="text-xs font-medium text-teal-200/80">{label}</div>
    </div>
  );
}

export default function Landing() {
  const [stats, setStats] = useState(null);

  useEffect(() => {
    api.dashboard().then(setStats).catch(() => {});
  }, []);

  return (
    <div>
      {/* Hero */}
      <section className="bg-gradient-to-br from-navy-800 to-navy-900">
        <div className="mx-auto max-w-6xl px-6 py-20 text-center">
          <div className="mx-auto mb-6 flex w-fit items-center gap-2 rounded-full bg-white/10 px-4 py-1.5 text-sm text-teal-200">
            <Logo size={20} />
            Student Entrepreneurial Society · Romania
          </div>
          <h1 className="mx-auto max-w-3xl text-4xl font-extrabold leading-tight text-white sm:text-5xl">
            Connect every student entrepreneur with the{" "}
            <span className="text-teal-400">right mentor</span>.
          </h1>
          <p className="mx-auto mt-5 max-w-xl text-lg text-navy-100/80">
            Find a relevant, responsive mentor in minutes — not weeks. Structured,
            measurable, and free for students.
          </p>
          <div className="mt-8 flex justify-center gap-3">
            <Link to="/login">
              <Button variant="primary" className="px-6 py-3 text-base">
                Get started
              </Button>
            </Link>
            <Link to="/dashboard">
              <Button variant="outlineLight" className="px-6 py-3 text-base">
                See the impact
              </Button>
            </Link>
          </div>

          {stats && (
            <div className="mx-auto mt-14 grid max-w-lg grid-cols-3 gap-6 border-t border-white/10 pt-8">
              <MiniStat value={stats.total_students} label="students" />
              <MiniStat value={stats.total_mentors} label="mentors" />
              <MiniStat
                value={`${Math.round(stats.match_rate * 100)}%`}
                label="match rate"
              />
            </div>
          )}
        </div>
      </section>

      {/* How it works */}
      <section className="mx-auto max-w-6xl px-6 py-16">
        <h2 className="text-center text-2xl font-bold text-navy-900">
          How matching works
        </h2>
        <div className="mt-10 grid gap-6 sm:grid-cols-3">
          {[
            {
              n: "1",
              t: "Tell us about your idea",
              d: "Your field, stage, and what help you need.",
            },
            {
              n: "2",
              t: "Get ranked mentor matches",
              d: "Scored by expertise fit and availability.",
            },
            {
              n: "3",
              t: "Request & connect",
              d: "The mentor accepts and you're matched.",
            },
          ].map((s) => (
            <div
              key={s.n}
              className="rounded-2xl border border-navy-100 bg-white p-6 shadow-sm"
            >
              <div className="flex h-10 w-10 items-center justify-center rounded-full bg-teal-500 text-base font-bold text-white">
                {s.n}
              </div>
              <h3 className="mt-4 font-semibold text-navy-900">{s.t}</h3>
              <p className="mt-1 text-sm text-navy-600">{s.d}</p>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
