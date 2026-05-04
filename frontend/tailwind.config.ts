import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        // Brand
        brand: {
          primary: "#1E3A5F",
          accent: "#F59E0B",
        },
        // Dark sports UI palette
        surface: {
          0: "#0f1923",
          1: "#162130",
          2: "#1c2a3a",
          3: "#243347",
          4: "#2c3d52",
        },
        sport: {
          accent:   "#f59e0b",
          blue:     "#3b82f6",
          win:      "#22c55e",
          loss:     "#ef4444",
          live:     "#f97316",
          draw:     "#94a3b8",
          purple:   "#8b5cf6",
        },
        ink: {
          primary:   "#e2e8f0",
          secondary: "#94a3b8",
          muted:     "#4a5a6b",
          faint:     "#2c3d52",
        },
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "Fira Code", "monospace"],
      },
      boxShadow: {
        card:    "0 1px 3px rgba(0,0,0,.4), 0 1px 2px rgba(0,0,0,.3)",
        glow:    "0 0 20px rgba(245,158,11,.15)",
        "glow-blue": "0 0 20px rgba(59,130,246,.15)",
      },
      animation: {
        "fade-in":    "fadeIn .25s ease-out",
        "slide-in":   "slideIn .2s ease-out",
        "pulse-slow": "pulse 3s cubic-bezier(0.4,0,0.6,1) infinite",
      },
      keyframes: {
        fadeIn:  { from: { opacity: "0", transform: "translateY(4px)" }, to: { opacity: "1", transform: "translateY(0)" } },
        slideIn: { from: { opacity: "0", transform: "translateX(-8px)" }, to: { opacity: "1", transform: "translateX(0)" } },
      },
      borderRadius: {
        "2xl": "16px",
        "3xl": "20px",
      },
    },
  },
  plugins: [],
};

export default config;
