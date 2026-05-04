"use client";

const PLAN_STYLES: Record<string, string> = {
  free:       "bg-slate-700/60 text-slate-300 ring-1 ring-white/10",
  pro:        "bg-amber-500/15 text-amber-400 ring-1 ring-amber-500/30",
  enterprise: "bg-violet-500/15 text-violet-400 ring-1 ring-violet-500/30",
};

const PLAN_LABELS: Record<string, string> = {
  free: "Free",
  pro: "Pro",
  enterprise: "Enterprise",
};

export function PlanBadge({ plan }: { plan: string }) {
  return (
    <span
      className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${
        PLAN_STYLES[plan] ?? "bg-slate-700/60 text-slate-300"
      }`}
    >
      {PLAN_LABELS[plan] ?? plan}
    </span>
  );
}
