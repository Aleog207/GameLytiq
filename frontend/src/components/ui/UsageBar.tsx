"use client";

import { useFetch } from "@/hooks/useFetch";
import type { UsageSummary } from "@/types";

function formatResetTime(iso: string) {
  return new Date(iso).toLocaleTimeString("es-VE", {
    hour: "2-digit",
    minute: "2-digit",
    timeZoneName: "short",
  });
}

export function UsageBar() {
  const { data, loading } = useFetch<UsageSummary>("/billing/usage");

  if (loading || !data) {
    return <div className="h-20 animate-pulse rounded-xl bg-white/[.04]" />;
  }

  const unlimited = data.daily_limit === -1 || data.remaining_today === -1;
  const pct = unlimited ? 0 : Math.min(100, (data.used_today / data.daily_limit) * 100);
  const nearLimit = !unlimited && pct >= 80;
  const atLimit = !unlimited && data.remaining_today === 0;

  const barColor = atLimit
    ? "bg-red-500"
    : nearLimit
    ? "bg-amber-500"
    : "bg-blue-500";

  const borderColor = atLimit
    ? "border-red-500/20 bg-red-500/5"
    : nearLimit
    ? "border-amber-500/20 bg-amber-500/5"
    : "border-white/[.06] bg-white/[.02]";

  return (
    <div className={`rounded-xl border p-4 ${borderColor}`}>
      <div className="mb-2 flex items-center justify-between">
        <span className="text-sm font-medium text-slate-300">Uso de análisis hoy</span>
        <span
          className={`text-sm font-bold tabular-nums ${
            atLimit ? "text-red-400" : nearLimit ? "text-amber-400" : "text-slate-200"
          }`}
        >
          {unlimited
            ? `${data.used_today} generados`
            : `${data.used_today} / ${data.daily_limit}`}
        </span>
      </div>

      {!unlimited && (
        <div className="mb-2 h-1.5 w-full overflow-hidden rounded-full bg-white/10">
          <div
            className={`h-1.5 rounded-full transition-all ${barColor}`}
            style={{ width: `${pct}%` }}
          />
        </div>
      )}

      <p className="text-xs text-slate-500">
        {atLimit ? (
          <span className="font-medium text-red-400">
            Límite alcanzado — se reinicia a las {formatResetTime(data.reset_at)}
          </span>
        ) : unlimited ? (
          `Plan ${data.plan_label} — sin límite práctico`
        ) : (
          `${data.remaining_today} restantes — se reinicia a las ${formatResetTime(data.reset_at)}`
        )}
      </p>
    </div>
  );
}
