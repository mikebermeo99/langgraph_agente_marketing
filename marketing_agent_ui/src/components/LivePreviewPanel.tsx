"use client";

export function LivePreviewPanel() {
  return (
    <aside className="rounded-lg border border-slate-200 bg-slate-50 p-4 text-sm text-slate-600">
      <h3 className="mb-2 font-semibold text-slate-800">
        Vista previa / Inspector
      </h3>
      <p>
        Las llamadas a herramientas se muestran en el chat. Este panel queda
        disponible para futuras ampliaciones (inspector AG-UI, estado del agente,
        etc.).
      </p>
    </aside>
  );
}
