"use client";

type Advantage = "home" | "away" | "equal" | "no_data";

export interface ComparisonRow {
  label: string;
  home: number | null;
  away: number | null;
  advantage: Advantage;
  format?: (v: number) => string;
  lowerIsBetter?: boolean;
}

interface Props {
  homeTeam: string;
  awayTeam: string;
  homeScore?: number | null;
  awayScore?: number | null;
  rows: ComparisonRow[];
}

function Bar({
  value,
  max,
  isWinner,
  side,
}: {
  value: number | null;
  max: number;
  isWinner: boolean;
  side: "home" | "away";
}) {
  if (value === null || max === 0) return null;
  const pct = Math.round((value / max) * 100);
  return (
    <div
      className={`h-1 rounded-full transition-all ${
        isWinner ? "bg-amber-500" : "bg-slate-600"
      } ${side === "home" ? "ml-auto" : ""}`}
      style={{ width: `${pct}%` }}
    />
  );
}

function Cell({
  value,
  isWinner,
  format,
  max,
  side,
}: {
  value: number | null;
  isWinner: boolean;
  format: (v: number) => string;
  max: number;
  side: "home" | "away";
}) {
  return (
    <td className={`px-4 py-3 text-center tabular-nums ${side === "home" ? "text-right" : "text-left"}`}>
      <div className={`flex flex-col gap-1 ${side === "home" ? "items-end" : "items-start"}`}>
        <span className={`text-sm font-semibold ${isWinner ? "text-amber-400" : "text-slate-400"}`}>
          {value !== null ? format(value) : "—"}
        </span>
        {value !== null && (
          <Bar value={value} max={max} isWinner={isWinner} side={side} />
        )}
      </div>
    </td>
  );
}

export function ComparisonTable({
  homeTeam,
  awayTeam,
  homeScore,
  awayScore,
  rows,
}: Props) {
  return (
    <div className="overflow-x-auto rounded-xl border border-white/[.06]">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-white/[.06] bg-[#1c2a3a]">
            <th className="w-[45%] px-4 py-3 text-right text-xs font-semibold text-slate-200">
              {homeTeam}
              {homeScore != null && (
                <span className="ml-2 text-base font-bold text-amber-400">{homeScore}</span>
              )}
            </th>
            <th className="w-[10%] px-2 py-3 text-center text-xs font-semibold uppercase tracking-widest text-slate-500">
              VS
            </th>
            <th className="w-[45%] px-4 py-3 text-left text-xs font-semibold text-slate-200">
              {awayScore != null && (
                <span className="mr-2 text-base font-bold text-blue-400">{awayScore}</span>
              )}
              {awayTeam}
            </th>
          </tr>
        </thead>
        <tbody className="divide-y divide-white/[.04] bg-[#162130]">
          {rows.map((row) => {
            const fmt = row.format ?? ((v: number) => v.toFixed(1));
            const homeWins = row.advantage === "home";
            const awayWins = row.advantage === "away";
            const max = Math.max(row.home ?? 0, row.away ?? 0);
            return (
              <tr key={row.label} className="hover:bg-white/[.02]">
                <Cell value={row.home} isWinner={homeWins} format={fmt} max={max} side="home" />
                <td className="px-2 py-3 text-center text-xs text-slate-500 whitespace-nowrap">
                  {row.label}
                </td>
                <Cell value={row.away} isWinner={awayWins} format={fmt} max={max} side="away" />
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
