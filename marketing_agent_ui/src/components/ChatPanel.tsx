"use client";

import { useDefaultTool } from "@copilotkit/react-core";
import { CopilotChat } from "@copilotkit/react-ui";

export function ChatPanel() {
  useDefaultTool({
    render: ({ name, status, args, result }) => (
      <details className="mt-2 rounded border border-slate-200 bg-slate-50 p-2 text-sm">
        <summary className="cursor-pointer font-medium">
          {status === "complete"
            ? `Llamada: ${name}`
            : `Llamando: ${name}`}
        </summary>
        <div className="mt-2 space-y-1 text-slate-600">
          <p>
            <span className="font-medium">Estado:</span> {status}
          </p>
          {args != null && Object.keys(args).length > 0 && (
            <p>
              <span className="font-medium">Argumentos:</span>{" "}
              <pre className="mt-1 overflow-auto rounded bg-white p-1 text-xs">
                {JSON.stringify(args, null, 2)}
              </pre>
            </p>
          )}
          {result != null && status === "complete" && (
            <p>
              <span className="font-medium">Resultado:</span>{" "}
              <pre className="mt-1 max-h-40 overflow-auto rounded bg-white p-1 text-xs">
                {JSON.stringify(result, null, 2)}
              </pre>
            </p>
          )}
        </div>
      </details>
    ),
  });

  return (
    <div className="flex h-full flex-col">
      <CopilotChat />
    </div>
  );
}
