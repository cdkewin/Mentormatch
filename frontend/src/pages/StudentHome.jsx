import { useEffect, useState } from "react";
import { api } from "../api";
import { useAuth } from "../auth";
import MentorCard from "../components/MentorCard";
import {
  Card,
  ErrorBanner,
  Loading,
  StatusPill,
} from "../components/ui";

export default function StudentHome() {
  const { user } = useAuth();
  const profile = user?.student_profile;

  const [suggestions, setSuggestions] = useState(null);
  const [requests, setRequests] = useState([]);
  const [error, setError] = useState("");
  const [requestingId, setRequestingId] = useState(null);

  async function loadAll() {
    setError("");
    try {
      const [sug, reqs] = await Promise.all([
        api.suggestions(),
        api.myRequests(),
      ]);
      setSuggestions(sug);
      setRequests(reqs);
    } catch (err) {
      setError(err.message);
      setSuggestions([]);
    }
  }

  useEffect(() => {
    loadAll();
  }, []);

  async function handleRequest(mentorId) {
    setRequestingId(mentorId);
    setError("");
    try {
      await api.createRequest(mentorId);
      await loadAll();
    } catch (err) {
      setError(err.message);
    } finally {
      setRequestingId(null);
    }
  }

  return (
    <div className="mx-auto max-w-6xl px-6 py-8">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-navy-900">
            Hi {user?.user?.name?.split(" ")[0]} 👋
          </h1>
          <p className="text-sm text-navy-600">
            {profile?.field ? (
              <>
                {profile.field}
                {profile.idea_stage ? ` · ${profile.idea_stage}` : ""}
                {profile.help_needed ? ` · needs ${profile.help_needed}` : ""}
              </>
            ) : (
              "Find a mentor that fits your idea."
            )}
          </p>
        </div>
      </div>

      <ErrorBanner message={error} />

      {/* Suggestions */}
      <section className="mt-6">
        <h2 className="mb-3 text-lg font-semibold text-navy-900">
          Suggested mentors for you
        </h2>
        {suggestions === null ? (
          <Loading label="Finding your best matches…" />
        ) : suggestions.length === 0 ? (
          <Card className="p-8 text-center text-sm text-navy-600">
            No mentors available right now. Check back soon, or update your field
            in your profile.
          </Card>
        ) : (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {suggestions.map((m) => (
              <MentorCard
                key={m.mentor_id}
                mentor={m}
                onRequest={handleRequest}
                requesting={requestingId === m.mentor_id}
              />
            ))}
          </div>
        )}
      </section>

      {/* My requests */}
      <section className="mt-10">
        <h2 className="mb-3 text-lg font-semibold text-navy-900">My requests</h2>
        {requests.length === 0 ? (
          <Card className="p-6 text-center text-sm text-navy-600">
            You haven't requested any mentors yet.
          </Card>
        ) : (
          <Card className="divide-y divide-navy-100">
            {requests.map((r) => (
              <div
                key={r.id}
                className="flex items-center justify-between px-5 py-4"
              >
                <div>
                  <div className="font-medium text-navy-900">
                    {r.mentor_name}
                  </div>
                  <div className="text-sm text-navy-600">
                    {r.mentor_expertise}
                  </div>
                </div>
                <StatusPill status={r.status} />
              </div>
            ))}
          </Card>
        )}
      </section>
    </div>
  );
}
