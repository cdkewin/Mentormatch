import { Button, Card } from "./ui";

function initials(name) {
  return name
    .split(" ")
    .map((w) => w[0])
    .slice(0, 2)
    .join("")
    .toUpperCase();
}

// A suggested mentor with a match-score badge and a Request button.
export default function MentorCard({ mentor, onRequest, requesting, requested }) {
  return (
    <Card className="flex flex-col gap-4 p-5">
      <div className="flex items-start justify-between gap-3">
        <div className="flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-full bg-navy-800 text-sm font-bold text-white">
            {initials(mentor.name)}
          </div>
          <div>
            <div className="font-semibold text-navy-900">{mentor.name}</div>
            <div className="text-sm text-navy-600">
              {mentor.expertise}
              {mentor.industry ? ` · ${mentor.industry}` : ""}
            </div>
          </div>
        </div>
        <div className="flex flex-col items-center rounded-lg bg-teal-50 px-3 py-1.5">
          <span className="text-base font-extrabold text-teal-700">
            {mentor.score.toFixed(1)}
          </span>
          <span className="text-[10px] font-medium uppercase tracking-wide text-teal-600">
            match
          </span>
        </div>
      </div>

      <div className="flex items-center gap-2 text-xs text-navy-600">
        <span className="rounded-full bg-navy-100 px-2 py-1">
          {mentor.availability_hours} h/mo available
        </span>
      </div>

      <Button
        onClick={() => onRequest(mentor.mentor_id)}
        disabled={requesting || requested}
        className="w-full"
      >
        {requested ? "Requested ✓" : requesting ? "Requesting…" : "Request mentor"}
      </Button>
    </Card>
  );
}
