"use client";

interface Props {
  label: string;
  value: number | string;
  sublabel?: string;
  accent?: "amber" | "blue" | "green" | "purple";
  icon?: React.ReactNode;
}

const accentMap = {
  amber:  { bar: "bg-amber-500",   text: "text-amber-400",  glow: "shadow-[0_0_20px_rgba(245,158,11,.12)]" },
  blue:   { bar: "bg-blue-500",    text: "text-blue-400",   glow: "shadow-[0_0_20px_rgba(59,130,246,.12)]" },
  green:  { bar: "bg-green-500",   text: "text-green-400",  glow: "shadow-[0_0_20px_rgba(34,197,94,.12)]" },
  purple: { bar: "bg-purple-500",  text: "text-purple-400", glow: "shadow-[0_0_20px_rgba(139,92,246,.12)]" },
};

export function StatCard({ label, value, sublabel, accent = "amber", icon }: Props) {
  const { bar, text, glow } = accentMap[accent];
  return (
    <div
      className={`relative overflow-hidden rounded-xl border border-white/[.06] bg-[#162130] p-5 ${glow} transition-transform hover:-translate-y-0.5`}
    >
      {/* Accent bar */}
      <div className={`absolute left-0 top-0 h-full w-1 ${bar}`} />

      <div className="flex items-start justify-between">
        <div className="pl-2">
          <p className="text-xs font-medium uppercase tracking-widest text-slate-500">{label}</p>
          <p className={`mt-1.5 text-3xl font-bold tabular-nums ${text}`}>{value}</p>
          {sublabel && (
            <p className="mt-1 text-xs text-slate-500">{sublabel}</p>
          )}
        </div>
        {icon && (
          <div className="rounded-lg bg-white/[.04] p-2.5 text-slate-400">
            {icon}
          </div>
        )}
      </div>
    </div>
  );
}
