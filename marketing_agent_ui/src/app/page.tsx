"use client";

import { ChatPanel } from "@/components/ChatPanel";
import { LivePreviewPanel } from "@/components/LivePreviewPanel";

export default function Home() {
  return (
    <main className="min-h-screen flex flex-col bg-zinc-50 dark:bg-black">
      <header className="border-b border-slate-200 bg-white px-6 py-4 dark:border-slate-800 dark:bg-zinc-950">
        <h1 className="text-2xl font-semibold text-slate-900 dark:text-zinc-50">
          Marketing Agent
        </h1>
        <p className="mt-1 text-sm text-slate-600 dark:text-zinc-400">
          Asistente de estrategia de marketing con agentes especializados
        </p>
      </header>

      <div className="flex flex-1 flex-col gap-6 p-6 lg:grid lg:grid-cols-3">
        <section className="lg:col-span-2 min-h-[400px] rounded-lg border border-slate-200 bg-white dark:border-slate-800 dark:bg-zinc-950">
          <ChatPanel />
        </section>

        <aside className="lg:col-span-1">
          <LivePreviewPanel />
        </aside>
      </div>
    </main>
  );
}
