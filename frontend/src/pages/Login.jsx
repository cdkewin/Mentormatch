import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../auth";
import { Wordmark } from "../components/Logo";
import { Button, Card, ErrorBanner, Field, Input, Select } from "../components/ui";

export default function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();

  const [mode, setMode] = useState("login"); // login | register
  const [role, setRole] = useState("student");
  const [form, setForm] = useState({
    email: "",
    password: "",
    name: "",
    field: "",
    idea_stage: "",
    help_needed: "",
    expertise: "",
    industry: "",
    availability_hours: 5,
    capacity: 3,
  });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  function set(key, value) {
    setForm((f) => ({ ...f, [key]: value }));
  }

  function goHome(r) {
    navigate(r === "mentor" ? "/mentor" : "/student");
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      if (mode === "register") {
        await api.register({
          email: form.email,
          password: form.password,
          name: form.name,
          role,
          field: form.field,
          idea_stage: form.idea_stage,
          help_needed: form.help_needed,
          expertise: form.expertise,
          industry: form.industry,
          availability_hours: Number(form.availability_hours) || 0,
          capacity: Number(form.capacity) || 0,
        });
      }
      const me = await login(form.email, form.password);
      goHome(me.user.role);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="mx-auto flex max-w-md flex-col px-6 py-12">
      <div className="mb-6 flex justify-center">
        <Wordmark size={36} />
      </div>

      <Card className="p-6">
        {/* Mode toggle */}
        <div className="mb-6 grid grid-cols-2 gap-1 rounded-lg bg-navy-100 p-1">
          {["login", "register"].map((m) => (
            <button
              key={m}
              type="button"
              onClick={() => {
                setMode(m);
                setError("");
              }}
              className={`rounded-md py-2 text-sm font-semibold capitalize transition-colors ${
                mode === m
                  ? "bg-white text-navy-900 shadow-sm"
                  : "text-navy-600 hover:text-navy-800"
              }`}
            >
              {m === "login" ? "Log in" : "Sign up"}
            </button>
          ))}
        </div>

        <form onSubmit={handleSubmit} className="flex flex-col gap-4">
          {mode === "register" && (
            <>
              {/* Role selector */}
              <div className="grid grid-cols-2 gap-2">
                {["student", "mentor"].map((r) => (
                  <button
                    key={r}
                    type="button"
                    onClick={() => setRole(r)}
                    className={`rounded-lg border px-3 py-2.5 text-sm font-semibold capitalize transition-colors ${
                      role === r
                        ? "border-teal-500 bg-teal-50 text-teal-700"
                        : "border-navy-200 bg-white text-navy-600 hover:bg-navy-50"
                    }`}
                  >
                    I'm a {r}
                  </button>
                ))}
              </div>
              <Field label="Full name">
                <Input
                  required
                  value={form.name}
                  onChange={(e) => set("name", e.target.value)}
                  placeholder="Ada Popescu"
                />
              </Field>
            </>
          )}

          <Field label="Email">
            <Input
              type="email"
              required
              value={form.email}
              onChange={(e) => set("email", e.target.value)}
              placeholder="you@uni.ro"
            />
          </Field>
          <Field label="Password">
            <Input
              type="password"
              required
              value={form.password}
              onChange={(e) => set("password", e.target.value)}
              placeholder="••••••••"
            />
          </Field>

          {mode === "register" && role === "student" && (
            <>
              <Field label="Field" hint="e.g. Engineering, Business, Finance">
                <Input
                  value={form.field}
                  onChange={(e) => set("field", e.target.value)}
                  placeholder="Engineering"
                />
              </Field>
              <div className="grid grid-cols-2 gap-3">
                <Field label="Idea stage">
                  <Input
                    value={form.idea_stage}
                    onChange={(e) => set("idea_stage", e.target.value)}
                    placeholder="prototype"
                  />
                </Field>
                <Field label="Help needed">
                  <Input
                    value={form.help_needed}
                    onChange={(e) => set("help_needed", e.target.value)}
                    placeholder="funding"
                  />
                </Field>
              </div>
            </>
          )}

          {mode === "register" && role === "mentor" && (
            <>
              <Field label="Expertise" hint="The field you mentor in">
                <Input
                  value={form.expertise}
                  onChange={(e) => set("expertise", e.target.value)}
                  placeholder="Engineering"
                />
              </Field>
              <Field label="Industry">
                <Input
                  value={form.industry}
                  onChange={(e) => set("industry", e.target.value)}
                  placeholder="SaaS"
                />
              </Field>
              <div className="grid grid-cols-2 gap-3">
                <Field label="Hours / month">
                  <Input
                    type="number"
                    min="0"
                    value={form.availability_hours}
                    onChange={(e) => set("availability_hours", e.target.value)}
                  />
                </Field>
                <Field label="Max students">
                  <Input
                    type="number"
                    min="0"
                    value={form.capacity}
                    onChange={(e) => set("capacity", e.target.value)}
                  />
                </Field>
              </div>
            </>
          )}

          <ErrorBanner message={error} />

          <Button type="submit" disabled={busy} className="mt-1 w-full py-3">
            {busy
              ? "Please wait…"
              : mode === "login"
              ? "Log in"
              : "Create account"}
          </Button>
        </form>
      </Card>

      <p className="mt-4 text-center text-xs text-navy-600/70">
        Sample accounts use password <code className="font-mono">pw12345</code> —
        try <span className="font-semibold">dan@uni.ro</span> or{" "}
        <span className="font-semibold">ana.pop@corp.ro</span>.
      </p>
    </div>
  );
}
