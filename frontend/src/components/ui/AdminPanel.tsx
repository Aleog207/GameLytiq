"use client";

import { useState } from "react";
import { useFetch } from "@/hooks/useFetch";
import { StatCard } from "@/components/ui/StatCard";
import { api } from "@/lib/api";
import type { AdminStats, UserRead } from "@/types";

function formatDate(iso: string) {
  return new Date(iso).toLocaleDateString("es-VE", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  });
}

function RoleBadge({ role }: { role: string }) {
  return (
    <span
      className={`rounded px-2 py-0.5 text-xs font-medium ${
        role === "admin"
          ? "bg-amber-500/15 text-amber-400"
          : "bg-white/[.06] text-slate-400"
      }`}
    >
      {role}
    </span>
  );
}

function StatusBadge({ active }: { active: boolean }) {
  return (
    <span
      className={`rounded px-2 py-0.5 text-xs font-medium ${
        active
          ? "bg-green-500/15 text-green-400"
          : "bg-red-500/15 text-red-400"
      }`}
    >
      {active ? "Activo" : "Inactivo"}
    </span>
  );
}

function UsersTable({ currentUserId }: { currentUserId: string }) {
  const { data, loading, error, reload } = useFetch<UserRead[]>("/admin/users");
  const [actionError, setActionError] = useState<string | null>(null);

  async function toggleActive(user: UserRead) {
    setActionError(null);
    const action = user.is_active ? "deactivate" : "activate";
    try {
      await api.patch(`/admin/users/${user.id}/${action}`, {});
      reload();
    } catch (err) {
      setActionError(err instanceof Error ? err.message : "Error al actualizar usuario");
    }
  }

  if (loading) {
    return (
      <div className="space-y-2">
        {[1, 2, 3].map((i) => (
          <div key={i} className="h-12 animate-pulse rounded-lg bg-white/[.04]" />
        ))}
      </div>
    );
  }

  if (error) {
    return (
      <div className="rounded-lg border border-red-500/20 bg-red-500/10 px-4 py-3 text-sm text-red-400">
        {error}
      </div>
    );
  }

  return (
    <div className="space-y-3">
      {actionError && (
        <div className="rounded-lg border border-red-500/20 bg-red-500/10 px-4 py-3 text-sm text-red-400">
          {actionError}
        </div>
      )}
      <div className="overflow-x-auto rounded-xl border border-white/[.06]">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-white/[.06] bg-[#1c2a3a]">
              {["Usuario", "Rol", "Estado", "Registro", "Acción"].map((h) => (
                <th
                  key={h}
                  className="px-4 py-3 text-left text-xs font-semibold uppercase tracking-wider text-slate-500"
                >
                  {h}
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-white/[.04] bg-[#162130]">
            {(data ?? []).map((u) => (
              <tr key={u.id} className="transition hover:bg-white/[.02]">
                <td className="px-4 py-3">
                  <p className="font-medium text-slate-200">{u.full_name}</p>
                  <p className="text-xs text-slate-500">{u.email}</p>
                </td>
                <td className="px-4 py-3">
                  <RoleBadge role={u.role} />
                </td>
                <td className="px-4 py-3">
                  <StatusBadge active={u.is_active} />
                </td>
                <td className="px-4 py-3 text-sm text-slate-500">
                  {formatDate(u.created_at)}
                </td>
                <td className="px-4 py-3">
                  {u.id !== currentUserId ? (
                    <button
                      onClick={() => toggleActive(u)}
                      className={`rounded px-2.5 py-1 text-xs font-medium transition ${
                        u.is_active
                          ? "border border-red-500/30 text-red-400 hover:bg-red-500/10"
                          : "border border-green-500/30 text-green-400 hover:bg-green-500/10"
                      }`}
                    >
                      {u.is_active ? "Desactivar" : "Activar"}
                    </button>
                  ) : (
                    <span className="text-xs text-slate-700">—</span>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export function AdminPanel({ currentUserId }: { currentUserId: string }) {
  const stats = useFetch<AdminStats>("/admin/stats");
  const s = stats.data;

  return (
    <div className="space-y-8">
      <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
        <StatCard label="Usuarios totales"  value={s?.total_users ?? "—"}   accent="blue" />
        <StatCard label="Usuarios activos"  value={s?.active_users ?? "—"}  accent="green" />
        <StatCard label="Análisis totales"  value={s?.total_reports ?? "—"} accent="purple" />
        <StatCard label="Análisis hoy"      value={s?.reports_today ?? "—"} accent="amber" sublabel="generados hoy" />
      </div>

      <div>
        <h3 className="mb-4 section-title">Usuarios registrados</h3>
        <UsersTable currentUserId={currentUserId} />
      </div>
    </div>
  );
}
