"use client";

import { useState } from "react";
import { api } from "@/lib/api";
import { useAnalysisHistory } from "@/hooks/useAnalysisHistory";
import { AnalysisHistory } from "@/components/ui/AnalysisHistory";
import type { AnalysisReport } from "@/types";

interface Props {
  entityType: "match" | "player" | "team";
  entityId: string;
  entityLabel?: string;
}

export function AnalysisPanel({ entityType, entityId, entityLabel }: Props) {
  const path = `/analysis/${entityType}/${entityId}`;
  const history = useAnalysisHistory(path);
  const [newReport, setNewReport] = useState<AnalysisReport | null>(null);
  const [generating, setGenerating] = useState(false);
  const [genError, setGenError] = useState<string | null>(null);

  async function handleGenerate() {
    setGenerating(true);
    setGenError(null);
    setNewReport(null);
    try {
      const result = await api.post<AnalysisReport>(path, {});
      setNewReport(result);
      history.reload();
    } catch (err) {
      setGenError(err instanceof Error ? err.message : "Error desconocido");
    } finally {
      setGenerating(false);
    }
  }

  return (
    <div
      className="mt-4 rounded-xl p-5 space-y-4"
      style={{ background: "#162130", border: "1px solid rgba(255,255,255,0.06)" }}
    >
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm font-semibold" style={{ color: "#e2e8f0" }}>
            Análisis IA
          </p>
          {entityLabel && (
            <p className="mt-0.5 text-xs" style={{ color: "#64748b" }}>— {entityLabel}</p>
          )}
        </div>
        <button
          onClick={handleGenerate}
          disabled={generating}
          className="flex items-center gap-1.5 rounded-lg px-3 py-2 text-xs font-semibold transition disabled:opacity-50 active:scale-95"
          style={{ background: "#f59e0b", color: "#111827" }}
          onMouseEnter={(e) => !generating && (e.currentTarget.style.background = "#fbbf24")}
          onMouseLeave={(e) => !generating && (e.currentTarget.style.background = "#f59e0b")}
        >
          {generating ? "Generando…" : "✦ Generar análisis"}
        </button>
      </div>

      {/* Error */}
      {genError && (
        <div
          className="rounded-lg px-4 py-3 text-xs"
          style={{ background: "rgba(239,68,68,0.1)", border: "1px solid rgba(239,68,68,0.2)", color: "#f87171" }}
        >
          <strong>Error:</strong> {genError}
        </div>
      )}

      {/* New report */}
      {newReport && (
        <div
          className="rounded-xl p-4"
          style={{ background: "rgba(245,158,11,0.06)", border: "1px solid rgba(245,158,11,0.2)" }}
        >
          <div className="mb-2 flex items-center gap-2">
            <span className="inline-block h-1.5 w-1.5 rounded-full" style={{ background: "#f59e0b" }} />
            <span className="text-xs font-semibold uppercase tracking-wide" style={{ color: "#f59e0b" }}>Nuevo análisis</span>
          </div>
          <p className="text-xs leading-relaxed whitespace-pre-wrap" style={{ color: "#cbd5e1" }}>
            {newReport.analysis_text}
          </p>
        </div>
      )}

      {/* History */}
      <div>
        <p className="mb-2 section-title">Historial</p>
        <AnalysisHistory
          reports={history.reports}
          loading={history.loading}
          error={history.error}
        />
      </div>
    </div>
  );
}
