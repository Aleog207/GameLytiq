"use client";

type Direction = "up" | "down" | "flat" | "no_data";

interface Props {
  label: string;
  last_game: number | null;
  recent_avg: number;
  delta: number | null;
  direction: Direction;
  format?: (v: number) => string;
}

function TrendBadge({ direction, delta }: { direction: Direction; delta: number | null }) {
  if (direction === "no_data" || delta === null) {
    return <span className="text-xs text-slate-600">—</span>;
  }
  const styles: Record<Direction, string> = {
    up:      "text-green-400 bg-green-500/10 ring-1 ring-green-500/20",
    down:    "text-red-400 bg-red-500/10 ring-1 ring-red-500/20",
    flat:    "text-slate-400 bg-white/5",
    no_data: "",
  };
  const arrows: Record<Direction, string> = {
    up: "↑", down: "↓", flat: "→", no_data: "",
  };
  const sign = delta > 0 ? "+" : "";
  return (
    <span className={`inline-flex items-center gap-0.5 rounded px-2 py-0.5 text-xs font-semibold tabular-nums ${styles[direction]}`}>
      {arrows[direction]} {sign}{delta.toFixed(1)}
    </span>
  );
}

export function TrendRow({ label, last_game, recent_avg, delta, direction, format }: Props) {
  const fmt = format ?? ((v: number) => v.toFixed(1));
  return (
    <tr className="border-b border-white/[.04] last:border-0">
      <td className="py-2.5 pr-4 text-sm text-slate-400 whitespace-nowrap">{label}</td>
      <td className="py-2.5 pr-4 text-sm font-bold text-slate-100 tabular-nums">
        {last_game !== null ? fmt(last_game) : "—"}
      </td>
      <td className="py-2.5 pr-4 text-sm text-slate-400 tabular-nums">{fmt(recent_avg)}</td>
      <td className="py-2.5">
        <TrendBadge direction={direction} delta={delta} />
      </td>
    </tr>
  );
}

export function TrendTableHeader({ gamesLabel }: { gamesLabel: string }) {
  return (
    <tr className="text-xs font-semibold uppercase tracking-widest text-slate-600">
      <th className="pb-3 pr-4 text-left">Métrica</th>
      <th className="pb-3 pr-4 text-left">Último</th>
      <th className="pb-3 pr-4 text-left">{gamesLabel}</th>
      <th className="pb-3 text-left">Tendencia</th>
    </tr>
  );
}
