// The "two-node link" brand mark: a mentor node linked to a student node.
export default function Logo({ size = 32 }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 40 40"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
    >
      <line
        x1="12"
        y1="20"
        x2="28"
        y2="20"
        stroke="#14b8a6"
        strokeWidth="3.5"
        strokeLinecap="round"
      />
      <circle cx="11" cy="20" r="7" fill="#0f2a47" />
      <circle cx="29" cy="20" r="7" fill="#14b8a6" />
    </svg>
  );
}

export function Wordmark({ size = 32, light = false }) {
  return (
    <div className="flex items-center gap-2">
      <Logo size={size} />
      <span
        className={`text-lg font-extrabold tracking-tight ${
          light ? "text-white" : "text-navy-900"
        }`}
      >
        Mentor<span className="text-teal-500">Match</span>
      </span>
    </div>
  );
}
