import { useEffect, useState } from "react";
import { api } from "../api";
import { useAuth } from "../auth";
import {
  Button,
  Card,
  ErrorBanner,
  Loading,
  StatusPill,
} from "../components/ui";

export default function MentorHome() {
  const { user } = useAuth();
  const profile = user?.mentor_profile;

  const [requests, setRequests] = useState(null);
  const [error, setError] = useState("");
  const [actingId, setActingId] = useState(null);

  async function load() {
    setError("");
    try {
      setRequests(await api.myRequests());
    } catch (err) {
      setError(err.message);
      setRequests([]);
    }
  }

  useEffect(() => {
    load();
  }, []);

  async function respond(id, action) {
    setActingId(id);
    setError("");
    try {
      if (action === "accept") await api.acceptRequest(id);
      else await api.declineRequest(id);
      await load();
    } catch (err) {
      setError(err.message);
    } finally {
      setActingId(null);
    }
  }

  const pending = (requests || []).filter((r) => r.status === "pending");
  const resolved = (requests || []).filter((r) => r.status !== "pending");
  const acceptedCount = (requests || []).filter(
    (r) => r.status === "accepted"
  ).length;

  return (
    <div className="mx-auto max-w-4xl px-6 py-8">
      <h1 className="text-2xl font-bold text-navy-900">
        Welcome, {user?.user?.name?.split(" ")[0]}
      </h1>
      <p className="text-sm text-navy-600">
        {profile?.expertise} mentor
        {profile ? ` · ${acceptedCount}/${profile.capacity} mentees · ${profile.availability_hours} h/mo` : ""}
      </p>

      <ErrorBanner message={error} />

      <section className="mt-6">
        <h2 className="mb-3 text-lg font-semibold text-navy-900">
          Incoming requests
          {pending.length > 0 && (
            <span className="ml-2 rounded-full bg-teal-500 px-2 py-0.5 text-xs font-semibold text-white">
              {pending.length}
            </span>
          )}
        </h2>

        {requests === null ? (
          <Loading />
        ) : pending.length === 0 ? (
          <Card className="p-6 text-center text-sm text-navy-600">
            No pending requests right now.
          </Card>
        ) : (
          <div className="flex flex-col gap-3">
            {pending.map((r) => (
              <Card key={r.id} className="p-5">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <div className="font-semibold text-navy-900">
                      {r.student_name}
                    </div>
                    <div className="text-sm text-navy-600">
                      {r.student_field}
                      {r.student_help_needed
                        ? ` · needs ${r.student_help_needed}`
                        : ""}
                    </div>
                  </div>
                  <div className="flex gap-2">
                    <Button
                      variant="primary"
                      disabled={actingId === r.id}
                      onClick={() => respond(r.id, "accept")}
                    >
                      Accept
                    </Button>
                    <Button
                      variant="danger"
                      disabled={actingId === r.id}
                      onClick={() => respond(r.id, "decline")}
                    >
                      Decline
                    </Button>
                  </div>
                </div>
              </Card>
            ))}
          </div>
        )}
      </section>

      {resolved.length > 0 && (
        <section className="mt-10">
          <h2 className="mb-3 text-lg font-semibold text-navy-900">History</h2>
          <Card className="divide-y divide-navy-100">
            {resolved.map((r) => (
              <div
                key={r.id}
                className="flex items-center justify-between px-5 py-4"
              >
                <div>
                  <div className="font-medium text-navy-900">
                    {r.student_name}
                  </div>
                  <div className="text-sm text-navy-600">{r.student_field}</div>
                </div>
                <StatusPill status={r.status} />
              </div>
            ))}
          </Card>
        </section>
      )}
    </div>
  );
}
