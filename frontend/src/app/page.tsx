"use client";

import { useEffect, useState } from "react";
import { useFetch } from "@/hooks/useFetch";
import { StatCard } from "@/components/ui/StatCard";
import { DataTable } from "@/components/ui/DataTable";
import { AnalysisPanel } from "@/components/ui/AnalysisPanel";
import { AdminPanel } from "@/components/ui/AdminPanel";
import { LoginForm } from "@/components/ui/LoginForm";
import { MyReportsPanel } from "@/components/ui/MyReportsPanel";
import { PlanBadge } from "@/components/ui/PlanBadge";
import { UsageBar } from "@/components/ui/UsageBar";
import { BarChart } from "@/components/charts/BarChart";
import { TrendRow, TrendTableHeader } from "@/components/ui/TrendRow";
import { ComparisonTable } from "@/components/ui/ComparisonTable";
import { clearToken, isAuthenticated } from "@/lib/auth";
import type {
  DashboardSummary,
  MatchReadDetail,
  MatchComparisonResponse,
  PlayerRead,
  PlayerTrendsResponse,
  TeamRead,
  TeamTrendsResponse,
  TeamMatchAnalytics,
  PlayerMatchAnalytics,
  UserRead,
} from "@/types";

// ---------------------------------------------------------------------------
// Constants
// ---------------------------------------------------------------------------

const SEED_MATCH_ID = "00000000-0000-0000-0000-000000001000";

// ---------------------------------------------------------------------------
// Types
// ---------------------------------------------------------------------------

type Tab = "overview" | "matches" | "players" | "teams" | "ai" | "admin";

const BASE_TABS: { id: Tab; label: string; icon: React.ReactNode }[] = [
  {
    id: "overview",
    label: "Resumen",
    icon: (
      <svg viewBox="0 0 24 24" className="h-4 w-4" fill="none" stroke="currentColor" strokeWidth={2}>
        <rect x="3" y="3" width="7" height="7" rx="1" />
        <rect x="14" y="3" width="7" height="7" rx="1" />
        <rect x="3" y="14" width="7" height="7" rx="1" />
        <rect x="14" y="14" width="7" height="7" rx="1" />
      </svg>
    ),
  },
  {
    id: "matches",
    label: "Partidos",
    icon: (
      <svg viewBox="0 0 24 24" className="h-4 w-4" fill="none" stroke="currentColor" strokeWidth={2}>
        <circle cx="12" cy="12" r="9" />
        <path d="M12 3a9 9 0 019 9" />
        <path d="M3 12a9 9 0 019 9" />
        <path d="M7.5 3.5c2 3 3 5.5 3 8.5s-1 6-3 8.5" />
        <path d="M16.5 3.5c-2 3-3 5.5-3 8.5s1 6 3 8.5" />
      </svg>
    ),
  },
  {
    id: "players",
    label: "Jugadores",
    icon: (
      <svg viewBox="0 0 24 24" className="h-4 w-4" fill="none" stroke="currentColor" strokeWidth={2}>
        <path strokeLinecap="round" strokeLinejoin="round" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
      </svg>
    ),
  },
  {
    id: "teams",
    label: "Equipos",
    icon: (
      <svg viewBox="0 0 24 24" className="h-4 w-4" fill="none" stroke="currentColor" strokeWidth={2}>
        <path strokeLinecap="round" strokeLinejoin="round" d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0z" />
      </svg>
    ),
  },
  {
    id: "ai",
    label: "Análisis IA",
    icon: (
      <svg viewBox="0 0 24 24" className="h-4 w-4" fill="none" stroke="currentColor" strokeWidth={2}>
        <path strokeLinecap="round" strokeLinejoin="round" d="M9.813 15.904L9 18.75l-.813-2.846a4.5 4.5 0 00-3.09-3.09L2.25 12l2.846-.813a4.5 4.5 0 003.09-3.09L9 5.25l.813 2.846a4.5 4.5 0 003.09 3.09L15.75 12l-2.846.813a4.5 4.5 0 00-3.09 3.09zM18.259 8.715L18 9.75l-.259-1.035a3.375 3.375 0 00-2.455-2.456L14.25 6l1.036-.259a3.375 3.375 0 002.455-2.456L18 2.25l.259 1.035a3.375 3.375 0 002.456 2.456L21.75 6l-1.035.259a3.375 3.375 0 00-2.456 2.456z" />
      </svg>
    ),
  },
];

const ADMIN_TAB: { id: Tab; label: string; icon: React.ReactNode } = {
  id: "admin",
  label: "Admin",
  icon: (
    <svg viewBox="0 0 24 24" className="h-4 w-4" fill="none" stroke="currentColor" strokeWidth={2}>
      <path strokeLinecap="round" strokeLinejoin="round" d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
      <path strokeLinecap="round" strokeLinejoin="round" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
    </svg>
  ),
};

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

function formatDate(iso: string) {
  return new Date(iso).toLocaleDateString("es-VE", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  });
}

function scoreLabel(home: number | null, away: number | null) {
  if (home === null || away === null) return "—";
  return `${home} - ${away}`;
}

function statusBadge(status: string) {
  if (status === "finished") {
    return (
      <span className="rounded bg-green-500/15 px-2 py-0.5 text-xs font-medium text-green-400">
        Finalizado
      </span>
    );
  }
  if (status === "live") {
    return (
      <span className="inline-flex items-center gap-1.5 rounded-full bg-orange-500/15 px-2.5 py-0.5 text-xs font-semibold text-orange-400">
        <span className="h-1.5 w-1.5 animate-pulse rounded-full bg-orange-400" />
        En vivo
      </span>
    );
  }
  if (status === "scheduled") {
    return (
      <span className="rounded bg-white/[.06] px-2 py-0.5 text-xs font-medium text-slate-500">
        Programado
      </span>
    );
  }
  return (
    <span className="rounded bg-red-500/15 px-2 py-0.5 text-xs font-medium text-red-400">
      Cancelado
    </span>
  );
}

// ---------------------------------------------------------------------------
// Match Card (for matches list in dark style)
// ---------------------------------------------------------------------------

function MatchCard({
  match,
  selected,
  onSelect,
}: {
  match: MatchReadDetail;
  selected: boolean;
  onSelect: () => void;
}) {
  const homeWon =
    match.home_score !== null &&
    match.away_score !== null &&
    match.home_score > match.away_score;
  const awayWon =
    match.home_score !== null &&
    match.away_score !== null &&
    match.away_score > match.home_score;

  return (
    <div
      className={`cursor-pointer rounded-xl border transition-all ${
        selected
          ? "border-amber-500/30 bg-amber-500/5 shadow-[0_0_20px_rgba(245,158,11,.08)]"
          : "border-white/[.06] bg-[#162130] hover:bg-white/[.03] hover:border-white/[.1]"
      }`}
      onClick={onSelect}
    >
      <div className="flex items-center px-4 py-4">
        {/* Home team */}
        <div className="flex flex-1 items-center justify-end gap-3">
          <span className={`text-sm font-bold ${homeWon ? "text-slate-100" : "text-slate-400"}`}>
            {match.home_team.abbreviation}
          </span>
          <span className="hidden text-xs text-slate-600 sm:block">
            {match.home_team.name}
          </span>
        </div>

        {/* Score / Status */}
        <div className="mx-4 flex min-w-[90px] flex-col items-center">
          {match.status === "finished" && match.home_score !== null ? (
            <div className="flex items-center gap-2">
              <span className={`text-xl font-black tabular-nums ${homeWon ? "text-slate-100" : "text-slate-500"}`}>
                {match.home_score}
              </span>
              <span className="text-sm font-medium text-slate-600">-</span>
              <span className={`text-xl font-black tabular-nums ${awayWon ? "text-slate-100" : "text-slate-500"}`}>
                {match.away_score}
              </span>
            </div>
          ) : (
            <div>{statusBadge(match.status)}</div>
          )}
          <span className="mt-1 text-xs text-slate-600">{formatDate(match.played_at)}</span>
        </div>

        {/* Away team */}
        <div className="flex flex-1 items-center gap-3">
          <span className="hidden text-xs text-slate-600 sm:block">
            {match.away_team.name}
          </span>
          <span className={`text-sm font-bold ${awayWon ? "text-slate-100" : "text-slate-400"}`}>
            {match.away_team.abbreviation}
          </span>
        </div>

        {/* Action */}
        <button
          onClick={(e) => { e.stopPropagation(); onSelect(); }}
          className={`ml-4 rounded-lg px-3 py-1.5 text-xs font-medium transition ${
            selected
              ? "bg-amber-500/20 text-amber-400"
              : "bg-white/[.04] text-slate-500 hover:text-slate-300"
          }`}
        >
          {selected ? "Cerrar" : "Ver →"}
        </button>
      </div>
    </div>
  );
}

// ---------------------------------------------------------------------------
// Overview tab
// ---------------------------------------------------------------------------

function OverviewTab() {
  const summary = useFetch<DashboardSummary>("/dashboard/summary");
  const teamStats = useFetch<TeamMatchAnalytics[]>(
    `/matches/${SEED_MATCH_ID}/team-stats/analytics`
  );
  const playerStats = useFetch<PlayerMatchAnalytics[]>(
    `/matches/${SEED_MATCH_ID}/player-stats/analytics`
  );

  const s = summary.data;

  const teamCategories = teamStats.data?.map((t) => t.team.abbreviation) ?? [];
  const teamChartSeries = [
    { name: "Puntos",      data: teamStats.data?.map((t) => t.points)    ?? [], color: "#f59e0b" },
    { name: "Rebotes",     data: teamStats.data?.map((t) => t.rebounds)  ?? [], color: "#3b82f6" },
    { name: "Asistencias", data: teamStats.data?.map((t) => t.assists)   ?? [], color: "#22c55e" },
  ];

  const sortedPlayers = [...(playerStats.data ?? [])].sort((a, b) => b.points - a.points);
  const playerCategories = sortedPlayers.map(
    (p) => `${p.player.first_name[0]}. ${p.player.last_name}`
  );
  const playerChartSeries = [
    { name: "Puntos", data: sortedPlayers.map((p) => p.points), color: "#8b5cf6" },
  ];

  return (
    <div className="space-y-6">
      {/* KPI cards */}
      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        <StatCard label="Equipos"      value={s?.teams ?? "—"}            sublabel="registrados"       accent="blue"   />
        <StatCard label="Jugadores"    value={s?.players ?? "—"}          sublabel="en plantilla"      accent="green"  />
        <StatCard label="Partidos"     value={s?.matches ?? "—"}          sublabel="disputados"        accent="amber"  />
        <StatCard label="Análisis IA"  value={s?.analysis_reports ?? "—"} sublabel="reportes generados" accent="purple" />
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <div className="rounded-xl border border-white/[.06] bg-[#162130] p-5">
          {teamStats.loading ? (
            <div className="h-64 animate-pulse rounded-lg bg-white/[.04]" />
          ) : teamStats.error ? (
            <p className="py-8 text-center text-sm text-red-400">
              No se pudieron cargar estadísticas de equipo.
            </p>
          ) : (
            <BarChart
              title="Comparativa de equipos — TRO vs GAI"
              categories={teamCategories}
              series={teamChartSeries}
              height={260}
            />
          )}
        </div>

        <div className="rounded-xl border border-white/[.06] bg-[#162130] p-5">
          {playerStats.loading ? (
            <div className="h-64 animate-pulse rounded-lg bg-white/[.04]" />
          ) : playerStats.error ? (
            <p className="py-8 text-center text-sm text-red-400">
              No se pudieron cargar estadísticas de jugadores.
            </p>
          ) : (
            <BarChart
              title="Puntos por jugador"
              categories={playerCategories}
              series={playerChartSeries}
              height={260}
              horizontal
            />
          )}
        </div>
      </div>

      {/* Efficiency chart */}
      {!playerStats.loading && !playerStats.error && playerStats.data && (
        <div className="rounded-xl border border-white/[.06] bg-[#162130] p-5">
          <BarChart
            title="Eficiencia simple por jugador"
            categories={playerCategories}
            series={[
              {
                name: "Eficiencia",
                data: sortedPlayers.map((p) => p.simple_efficiency),
                color: "#22c55e",
              },
            ]}
            height={240}
            horizontal
          />
        </div>
      )}
    </div>
  );
}

// ---------------------------------------------------------------------------
// Trend & comparison panels
// ---------------------------------------------------------------------------

function MatchComparisonPanel({ matchId }: { matchId: string }) {
  const { data, loading, error } = useFetch<MatchComparisonResponse>(
    `/matches/${matchId}/comparison`
  );

  if (loading) return <div className="mt-4 h-48 animate-pulse rounded-xl bg-white/[.04]" />;
  if (error || !data) return null;

  const pct = (v: number) => `${v.toFixed(1)}%`;
  const dec = (v: number) => v.toFixed(2);

  const rows = [
    { label: "Puntos",      ...data.points },
    { label: "Rebotes",     ...data.rebounds },
    { label: "Asistencias", ...data.assists },
    { label: "Robos",       ...data.steals },
    { label: "Pérdidas",    ...data.turnovers },
    { label: "FG%",         ...data.field_goal_percentage,   format: pct },
    { label: "3P%",         ...data.three_point_percentage,  format: pct },
    { label: "TL%",         ...data.free_throw_percentage,   format: pct },
    { label: "AST/TOV",     ...data.assist_to_turnover_ratio, format: dec },
  ];

  return (
    <div className="mt-4">
      <p className="mb-3 section-title">Comparativa estadística</p>
      <ComparisonTable
        homeTeam={data.home_team.abbreviation}
        awayTeam={data.away_team.abbreviation}
        homeScore={data.home_score}
        awayScore={data.away_score}
        rows={rows}
      />
    </div>
  );
}

function PlayerTrendsPanel({ playerId }: { playerId: string }) {
  const { data, loading, error } = useFetch<PlayerTrendsResponse>(
    `/players/${playerId}/trends`
  );

  if (loading) return <div className="mt-4 h-40 animate-pulse rounded-xl bg-white/[.04]" />;
  if (error || !data) return null;

  const gamesLabel = `Prom. ${data.games_analyzed}P`;

  return (
    <div className="mt-4 rounded-xl border border-white/[.06] bg-[#162130] p-5 space-y-4">
      <p className="text-sm font-semibold text-slate-200">
        Tendencias
        <span className="ml-2 text-xs text-slate-600 font-normal">
          ({data.games_analyzed} {data.games_analyzed === 1 ? "partido" : "partidos"})
        </span>
      </p>

      <table className="w-full">
        <thead><TrendTableHeader gamesLabel={gamesLabel} /></thead>
        <tbody>
          <TrendRow label="Puntos"     {...data.points} />
          <TrendRow label="Rebotes"    {...data.rebounds} />
          <TrendRow label="Asistencias" {...data.assists} />
          <TrendRow label="Eficiencia" {...data.simple_efficiency} />
        </tbody>
      </table>

      {data.recent_games.length > 0 && (
        <div>
          <p className="mb-2 section-title">Partidos recientes</p>
          <div className="overflow-x-auto rounded-xl border border-white/[.06]">
            <table className="w-full text-xs">
              <thead>
                <tr className="border-b border-white/[.06] bg-[#1c2a3a]">
                  {["Rival", "PTS", "REB", "AST", "EFF"].map((h) => (
                    <th key={h} className={`px-3 py-2 text-xs font-semibold uppercase tracking-wider text-slate-600 ${h === "Rival" ? "text-left" : "text-right"}`}>{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-white/[.04] bg-[#162130]">
                {data.recent_games.map((g) => (
                  <tr key={g.match_id} className="hover:bg-white/[.02]">
                    <td className="px-3 py-2 text-slate-400">{g.opponent.abbreviation}</td>
                    <td className="px-3 py-2 text-right font-bold text-slate-100">{g.points}</td>
                    <td className="px-3 py-2 text-right text-slate-400">{g.rebounds}</td>
                    <td className="px-3 py-2 text-right text-slate-400">{g.assists}</td>
                    <td className="px-3 py-2 text-right text-slate-500">{g.simple_efficiency.toFixed(1)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}

function TeamTrendsPanel({ teamId }: { teamId: string }) {
  const { data, loading, error } = useFetch<TeamTrendsResponse>(
    `/teams/${teamId}/trends`
  );

  if (loading) return <div className="mt-4 h-40 animate-pulse rounded-xl bg-white/[.04]" />;
  if (error || !data) return null;

  const gamesLabel = `Prom. ${data.games_analyzed}P`;

  return (
    <div className="mt-4 rounded-xl border border-white/[.06] bg-[#162130] p-5 space-y-4">
      <p className="text-sm font-semibold text-slate-200">
        Tendencias
        <span className="ml-2 text-xs text-slate-600 font-normal">
          ({data.games_analyzed} {data.games_analyzed === 1 ? "partido" : "partidos"})
        </span>
      </p>

      <table className="w-full">
        <thead><TrendTableHeader gamesLabel={gamesLabel} /></thead>
        <tbody>
          <TrendRow label="Puntos"     {...data.points} />
          <TrendRow label="Rebotes"    {...data.rebounds} />
          <TrendRow label="Asistencias" {...data.assists} />
          <TrendRow label="AST/TOV"    {...data.assist_to_turnover_ratio} format={(v) => v.toFixed(2)} />
        </tbody>
      </table>

      {data.recent_games.length > 0 && (
        <div>
          <p className="mb-2 section-title">Partidos recientes</p>
          <div className="overflow-x-auto rounded-xl border border-white/[.06]">
            <table className="w-full text-xs">
              <thead>
                <tr className="border-b border-white/[.06] bg-[#1c2a3a]">
                  {["Rival", "Res.", "Marcador", "PTS", "REB", "AST"].map((h) => (
                    <th key={h} className={`px-3 py-2 text-xs font-semibold uppercase tracking-wider text-slate-600 ${h === "Rival" || h === "Res." ? "text-left" : "text-right"}`}>{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-white/[.04] bg-[#162130]">
                {data.recent_games.map((g) => (
                  <tr key={g.match_id} className="hover:bg-white/[.02]">
                    <td className="px-3 py-2 text-slate-400">
                      {g.is_home ? "vs" : "@"} {g.opponent.abbreviation}
                    </td>
                    <td className="px-3 py-2">
                      {g.result && (
                        <span className={`font-bold ${g.result === "W" ? "text-green-400" : "text-red-400"}`}>
                          {g.result}
                        </span>
                      )}
                    </td>
                    <td className="px-3 py-2 text-right font-mono text-slate-400">
                      {g.team_score ?? "—"} - {g.opponent_score ?? "—"}
                    </td>
                    <td className="px-3 py-2 text-right font-bold text-slate-100">{g.points}</td>
                    <td className="px-3 py-2 text-right text-slate-400">{g.rebounds}</td>
                    <td className="px-3 py-2 text-right text-slate-400">{g.assists}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}

// ---------------------------------------------------------------------------
// Matches tab
// ---------------------------------------------------------------------------

function MatchesTab() {
  const { data, loading, error } = useFetch<MatchReadDetail[]>("/matches");
  const [selectedId, setSelectedId] = useState<string | null>(null);

  const selected = data?.find((m) => m.id === selectedId) ?? null;

  if (loading) return <LoadingRows />;
  if (error) return <ErrorMessage message={error} />;

  return (
    <div className="space-y-3">
      {(data ?? []).map((match) => (
        <div key={match.id}>
          <MatchCard
            match={match}
            selected={selectedId === match.id}
            onSelect={() => setSelectedId(selectedId === match.id ? null : match.id)}
          />
          {selectedId === match.id && (
            <div className="mt-1 pl-2">
              <MatchComparisonPanel matchId={match.id} />
              <AnalysisPanel
                entityType="match"
                entityId={match.id}
                entityLabel={`${match.home_team.abbreviation} vs ${match.away_team.abbreviation}`}
              />
            </div>
          )}
        </div>
      ))}
    </div>
  );
}

// ---------------------------------------------------------------------------
// Players tab
// ---------------------------------------------------------------------------

const POSITION_LABEL: Record<string, string> = {
  PG: "Base", SG: "Escolta", SF: "Alero", PF: "Ala-Pívot", C: "Pívot",
};

const POSITION_COLOR: Record<string, string> = {
  PG: "bg-blue-500/15 text-blue-400",
  SG: "bg-purple-500/15 text-purple-400",
  SF: "bg-green-500/15 text-green-400",
  PF: "bg-amber-500/15 text-amber-400",
  C:  "bg-red-500/15 text-red-400",
};

function PlayersTab() {
  const players = useFetch<PlayerRead[]>("/players");
  const teams = useFetch<TeamRead[]>("/teams");
  const [selectedId, setSelectedId] = useState<string | null>(null);

  const teamMap = Object.fromEntries((teams.data ?? []).map((t) => [t.id, t]));
  const selected = players.data?.find((p) => p.id === selectedId) ?? null;

  const columns = [
    {
      header: "Jugador",
      cell: (p: PlayerRead) => (
        <span className="font-semibold text-slate-200">
          {p.first_name} {p.last_name}
        </span>
      ),
    },
    {
      header: "#",
      cell: (p: PlayerRead) => (
        <span className="font-mono font-bold text-amber-400">{p.jersey_number ?? "—"}</span>
      ),
      width: "50px",
    },
    {
      header: "Posición",
      cell: (p: PlayerRead) => (
        <span className={`rounded px-2 py-0.5 text-xs font-medium ${POSITION_COLOR[p.position] ?? "bg-white/10 text-slate-400"}`}>
          {POSITION_LABEL[p.position] ?? p.position}
        </span>
      ),
      width: "120px",
    },
    {
      header: "Equipo",
      cell: (p: PlayerRead) =>
        p.team_id ? (
          <span className="font-mono text-xs text-slate-400">{teamMap[p.team_id]?.abbreviation ?? "—"}</span>
        ) : "—",
      width: "90px",
    },
    {
      header: "",
      cell: (p: PlayerRead) => (
        <button
          onClick={(e) => {
            e.stopPropagation();
            setSelectedId(selectedId === p.id ? null : p.id);
          }}
          className={`rounded px-2.5 py-1 text-xs font-medium transition ${
            selectedId === p.id
              ? "bg-amber-500/20 text-amber-400"
              : "bg-white/[.04] text-slate-500 hover:text-slate-300"
          }`}
        >
          {selectedId === p.id ? "Cerrar" : "Analizar →"}
        </button>
      ),
      width: "100px",
    },
  ];

  if (players.loading || teams.loading) return <LoadingRows />;
  if (players.error) return <ErrorMessage message={players.error} />;

  return (
    <div>
      <DataTable
        columns={columns}
        rows={players.data ?? []}
        keyFn={(p) => p.id}
        selectedKey={selectedId}
      />
      {selected && (
        <>
          <PlayerTrendsPanel playerId={selected.id} />
          <AnalysisPanel
            entityType="player"
            entityId={selected.id}
            entityLabel={`${selected.first_name} ${selected.last_name}`}
          />
        </>
      )}
    </div>
  );
}

// ---------------------------------------------------------------------------
// Teams tab
// ---------------------------------------------------------------------------

function TeamsTab() {
  const { data, loading, error } = useFetch<TeamRead[]>("/teams");
  const [selectedId, setSelectedId] = useState<string | null>(null);

  const selected = data?.find((t) => t.id === selectedId) ?? null;

  const columns = [
    {
      header: "Equipo",
      cell: (t: TeamRead) => (
        <div>
          <p className="font-semibold text-slate-200">{t.name}</p>
          <p className="text-xs text-slate-500">{t.city}</p>
        </div>
      ),
    },
    {
      header: "Abr.",
      cell: (t: TeamRead) => (
        <span className="rounded bg-white/[.06] px-2 py-0.5 font-mono text-sm font-bold text-slate-300">
          {t.abbreviation}
        </span>
      ),
      width: "80px",
    },
    {
      header: "",
      cell: (t: TeamRead) => (
        <button
          onClick={(e) => {
            e.stopPropagation();
            setSelectedId(selectedId === t.id ? null : t.id);
          }}
          className={`rounded px-2.5 py-1 text-xs font-medium transition ${
            selectedId === t.id
              ? "bg-amber-500/20 text-amber-400"
              : "bg-white/[.04] text-slate-500 hover:text-slate-300"
          }`}
        >
          {selectedId === t.id ? "Cerrar" : "Analizar →"}
        </button>
      ),
      width: "100px",
    },
  ];

  if (loading) return <LoadingRows />;
  if (error) return <ErrorMessage message={error} />;

  return (
    <div>
      <DataTable
        columns={columns}
        rows={data ?? []}
        keyFn={(t) => t.id}
        selectedKey={selectedId}
      />
      {selected && (
        <>
          <TeamTrendsPanel teamId={selected.id} />
          <AnalysisPanel
            entityType="team"
            entityId={selected.id}
            entityLabel={selected.name}
          />
        </>
      )}
    </div>
  );
}

// ---------------------------------------------------------------------------
// AI tab
// ---------------------------------------------------------------------------

function AITab() {
  return (
    <div className="space-y-6">
      <div className="rounded-xl border border-white/[.06] bg-[#162130] p-5">
        <div className="flex items-start gap-4">
          <div className="rounded-xl bg-amber-500/10 p-3 text-amber-400">
            <svg viewBox="0 0 24 24" className="h-6 w-6" fill="none" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M9.813 15.904L9 18.75l-.813-2.846a4.5 4.5 0 00-3.09-3.09L2.25 12l2.846-.813a4.5 4.5 0 003.09-3.09L9 5.25l.813 2.846a4.5 4.5 0 003.09 3.09L15.75 12l-2.846.813a4.5 4.5 0 00-3.09 3.09zM18.259 8.715L18 9.75l-.259-1.035a3.375 3.375 0 00-2.455-2.456L14.25 6l1.036-.259a3.375 3.375 0 002.455-2.456L18 2.25l.259 1.035a3.375 3.375 0 002.456 2.456L21.75 6l-1.035.259a3.375 3.375 0 00-2.456 2.456z" />
            </svg>
          </div>
          <div>
            <h3 className="font-semibold text-slate-200">Motor de análisis IA</h3>
            <p className="mt-1 text-sm text-slate-500">
              Genera análisis inteligentes para partidos, jugadores y equipos. Accede también desde las pestañas correspondientes usando "Analizar →".
            </p>
          </div>
        </div>
      </div>

      <div>
        <p className="mb-3 section-title">Uso del día</p>
        <UsageBar />
      </div>

      <div>
        <p className="mb-3 section-title">Mis análisis recientes</p>
        <MyReportsPanel />
      </div>

      <div>
        <p className="mb-3 section-title">Partido seed — análisis rápido</p>
        <AnalysisPanel
          entityType="match"
          entityId={SEED_MATCH_ID}
          entityLabel="TRO vs GAI — SuperLiga 2024-25"
        />
      </div>
    </div>
  );
}

// ---------------------------------------------------------------------------
// Shared loading / error
// ---------------------------------------------------------------------------

function LoadingRows() {
  return (
    <div className="space-y-2">
      {[1, 2, 3, 4].map((i) => (
        <div key={i} className="h-14 animate-pulse rounded-xl bg-white/[.04]" />
      ))}
    </div>
  );
}

function ErrorMessage({ message }: { message: string }) {
  return (
    <div className="rounded-xl border border-red-500/20 bg-red-500/10 px-5 py-4 text-sm text-red-400">
      <strong>Error:</strong> {message}
    </div>
  );
}

// ---------------------------------------------------------------------------
// Sidebar
// ---------------------------------------------------------------------------

function Sidebar({
  tabs,
  activeTab,
  onTab,
  user,
  onLogout,
}: {
  tabs: { id: Tab; label: string; icon: React.ReactNode }[];
  activeTab: Tab;
  onTab: (t: Tab) => void;
  user: UserRead | null;
  onLogout: () => void;
}) {
  return (
    <aside className="flex h-full flex-col justify-between">
      {/* Logo */}
      <div>
        <div className="flex items-center gap-2.5 px-5 py-5">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-amber-500 shadow-[0_0_16px_rgba(245,158,11,.3)]">
            <svg viewBox="0 0 24 24" className="h-4 w-4 fill-gray-900" aria-hidden>
              <circle cx="12" cy="12" r="10"/>
              <path d="M7 2.5c2 3 3 6 3 9.5s-1 6.5-3 9.5" stroke="#0f1923" strokeWidth="1.5" fill="none"/>
              <path d="M17 2.5c-2 3-3 6-3 9.5s1 6.5 3 9.5" stroke="#0f1923" strokeWidth="1.5" fill="none"/>
              <path d="M2.5 9h19M2.5 15h19" stroke="#0f1923" strokeWidth="1.5" fill="none"/>
            </svg>
          </div>
          <div>
            <span className="text-sm font-bold tracking-tight text-white">
              Game<span className="text-amber-400">Lytiq</span>
            </span>
            <p className="text-xs text-slate-600">Baloncesto VZ</p>
          </div>
        </div>

        {/* Navigation */}
        <nav className="mt-2 px-2">
          <p className="mb-2 px-3 section-title">Navegación</p>
          <ul className="space-y-0.5">
            {tabs.map((tab) => (
              <li key={tab.id}>
                <button
                  onClick={() => onTab(tab.id)}
                  className={`nav-item flex w-full items-center gap-3 rounded-lg px-3 py-2.5 text-sm transition-all ${
                    activeTab === tab.id
                      ? "nav-item-active font-semibold"
                      : "text-slate-400 hover:bg-white/[.04] hover:text-slate-200"
                  }`}
                >
                  {tab.icon}
                  {tab.label}
                </button>
              </li>
            ))}
          </ul>
        </nav>
      </div>

      {/* User section */}
      <div className="border-t border-white/[.06] p-4">
        {user && (
          <div className="mb-3 flex items-center gap-3">
            <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-white/[.08] text-sm font-bold text-slate-300">
              {user.full_name[0]?.toUpperCase()}
            </div>
            <div className="min-w-0">
              <p className="truncate text-xs font-medium text-slate-300">{user.full_name}</p>
              <div className="mt-0.5">
                <PlanBadge plan={user.plan} />
              </div>
            </div>
          </div>
        )}
        <button
          onClick={onLogout}
          className="flex w-full items-center justify-center gap-2 rounded-lg px-3 py-2 text-xs font-medium transition hover:bg-white/[.06] active:scale-95"
          style={{ border: "1px solid rgba(255,255,255,0.08)", color: "#94a3b8" }}
        >
          <svg viewBox="0 0 24 24" className="h-3.5 w-3.5" fill="none" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" />
          </svg>
          Cerrar sesión
        </button>
      </div>
    </aside>
  );
}

// ---------------------------------------------------------------------------
// Page shell
// ---------------------------------------------------------------------------

export default function HomePage() {
  const [authed, setAuthed] = useState(false);
  const [user, setUser] = useState<UserRead | null>(null);
  const [activeTab, setActiveTab] = useState<Tab>("overview");
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const tabs = user?.role === "admin" ? [...BASE_TABS, ADMIN_TAB] : BASE_TABS;

  useEffect(() => {
    if (isAuthenticated()) setAuthed(true);
  }, []);

  useEffect(() => {
    const handler = () => { setAuthed(false); setUser(null); };
    window.addEventListener("gamelytiq:unauthorized", handler);
    return () => window.removeEventListener("gamelytiq:unauthorized", handler);
  }, []);

  function handleLogin(u: UserRead) {
    setUser(u);
    setAuthed(true);
  }

  function handleLogout() {
    clearToken();
    setAuthed(false);
    setUser(null);
  }

  const activeTabData = tabs.find((t) => t.id === activeTab);

  if (!authed) {
    return <LoginForm onLogin={handleLogin} />;
  }

  return (
    <div className="flex min-h-screen" style={{ background: "#0f1923" }}>
      {/* ─── Sidebar (desktop) ─── */}
      <aside className="hidden w-56 shrink-0 border-r border-white/[.06] lg:block">
        <div className="sticky top-0 h-screen overflow-y-auto">
          <Sidebar
            tabs={tabs}
            activeTab={activeTab}
            onTab={(t) => setActiveTab(t)}
            user={user}
            onLogout={handleLogout}
          />
        </div>
      </aside>

      {/* ─── Mobile sidebar overlay ─── */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 z-40 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        >
          <div className="absolute inset-0 bg-black/60 backdrop-blur-sm" />
          <aside
            className="absolute left-0 top-0 h-full w-64 border-r border-white/[.06] bg-[#0f1923]"
            onClick={(e) => e.stopPropagation()}
          >
            <Sidebar
              tabs={tabs}
              activeTab={activeTab}
              onTab={(t) => { setActiveTab(t); setSidebarOpen(false); }}
              user={user}
              onLogout={handleLogout}
            />
          </aside>
        </div>
      )}

      {/* ─── Main content ─── */}
      <div className="flex min-w-0 flex-1 flex-col">
        {/* Top bar */}
        <header className="sticky top-0 z-30 border-b border-white/[.06] bg-[#0f1923]/90 backdrop-blur-md px-5 py-3">
          <div className="flex items-center gap-4">
            {/* Mobile menu toggle */}
            <button
              className="rounded-lg bg-white/[.06] p-2 text-slate-400 hover:text-slate-200 lg:hidden"
              onClick={() => setSidebarOpen(true)}
            >
              <svg viewBox="0 0 24 24" className="h-4 w-4" fill="none" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M4 6h16M4 12h16M4 18h16" />
              </svg>
            </button>

            {/* Page title */}
            <div className="flex items-center gap-2">
              <span className="text-slate-600">{activeTabData?.icon}</span>
              <h2 className="text-sm font-semibold text-slate-200">
                {activeTabData?.label}
              </h2>
            </div>

            <div className="ml-auto flex items-center gap-3">
              {/* Live indicator */}
              <div className="hidden items-center gap-1.5 rounded-full bg-white/[.04] px-3 py-1.5 sm:flex">
                <span className="h-1.5 w-1.5 rounded-full bg-green-400 animate-pulse" />
                <span className="text-xs text-slate-500">SuperLiga 2024-25</span>
              </div>

              {/* Beta badge */}
              <span className="rounded-full bg-amber-500/15 px-2.5 py-0.5 text-xs font-semibold text-amber-400 ring-1 ring-amber-500/30">
                Beta
              </span>
            </div>
          </div>
        </header>

        {/* Page content */}
        <main className="flex-1 px-5 py-6 md:px-8">
          <div className="mx-auto max-w-5xl">
            {activeTab === "overview" && <OverviewTab />}
            {activeTab === "matches"  && <MatchesTab />}
            {activeTab === "players"  && <PlayersTab />}
            {activeTab === "teams"    && <TeamsTab />}
            {activeTab === "ai"       && <AITab />}
            {activeTab === "admin" && user?.role === "admin" && (
              <AdminPanel currentUserId={user.id} />
            )}
          </div>
        </main>
      </div>
    </div>
  );
}
