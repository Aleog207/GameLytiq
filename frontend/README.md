# GameLytiq — Frontend

Next.js 14 + TypeScript + Tailwind + ECharts

## Estructura

```
src/
├── app/           # App Router (layout, páginas, CSS global)
├── components/    # Componentes reutilizables
│   └── ui/        # Primitivos (botones, cards, tablas)
├── lib/
│   └── api.ts     # Cliente HTTP hacia FastAPI
└── types/
    └── index.ts   # Tipos compartidos (Team, Player, Game)
```

## Setup

```bash
cd frontend
npm install
cp .env.local.example .env.local   # ajustar URL del backend
npm run dev
```

App en: http://localhost:3000

## Convenciones

- Componentes de página en `src/app/<ruta>/page.tsx`
- Componentes UI reutilizables en `src/components/ui/`
- Todo el acceso a la API pasa por `src/lib/api.ts`
- Tipos de dominio en `src/types/index.ts`
- Sin secretos hardcodeados — usar `.env.local` (no commitear)
