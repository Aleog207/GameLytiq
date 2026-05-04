"use client";

import { useState } from "react";
import { useFetch } from "@/hooks/useFetch";
import type { AnalysisReport } from "@/types";

const TYPE_LABELS: Record<string, string> = {
  match: "Partido",
  player: "Jugador",
  team: "Equipo",
};

const TYPE_COLORS: Record<string, string> = {
  match:  "bg-blue-500/15 text-blue-400",
  player: "bg-purple-500/15 text-purple-400",
  team:   "bg-green-500/15 text-green-400",
};

function formatDate(iso: string) {
  return new Date(iso).toLocaleDateString("es-VE", {
    day: "2-digit",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

function firstParagraph(text: string): string {
  const lines = text.split("\n").filter((l) => l.trim() && !l.startsWith("#"));
  return lines[0]?.trim() ?? text.slice(0, 120);
}

export function MyReportsPanel() {
  const { data, loading, error } = useFetch<AnalysisReport[]>(
    "/analysis/my-reports?limit=10"
  );
  const [expandedId, setExpandedId] = useState<string | null>(null);

  if (loading) {
    return (
      <div className="space-y-2">
        {[1, 2, 3].map((i) => (
          <div key={i} className="h-16 animate-pulse rounded-xl bg-white/[.04]" />
        ))}
      </div>
    );
  }

  if (error) {
    return (
      <div className="rounded-lg border border-red-500/20 bg-red-500/10 px-4 py-3 text-sm text-red-400">
        No se pudieron cargar tus análisis: {error}
      </div>
    );
  }

  if (!data || data.length === 0) {
    return (
      <div className="rounded-xl border border-dashed border-white/[.08] py-10 text-center">
        <p className="text-sm text-slate-500">
          Aún no tienes análisis generados.
        </p>
        <p className="mt-1 text-xs text-slate-600">
          Usa los botones "Analizar →" en Partidos, Jugadores o Equipos.
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-2">
      {data.map((report) => {
        const isExpanded = expandedId === report.id;
        return (
          <div
            key={report.id}
            className="overflow-hidden rounded-xl border border-white/[.06] bg-[#162130]"
          >
            <button
              className="flex w-full items-start gap-3 px-4 py-3 text-left transition hover:bg-white/[.03]"
              onClick={() => setExpandedId(isExpanded ? null : report.id)}
            >
              <span
                className={`mt-0.5 shrink-0 rounded px-2 py-0.5 text-xs font-medium ${
                  TYPE_COLORS[report.subject_type] ?? "bg-white/10 text-slate-400"
                }`}
              >
                {TYPE_LABELS[report.subject_type] ?? report.subject_type}
              </span>
              <span className="flex-1 line-clamp-2 text-xs text-slate-300">
                {firstParagraph(report.analysis_text)}
              </span>
              <span className="shrink-0 whitespace-nowrap text-xs text-slate-600">
                {formatDate(report.created_at)}
              </span>
              <span className="ml-1 shrink-0 text-xs text-slate-600">
                {isExpanded ? "▲" : "▼"}
              </span>
            </button>

            {isExpanded && (
              <div className="border-t border-white/[.04] px-4 py-4">
                <pre className="whitespace-pre-wrap font-sans text-xs leading-relaxed text-slate-300">
                  {report.analysis_text}
                </pre>
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
}
