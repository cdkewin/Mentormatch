import { Card } from "./ui";

// A navy stat card with an optional teal progress bar.
export default function StatCard({ label, value, sub, percent }) {
  return (
    <Card className="p-5">
      <div className="text-sm font-medium text-navy-600">{label}</div>
      <div className="mt-1 text-3xl font-extrabold text-navy-900">{value}</div>
      {sub && <div className="mt-0.5 text-xs text-navy-600/70">{sub}</div>}
      {percent != null && (
        <div className="mt-3 h-2 w-full overflow-hidden rounded-full bg-navy-100">
          <div
            className="h-full rounded-full bg-teal-500 transition-all"
            style={{ width: `${Math.min(100, Math.max(0, percent))}%` }}
          />
        </div>
      )}
    </Card>
  );
}
