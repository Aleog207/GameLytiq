"use client";

import type { ReactNode } from "react";

export interface Column<T> {
  header: string;
  cell: (row: T) => ReactNode;
  width?: string;
}

interface Props<T extends object> {
  columns: Column<T>[];
  rows: T[];
  keyFn: (row: T) => string;
  selectedKey?: string | null;
  onSelect?: (row: T) => void;
  emptyMessage?: string;
}

export function DataTable<T extends object>({
  columns,
  rows,
  keyFn,
  selectedKey,
  onSelect,
  emptyMessage = "Sin datos disponibles.",
}: Props<T>) {
  if (rows.length === 0) {
    return (
      <p className="py-10 text-center text-sm italic text-slate-500">
        {emptyMessage}
      </p>
    );
  }

  return (
    <div className="overflow-x-auto rounded-xl border border-white/[.06]">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-white/[.06] bg-[#1c2a3a]">
            {columns.map((col) => (
              <th
                key={col.header}
                className="px-4 py-3 text-left text-xs font-semibold uppercase tracking-wider text-slate-500"
                style={{ width: col.width }}
              >
                {col.header}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-white/[.04] bg-[#162130]">
          {rows.map((row) => {
            const key = keyFn(row);
            const isSelected = selectedKey === key;
            return (
              <tr
                key={key}
                onClick={() => onSelect?.(row)}
                className={`transition-colors ${
                  onSelect ? "cursor-pointer" : ""
                } ${
                  isSelected
                    ? "bg-amber-500/10 border-l-2 border-l-amber-500"
                    : "hover:bg-white/[.03]"
                }`}
              >
                {columns.map((col) => (
                  <td key={col.header} className="px-4 py-3.5 text-slate-300">
                    {col.cell(row)}
                  </td>
                ))}
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
