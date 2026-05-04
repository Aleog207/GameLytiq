"use client";

import { useState } from "react";
import type { AnalysisReport } from "@/types";

interface Props {
  reports: AnalysisReport[];
  loading: boolean;
  error: string | null;
}

function formatDate(iso: string): string {
  return new Date(iso).toLocaleString("es-VE", {
    day: "2-digit",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

function firstLine(text: string): string {
  const line = text.split("\n").find((l) => l.trim().length > 0) ?? "";
  return line.length > 90 ? line.slice(0, 90) + "…" : line;
}

export function AnalysisHistory({ reports, loading, error }: Props) {
  const [expandedId, setExpandedId] = useState<string | null>(null);

  if (loading) {
    return (
      <div className="flex items-center gap-2 py-4 text-xs text-slate-500">
        <span className="inline-block h-3 w-3 animate-spin rounded-full border-2 border-slate-700 border-t-slate-400" />
        Cargando historial…
      </div>
    );
  }

  if (error) {
    return (
      <div className="rounded-lg border border-red-500/20 bg-red-500/10 px-4 py-3 text-xs text-red-400">
        No se pudo cargar el historial: {error}
      </div>
    );
  }

  if (reports.length === 0) {
    return (
      <p className="py-4 text-xs italic text-slate-600">
        Sin análisis guardados aún.
      </p>
    );
  }

  return (
    <ul className="divide-y divide-white/[.04]">
      {reports.map((report) => {
        const isOpen = expandedId === report.id;
        return (
          <li key={report.id}>
            <button
              onClick={() => setExpandedId(isOpen ? null : report.id)}
              className="w-full rounded-lg px-2 py-3 text-left transition hover:bg-white/[.03]"
            >
              <div className="flex items-start justify-between gap-3">
                <div className="min-w-0">
                  <p className="mb-0.5 text-xs text-slate-600">
                    {formatDate(report.created_at)}
                  </p>
                  <p className="truncate text-xs text-slate-300">
                    {firstLine(report.analysis_text)}
                  </p>
                </div>
                <div className="flex shrink-0 items-center gap-2">
                  <span className="rounded bg-white/[.06] px-2 py-0.5 font-mono text-xs text-slate-500">
                    {report.agent_name}
                  </span>
                  <span className="text-xs text-slate-600">
                    {isOpen ? "▲" : "▼"}
                  </span>
                </div>
              </div>
            </button>

            {isOpen && (
              <div className="mb-3 rounded-lg border border-white/[.04] bg-white/[.02] px-4 py-4 text-xs leading-relaxed text-slate-300 whitespace-pre-wrap">
                {report.analysis_text}
              </div>
            )}
          </li>
        );
      })}
    </ul>
  );
}
