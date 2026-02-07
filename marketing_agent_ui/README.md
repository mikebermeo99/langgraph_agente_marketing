# Marketing Agent UI

Frontend Next.js para el **Marketing Agent**, conectado al backend FastAPI mediante [CopilotKit](https://copilotkit.ai/) y el protocolo AG-UI.

## Requisitos

- El backend del agente debe estar en marcha (por defecto en `http://localhost:8123`). Arranca primero el proyecto `marketing_agent_backend`.

## Variables de entorno

Copia `.env.local.example` a `.env.local` y ajusta si es necesario:

- **`LANGGRAPH_DEPLOYMENT_URL`** (o **`BACKEND_URL`**): URL del backend FastAPI del agente. Por defecto: `http://localhost:8123`.

## Getting Started

1. Asegúrate de que el backend está corriendo (puerto 8123 por defecto).

2. Arranca el frontend:

```bash
pnpm dev
# o
npm run dev
```

3. Abre [http://localhost:3000](http://localhost:3000) en el navegador.

You can start editing the page by modifying `app/page.tsx`. The page auto-updates as you edit the file.

This project uses [`next/font`](https://nextjs.org/docs/app/building-your-application/optimizing/fonts) to automatically optimize and load [Geist](https://vercel.com/font), a new font family for Vercel.

## Learn More

To learn more about Next.js, take a look at the following resources:

- [Next.js Documentation](https://nextjs.org/docs) - learn about Next.js features and API.
- [Learn Next.js](https://nextjs.org/learn) - an interactive Next.js tutorial.

You can check out [the Next.js GitHub repository](https://github.com/vercel/next.js) - your feedback and contributions are welcome!

## Deploy on Vercel

The easiest way to deploy your Next.js app is to use the [Vercel Platform](https://vercel.com/new?utm_medium=default-template&filter=next.js&utm_source=create-next-app&utm_campaign=create-next-app-readme) from the creators of Next.js.

Check out our [Next.js deployment documentation](https://nextjs.org/docs/app/building-your-application/deploying) for more details.
