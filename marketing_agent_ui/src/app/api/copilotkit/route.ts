import {
  CopilotRuntime,
  ExperimentalEmptyAdapter,
  copilotRuntimeNextJSAppRouterEndpoint,
} from "@copilotkit/runtime";
import { LangGraphHttpAgent } from "@copilotkit/runtime/langgraph";
import { NextRequest } from "next/server";

const serviceAdapter = new ExperimentalEmptyAdapter();

// eslint-disable-next-line @typescript-eslint/no-explicit-any -- AG-UI client 0.0.43 vs 0.0.44 type mismatch in deps
const agents = {
  marketing_orchestrator: new LangGraphHttpAgent({
    url:
      process.env.LANGGRAPH_DEPLOYMENT_URL ||
      process.env.BACKEND_URL ||
      "http://localhost:8123",
  }),
} as any;

const runtime = new CopilotRuntime({ agents });

export const POST = async (req: NextRequest) => {
  const { handleRequest } = copilotRuntimeNextJSAppRouterEndpoint({
    runtime,
    serviceAdapter,
    endpoint: "/api/copilotkit",
  });

  return handleRequest(req);
};
