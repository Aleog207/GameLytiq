"use client";

import { useState } from "react";
import { api } from "@/lib/api";
import { setToken } from "@/lib/auth";
import type { TokenResponse, UserRead } from "@/types";

interface Props {
  onLogin: (user: UserRead) => void;
}

export function LoginForm({ onLogin }: Props) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);
    console.log("[Login] Enviando credenciales...", { email });
    try {
      const res = await api.post<TokenResponse>("/auth/login", { email, password });
      console.log("[Login] Respuesta OK:", res);
      if (!res?.access_token) {
        throw new Error("Respuesta del servidor sin token");
      }
      setToken(res.access_token);
      onLogin(res.user);
    } catch (err) {
      console.error("[Login] Error:", err);
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setLoading(false);
    }
  }

  return (
    <div
      className="min-h-screen flex items-center justify-center px-4"
      style={{ background: "linear-gradient(135deg, #0d1b2a 0%, #0f1923 50%, #111a24 100%)" }}
    >
      <div className="w-full max-w-sm">

        {/* Logo */}
        <div className="mb-8 flex flex-col items-center gap-3">
          <div
            className="flex h-12 w-12 items-center justify-center rounded-2xl"
            style={{ background: "#f59e0b", boxShadow: "0 0 28px rgba(245,158,11,.45)" }}
          >
            {/* Simple basketball icon */}
            <svg
              xmlns="http://www.w3.org/2000/svg"
              viewBox="0 0 24 24"
              width="24"
              height="24"
              fill="none"
              stroke="#1a1a1a"
              strokeWidth="1.8"
              strokeLinecap="round"
            >
              <circle cx="12" cy="12" r="9" fill="#f59e0b" stroke="#1a1a1a" />
              <path d="M3 12h18" />
              <path d="M12 3v18" />
              <path d="M5.5 5.5c3 3 3 8 0 13" />
              <path d="M18.5 5.5c-3 3-3 8 0 13" />
            </svg>
          </div>
          <div className="text-center">
            <h1 className="text-2xl font-bold tracking-tight" style={{ color: "#f1f5f9" }}>
              Game<span style={{ color: "#f59e0b" }}>Lytiq</span>
            </h1>
            <p className="mt-1 text-sm" style={{ color: "#64748b" }}>
              Analítica del baloncesto venezolano
            </p>
          </div>
        </div>

        {/* Card */}
        <div
          className="rounded-2xl p-8"
          style={{
            background: "#162130",
            border: "1px solid rgba(255,255,255,0.08)",
            boxShadow: "0 8px 32px rgba(0,0,0,0.4)",
          }}
        >
          <h2 className="mb-6 text-base font-semibold" style={{ color: "#e2e8f0" }}>
            Iniciar sesión
          </h2>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label
                htmlFor="email"
                className="mb-1.5 block text-xs font-medium uppercase tracking-widest"
                style={{ color: "#64748b" }}
              >
                Correo electrónico
              </label>
              <input
                id="email"
                type="email"
                autoComplete="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="correo@ejemplo.com"
                className="w-full rounded-lg px-3 py-2.5 text-sm outline-none transition"
                style={{
                  background: "#1c2a3a",
                  border: "1px solid rgba(255,255,255,0.1)",
                  color: "#e2e8f0",
                }}
                onFocus={(e) => (e.currentTarget.style.borderColor = "rgba(245,158,11,0.5)")}
                onBlur={(e) => (e.currentTarget.style.borderColor = "rgba(255,255,255,0.1)")}
              />
            </div>

            <div>
              <label
                htmlFor="password"
                className="mb-1.5 block text-xs font-medium uppercase tracking-widest"
                style={{ color: "#64748b" }}
              >
                Contraseña
              </label>
              <input
                id="password"
                type="password"
                autoComplete="current-password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                className="w-full rounded-lg px-3 py-2.5 text-sm outline-none transition"
                style={{
                  background: "#1c2a3a",
                  border: "1px solid rgba(255,255,255,0.1)",
                  color: "#e2e8f0",
                }}
                onFocus={(e) => (e.currentTarget.style.borderColor = "rgba(245,158,11,0.5)")}
                onBlur={(e) => (e.currentTarget.style.borderColor = "rgba(255,255,255,0.1)")}
              />
            </div>

            {error && (
              <div
                className="rounded-lg px-4 py-3 text-sm"
                style={{
                  background: "rgba(239,68,68,0.1)",
                  border: "1px solid rgba(239,68,68,0.2)",
                  color: "#f87171",
                }}
              >
                {error}
              </div>
            )}

            <button
              type="submit"
              disabled={loading}
              className="w-full rounded-lg py-2.5 text-sm font-semibold transition active:scale-95 disabled:opacity-50"
              style={{
                background: "#f59e0b",
                color: "#111827",
              }}
              onMouseEnter={(e) => !loading && (e.currentTarget.style.background = "#fbbf24")}
              onMouseLeave={(e) => !loading && (e.currentTarget.style.background = "#f59e0b")}
            >
              {loading ? "Ingresando…" : "Ingresar"}
            </button>
          </form>
        </div>

        <p className="mt-6 text-center text-xs" style={{ color: "#334155" }}>
          GameLytiq © 2025 · Plataforma de analítica deportiva
        </p>
      </div>
    </div>
  );
}
