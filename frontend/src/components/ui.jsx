// Small reusable UI primitives styled in the MentorMatch brand.

export function Button({ variant = "primary", className = "", ...props }) {
  const base =
    "inline-flex items-center justify-center gap-2 rounded-lg px-4 py-2.5 text-sm font-semibold transition-colors disabled:opacity-50 disabled:cursor-not-allowed focus:outline-none focus:ring-2 focus:ring-teal-500/40";
  const variants = {
    primary: "bg-teal-500 text-white hover:bg-teal-600 shadow-sm",
    navy: "bg-navy-800 text-white hover:bg-navy-700 shadow-sm",
    outline:
      "border border-navy-200 bg-white text-navy-800 hover:bg-navy-50",
    outlineLight:
      "border border-white/40 bg-transparent text-white hover:bg-white/10",
    ghost: "text-navy-700 hover:bg-navy-100",
    danger: "border border-red-200 bg-white text-red-600 hover:bg-red-50",
  };
  return (
    <button className={`${base} ${variants[variant]} ${className}`} {...props} />
  );
}

export function Card({ className = "", children }) {
  return (
    <div
      className={`rounded-2xl bg-white border border-navy-100 shadow-sm ${className}`}
    >
      {children}
    </div>
  );
}

export function Field({ label, children, hint }) {
  return (
    <label className="block">
      <span className="mb-1 block text-sm font-medium text-navy-700">
        {label}
      </span>
      {children}
      {hint && <span className="mt-1 block text-xs text-navy-600/70">{hint}</span>}
    </label>
  );
}

export function Input(props) {
  return (
    <input
      {...props}
      className={`w-full rounded-lg border border-navy-200 bg-white px-3 py-2.5 text-sm text-navy-900 placeholder-navy-600/40 focus:border-teal-500 focus:outline-none focus:ring-2 focus:ring-teal-500/30 ${
        props.className || ""
      }`}
    />
  );
}

export function Select(props) {
  return (
    <select
      {...props}
      className={`w-full rounded-lg border border-navy-200 bg-white px-3 py-2.5 text-sm text-navy-900 focus:border-teal-500 focus:outline-none focus:ring-2 focus:ring-teal-500/30 ${
        props.className || ""
      }`}
    />
  );
}

const STATUS_STYLES = {
  pending: "bg-amber-100 text-amber-700",
  accepted: "bg-teal-100 text-teal-700",
  declined: "bg-red-100 text-red-600",
};

export function StatusPill({ status }) {
  return (
    <span
      className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-semibold capitalize ${
        STATUS_STYLES[status] || "bg-navy-100 text-navy-700"
      }`}
    >
      {status}
    </span>
  );
}

export function Spinner({ className = "" }) {
  return (
    <div
      className={`h-5 w-5 animate-spin rounded-full border-2 border-navy-200 border-t-teal-500 ${className}`}
    />
  );
}

export function ErrorBanner({ message }) {
  if (!message) return null;
  return (
    <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
      {message}
    </div>
  );
}

export function Loading({ label = "Loading…" }) {
  return (
    <div className="flex items-center gap-3 py-12 text-navy-600">
      <Spinner />
      <span className="text-sm">{label}</span>
    </div>
  );
}
