"use client";

import { useEffect, useState } from "react";
import ReactECharts from "echarts-for-react";

interface Series {
  name: string;
  data: number[];
  color?: string;
}

interface Props {
  title: string;
  categories: string[];
  series: Series[];
  height?: number;
  horizontal?: boolean;
}

export function BarChart({
  title,
  categories,
  series,
  height = 280,
  horizontal = false,
}: Props) {
  const [mounted, setMounted] = useState(false);
  useEffect(() => setMounted(true), []);

  if (!mounted) {
    return (
      <div
        className="animate-pulse rounded-lg bg-white/[.04]"
        style={{ height }}
      />
    );
  }

  const option = {
    backgroundColor: "transparent",
    title: {
      text: title,
      textStyle: { fontSize: 12, fontWeight: 600, color: "#94a3b8" },
      top: 4,
      left: 4,
    },
    tooltip: {
      trigger: "axis",
      backgroundColor: "#1c2a3a",
      borderColor: "rgba(255,255,255,.08)",
      textStyle: { color: "#e2e8f0", fontSize: 12 },
    },
    legend: {
      show: series.length > 1,
      bottom: 0,
      textStyle: { fontSize: 11, color: "#64748b" },
    },
    grid: {
      top: 44,
      bottom: series.length > 1 ? 36 : 12,
      left: horizontal ? 80 : 44,
      right: horizontal ? 44 : 12,
    },
    [horizontal ? "yAxis" : "xAxis"]: {
      type: "category",
      data: categories,
      axisLabel: { fontSize: 11, color: "#64748b" },
      axisTick: { show: false },
      axisLine: { lineStyle: { color: "rgba(255,255,255,.06)" } },
    },
    [horizontal ? "xAxis" : "yAxis"]: {
      type: "value",
      axisLabel: { fontSize: 11, color: "#64748b" },
      splitLine: { lineStyle: { color: "rgba(255,255,255,.04)", type: "dashed" } },
    },
    series: series.map((s) => ({
      name: s.name,
      type: "bar",
      data: s.data,
      barMaxWidth: 48,
      itemStyle: {
        color: s.color ?? "#f59e0b",
        borderRadius: horizontal ? [0, 4, 4, 0] : [4, 4, 0, 0],
        opacity: 0.9,
      },
      emphasis: {
        itemStyle: { opacity: 1 },
      },
      label: {
        show: true,
        position: horizontal ? "right" : "top",
        fontSize: 11,
        color: "#94a3b8",
      },
    })),
  };

  return (
    <ReactECharts
      option={option}
      style={{ height, width: "100%" }}
      notMerge
    />
  );
}
