

How to build a Frontend for LangChain Deep Agents with CopilotKit!
==================================================================

By Anmol Baranwal and Nathan Tarbert

January 20, 2026

![How to build a Frontend for LangChain Deep Agents with CopilotKit!](/_next/image?url=https%3A%2F%2Fcdn.sanity.io%2Fimages%2Fy3fjfzcd%2Fproduction%2Fac94f33aef7b0b1e226e3b2714227785f353c471-1600x900.png&w=1920&q=75)

LangChain recently introduced [Deep Agents](https://github.com/langchain-ai/deepagents): a new way to build structured, multi-agent systems that can plan, delegate, and reason across multiple steps.

It comes with built-in planning, a filesystem for context, and subagent spawning. But connecting that agent to a real frontend is still surprisingly hard.

Today, we will build a Deep Agents powered job search assistant and connect it to a live Next.js UI with [CopilotKit](http://copilotkit.ai/), so the frontend stays in sync with the agent in real time.

You will find architecture, the key patterns, how state flows between the UI ↔ agent, and the step-by-step guide to building this from scratch.

Let's build it.

[Check out CopilotKit's GitHub ⭐️](https://go.copilotkit.ai/copilot)

1\. What are Deep Agents?
-------------------------

Most agents today are just “LLM in a loop + tools”. That works, but it tends to be shallow: no explicit plan, weak long-horizon execution, and messy state as runs get longer.

Popular agents like [Claude Code](https://claude.com/product/claude-code), [Deep Research](https://openai.com/index/introducing-deep-research), and [Manus](https://manus.im/) get around this by following a common pattern: they plan first, externalize working context (often via files or a shell), and delegate isolated pieces of work to sub-agents.

Deep Agents package those primitives into a reusable agent runtime.

Instead of designing your own agent loop from scratch, you call `create_deep_agent(...)` and get a pre-wired execution graph that already knows how to plan, delegate, and manage state across many steps.

![__wf_reserved_inherit](https://cdn.sanity.io/images/y3fjfzcd/production/41d21e7e8115162257c3feb64094a7e056182230-800x348.webp)

At a practical level, a Deep Agent created via `create_deep_agent` is just a LangGraph graph. There’s no separate runtime or hidden orchestration layer.

That means standard LangGraph features work as-is:

*   streaming
*   checkpoints and interrupts
*   human-in-the-loop controls

### The mental model (how it runs)

Conceptually, the execution flow looks like this:

    User goal
      ↓
    Deep Agent (LangGraph StateGraph)
      ├─ Plan: write_todos → updates "todos" in state
      ├─ Delegate: task(...) → runs a subagent with its own tool loop
      ├─ Context: ls/read_file/write_file/edit_file → persists working notes/artifacts
      ↓
    Final answer

That gives you a usable structure for “plan → do work → store intermediate artifacts → continue” without inventing your own plan format, memory layer, or delegation protocol.

You can read more at [blog.langchain.com/deep-agents](https://www.blog.langchain.com/deep-agents/) and check [official docs](https://docs.langchain.com/oss/python/deepagents/overview).

### Where CopilotKit Fits

Deep Agents push key parts into explicit state (e.g. `todos` + files + messages), which makes runs easier to inspect. That explicit state is also what makes [Copilotkit](http://copilotkit.ai/) integration possible.

CopilotKit is a frontend runtime that keeps UI state in sync with agent execution by streaming agent events and state updates in real time (using [AG-UI](https://github.com/ag-ui-protocol/ag-ui) under the hood).

This middleware (`CopilotKitMiddleware`) is what allows the frontend to stay in lock-step with the agent as it runs. You can read the docs at [docs.copilotkit.ai/langgraph/deep-agents](https://docs.copilotkit.ai/langgraph/deep-agents).
```python
    agent = create_deep_agent(
        model="openai:gpt-4o",
        tools=[get_weather],
        middleware=[CopilotKitMiddleware()], # for frontend tools and context
        system_prompt="You are a helpful research assistant."
    )
```
The diagram below shows how a user action in the UI is sent via AG-UI to any agent backend, and responses flow back as standardized events.

  

![__wf_reserved_inherit](https://cdn.sanity.io/images/y3fjfzcd/production/f5f9aacafd5503eb9aa10e93a5a744c7dacfd4d9-760x960.webp)

2\. Core Components
-------------------

Here are the core components that we will be using later on:

1) Planning Tools (built-in via Deep Agents) - built-in planning/to‑do behavior so the agent can break the workflow into steps without you writing a separate planning tool.
```python
    # Conceptual example (not required in codebase)
    @tool
    def todo_write(tasks: List[str]) -> str:
        formatted = "\n".join([f"- {task}" for task in tasks])
        return f"Todo list created:\n{formatted}"
```
2) Subagents - let the main agent delegate focused tasks into isolated execution loops. Each sub-agent has its own prompt, tools, and context.
```python
    subagents = [
        {
            "name": "job-search-agent",
            "description": "Finds relevant jobs and outputs structured job candidates.",
            "system_prompt": JOB_SEARCH_PROMPT,
            "tools": [internet_search],
        }
    ]
```
3) Tools - this is how the agent actually does things. Here, `finalize()` signals completion.
```python
    @tool
    def finalize() -> dict:
        """Signal that the agent is done."""
        return {"status": "done"}
```
### How Deep Agents are implemented (Middleware)

If you are wondering how `create_deep_agent()` actually injects planning, files, and subagents into a normal LangGraph agent, the answer is middleware.

Each feature is implemented as a separate middleware. By default, three are attached:

*   [To-do list middleware](https://docs.langchain.com/oss/python/deepagents/middleware#to-do-list-middleware) - adds the `write_todos` tool and instructions that push the agent to explicitly plan and update a live todo list during multi-step tasks.
*   [Filesystem middleware](https://docs.langchain.com/oss/python/deepagents/middleware#filesystem-middleware) - adds file tools (`ls`, `read_file`, `write_file`, `edit_file`) so the agent can externalize notes and artifacts instead of stuffing everything into chat history.
*   [Subagent middleware](https://docs.langchain.com/oss/python/deepagents/middleware#subagent-middleware) - adds the `task` tool, allowing the main agent to delegate work to subagents with isolated context and their own prompts/tools.

This is what makes Deep Agents feel “pre-wired” without introducing a new runtime. If you want to go deeper, the linked [middleware docs](https://docs.langchain.com/oss/python/deepagents/middleware) show the exact implementation details.

![__wf_reserved_inherit](https://cdn.sanity.io/images/y3fjfzcd/production/c85aa564a58d1570cfe67d857fd66c878c02be52-606x331.webp)

### What are we building?

Let's create an agent that:

*   Accepts a resume (PDF) and extracts skills + context
*   Uses Deep Agents to plan and orchestrate sub-agents
*   Searches the web for relevant jobs using tools (Tavily)
*   Streams tool results back to the UI via CopilotKit (AG-UI)

We will see some of these concepts in action as we build the agent.

3\. Frontend: wiring the agent to the UI
----------------------------------------

Let's first build the frontend part. This is how our directory will look.

The `src` directory hosts the Next.js frontend, including the UI, shared components, and the CopilotKit API route (`/api/copilotkit`) used for agent communication.
```text_plain
    .
    ├── src/                               ← Next.js frontend
    │   ├── app/
    │   │   ├── page.tsx                      
    │   │   ├── layout.tsx                 ← CopilotKit provider
    │   │   └── api/
    │   │       ├── upload-resume/route.ts ← upload endpoint
    │   │       └── copilotkit/route.ts    ← CopilotKit AG-UI runtime
    │   ├── components/
    │   │   ├── ChatPanel.tsx              ← Chat + tool capture
    │   │   ├── ResumeUpload.tsx           ← PDF upload UI
    │   │   ├── JobsResults.tsx            ← Jobs table renderer
    │   │   └── LivePreviewPanel.tsx          
    │   └── lib/
    │       └── types.ts   
    ├── package.json                     
    ├── next.config.ts                   
    └── README.md
```
![__wf_reserved_inherit](https://cdn.sanity.io/images/y3fjfzcd/production/de48403382bc431db566487e8522666c90a1772d-626x247.png)

### Step 1: CopilotKit Provider & Layout

Install the necessary CopilotKit packages.

    npm install @copilotkit/react-core @copilotkit/react-ui @copilotkit/runtime

*   `@copilotkit/react-core` provides the core React hooks and context that connect your UI to an AG-UI compatible agent backend.
*   `@copilotkit/react-ui` offers ready-made UI components  `<CopilotChat />` to build AI chat or assistant interfaces quickly.
*   `@copilotkit/runtime` is the server-side runtime that exposes an API endpoint and bridges the frontend with an external AG-UI compatible agent backend using HTTP and SSE.  
    

![__wf_reserved_inherit](https://cdn.sanity.io/images/y3fjfzcd/production/3cb0c6c996d01386255d22f1a225781d291ff006-800x291.webp)

The `<CopilotKit>` component must wrap the Copilot-aware parts of your application. In most cases, it's best to place it around the entire app, like in `layout.tsx`.
```typescript
    import type { Metadata } from "next";
    
    import { CopilotKit } from "@copilotkit/react-core";
    import "./globals.css";
    import "@copilotkit/react-ui/styles.css";
    
    export const metadata: Metadata = {
      title: "Job Finder | Deep Agents with CopilotKit",
      description: "A job search assistant powered by Deep Agents and CopilotKit",
    };
    
    export default function RootLayout({
      children,
    }: Readonly<{
      children: React.ReactNode;
    }>) {
      return (
        <html lang="en">
          <body className={"antialiased"}>
            <CopilotKit runtimeUrl="/api/copilotkit" agent="job_application_assistant">
              {children}
            </CopilotKit>
          </body>
        </html>
      );
    }
```
Here, `runtimeUrl="/api/copilotkit"` points to the Next.js API route CopilotKit uses to talk to the agent backend.

Each page is wrapped in this context so UI components know which agent to invoke and where to send requests.

### Step 2: Next.js API Route: Proxy to FastAPI

This Next.js API route acts as a thin proxy between the browser and the Deep Agents. It:

*   Accepts CopilotKit requests from the UI
*   Forwards them to the agent over AG-UI
*   Streams agent state and events back to the frontend

Instead of letting the frontend talk to the FastAPI agent directly, all requests go through a single endpoint `/api/copilotkit`.
```typescript
    import {
      CopilotRuntime,
      ExperimentalEmptyAdapter,
      copilotRuntimeNextJSAppRouterEndpoint,
    } from "@copilotkit/runtime";
    import { LangGraphHttpAgent } from "@copilotkit/runtime/langgraph";
    import { NextRequest } from "next/server";
    
    const serviceAdapter = new ExperimentalEmptyAdapter();
    
    const runtime = new CopilotRuntime({
      agents: {
        job_application_assistant: new LangGraphHttpAgent({
          url: process.env.LANGGRAPH_DEPLOYMENT_URL || "http://localhost:8123",
        }),
      },
    });
    
    export const POST = async (req: NextRequest) => {
      const { handleRequest } = copilotRuntimeNextJSAppRouterEndpoint({
        runtime,
        serviceAdapter,
        endpoint: "/api/copilotkit",
      });
    
      return handleRequest(req);
    };
```
Here's a simple explanation of the above code:

*   The code above registers the `job_application_assistant` agent.
*   `LangGraphHttpAgent` : defines a remote LangGraph agent endpoint. It points to the Deep Agents backend running on FastAPI.
*   `ExperimentalEmptyAdapter` : simple no-op adapter used when the agent backend handles its own LLM calls and orchestration
*   `copilotRuntimeNextJSAppRouterEndpoint` : a small helper that adapts the Copilot runtime to a Next.js App Router API route and returns a `handleRequest` function

### Step 3: Resume upload API endpoint

This API route (`src\app\api\upload-resume\route.ts`) handles resume uploads from the frontend and forwards them to the FastAPI backend. It:

*   Accepts multipart file uploads from the browser
*   Proxies the file to the backend resume parser
*   Returns extracted text and skills to the UI

Keeping resume parsing in the backend lets the agent reuse the same logic and keeps the frontend lightweight.  
```typescript
    import { NextRequest, NextResponse } from "next/server";
    
    export async function POST(req: NextRequest) {
      try {
        const formData = await req.formData();
        const file = formData.get("file") as File;
    
        if (!file) {
          return NextResponse.json({ error: "No file provided" }, { status: 400 });
        }
    
        const backendFormData = new FormData();
        backendFormData.append("file", file);
    
        const backendUrl = process.env.BACKEND_URL || "http://localhost:8123";
        const response = await fetch(`${backendUrl}/api/upload-resume`, {
          method: "POST",
          body: backendFormData,
        });
    
        if (!response.ok) {
          throw new Error("Backend upload failed");
        }
    
        const data = await response.json();
        return NextResponse.json(data);
      } catch (error) {
        return NextResponse.json(
          { error: error instanceof Error ? error.message : "Upload failed" },
          { status: 500 }
        );
      }
    }
```
### Step 4: Building Key Components

I'm only covering the core logic behind each component since the overall code is huge. You can find [all the components in the repository](https://github.com/CopilotKit/copilotkit-deepagents/tree/main/src/components) at `src\components`.

These components use [CopilotKit hooks](https://docs.copilotkit.ai/reference/hooks/useCopilotReadable) (like useCopilotReadable) to tie everything together.

**✅ Resume Upload Component**

This client component handles resume selection and forwards the file to the backend for parsing.

It accepts a PDF/TXT file, POSTs it to `/api/upload-resume` , and lifts the extracted text and skills back up to the parent component.  
```typescript
    "use client";
    import { useRef, useState } from "react";
    
    type ResumeUploadResponse = { success: boolean; text: string; skills: string[]; filename: string };
    
    export function ResumeUpload({ onUploadSuccess }: { onUploadSuccess(d: ResumeUploadResponse): void }) {
      const [selectedFile, setSelectedFile] = useState<File | null>(null);
      const [isLoading, setIsLoading] = useState(false);
      const [error, setError] = useState<string | null>(null);
      const inputRef = useRef<HTMLInputElement>(null);
    
      const onSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
        setError(null);
        const f = e.target.files?.[0] ?? null;
        if (f && !["application/pdf", "text/plain"].includes(f.type)) {
          setSelectedFile(null);
          setError("Please upload a PDF or TXT file");
          e.target.value = ""; // allow re-selecting same file
          return;
        }
        setSelectedFile(f);
      };
    
      const onSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!selectedFile) return;
    
        setIsLoading(true);
        setError(null);
    
        try {
          const fd = new FormData();
          fd.append("file", selectedFile);
    
          const res = await fetch("/api/upload-resume", { method: "POST", body: fd });
          if (!res.ok) throw new Error("Upload failed");
    
          onUploadSuccess((await res.json()) as ResumeUploadResponse);
    
          setSelectedFile(null);
          if (inputRef.current) inputRef.current.value = "";
        } catch (err) {
          setError(err instanceof Error ? err.message : "Failed to upload resume");
        } finally {
          setIsLoading(false);
        }
      };
    
      return (
        <form onSubmit={onSubmit}>
          <input ref={inputRef} type="file" accept=".pdf,.txt" onChange={onSelect} />
          <button disabled={!selectedFile || isLoading}>{isLoading ? "Uploading..." : "Upload Resume"}</button>
          {error && <p>{error}</p>}
          {/* ... UI/styling omitted ... */}
        </form>
      );
    }
```
Here's a brief explanation:

*   Accepts a PDF/TXT file from the user
*   Sends the file to `/api/upload-resume` using `FormData`
*   Receives extracted text + skills from the backend
*   Lifts that data via `onUploadSuccess` so it can be injected into the agent later

Check out the complete code at [src/components/ResumeUpload.tsx](https://github.com/CopilotKit/copilotkit-deepagents/blob/main/src/components/ResumeUpload.tsx).

**✅ Chat Panel Component**

This is the core UI that connects the user, the agent, and the tool outputs. The Chat Panel:

*   Embeds CopilotChat to handle conversational input and streaming agent responses
*   Uses `useCopilotReadable` to continuously sync resume text, detected skills, and user preferences into the agent’s context
*   Intercepts tool calls (like `update_jobs_list`) to update local UI state without dumping job JSON into chat

We also built the conversational UI using [`<CopilotChat />`](https://docs.copilotkit.ai/reference/components/chat/CopilotChat) in this component.
```typescript
    "use client";
    
    import { useState, useRef } from "react";
    import { useDefaultTool, useCopilotReadable } from "@copilotkit/react-core";
    import { CopilotChat } from "@copilotkit/react-ui";
    import { ResumeUpload } from "./ResumeUpload";
    import { JobsResults } from "./JobsResults";
    
    export function ChatPanel() {
      // form + resume state (title, location, skills, resume text…)
      const [jobs, setJobs] = useState<JobPosting[]>([]);
      const processedKeyRef = useRef<string | null>(null); // dedupe repeated tool calls
    
      // Capture tool output
      useDefaultTool({
        render: ({ name, status, args, result }) => {
          if (name === "update_jobs_list" && status === "complete" && result?.jobs_list) {
            const key = JSON.stringify({
              len: result.jobs_list.length,
              first: result.jobs_list[0]?.url,
            });
    
            if (processedKeyRef.current !== key) {
              processedKeyRef.current = key;
    
              // Avoid setState during render
              queueMicrotask(() => {
                setJobs(result.jobs_list);
              });
            }
          }
    
          // Render tool calls inline
          return (
            <details>
              ...
            </details>
          );
        },
      });
    
      // Send UI state + resume data into agent context
      useCopilotReadable({
        description: "Job search preferences",
        value: {
          targetTitle,
          targetLocation,
          skillsHint,
          resumeText,
          detectedSkills,
        },
      });
    
      return (
        <div>
          {/* Resume upload + extracted skills UI */}
          {!resumeUploaded && <ResumeUpload onUploadSuccess={handleUploadSuccess} />}
    
          {/* Job search inputs (title / location / skills) */}
    
          {/* CopilotKit chat UI */}
          <CopilotChat />
    
          {/* Structured output rendered outside chat */}
          <JobsResults jobs={jobs} />
        </div>
      );
    }
```
Check out the complete code at [src/components/ChatPanel.tsx](https://github.com/CopilotKit/copilotkit-deepagents/blob/main/src/components/ChatPanel.tsx).

**✅ Jobs Results Component**

This is a pure presentational component. It receives the `jobs` array (populated when `update_jobs_list` complete) and renders it as a table, keeping the chat output clean.
```typescript
    "use client";
    import { JobPosting } from "@/lib/types";
    
    export function JobsResults({ jobs }: { jobs: JobPosting[] }) {
      if (!jobs.length) return null;
    
      return (
        <div className="mt-4 bg-white border border-slate-200 rounded-lg shadow-sm overflow-hidden">
          <div className="px-4 py-3 border-b border-slate-200">
            <h3 className="font-semibold text-slate-900">Jobs</h3>
          </div>
    
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>{/* Company | Title | Location | Link | Good match */}</thead>
              <tbody>
                {jobs.map((j, idx) => (
                  <tr key={idx} className="border-t border-slate-100 text-black">
                    <td className="px-4 py-2">{j.company}</td>
                    <td className="px-4 py-2">{j.title}</td>
                    <td className="px-4 py-2">{j.location}</td>
                    <td className="px-4 py-2">
                      <a className="text-blue-600 hover:underline" href={j.url} target="_blank" rel="noreferrer">
                        Open
                      </a>
                    </td>
                    <td className="px-4 py-2">{j.goodMatch || "Yes"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      );
    }
```
Check out the complete code at [src/components/JobsResults.tsx](https://github.com/CopilotKit/copilotkit-deepagents/blob/main/src/components/JobsResults.tsx).

### Step 5: Connecting the Chat UI to the Agent

At this point, all the pieces are already in place. This page simply renders the `ChatPanel`, which is fully wired to the Deep Agents backend via CopilotKit.

A secondary `LivePreviewPanel` is mounted alongside it. Since tool calls are already rendered inline inside `CopilotChat`, this panel is optional for now and acts as a work-in-progress space for richer debugging and visualization.
```typescript
    "use client";
    
    import { ChatPanel } from "@/components/ChatPanel";
    import { LivePreviewPanel } from "@/components/LivePreviewPanel";
    
    export default function Page() {
      return (
        <main className="min-h-screen flex flex-col">
          {/* App header (branding + description) */}
          <header>
            <h1>Job Application Assistant</h1>
            <p>Find personalized jobs with AI.</p>
            {/* ... badges / styling omitted ... */}
          </header>
    
          <div className="grid lg:grid-cols-3 gap-6">
            <section className="lg:col-span-2">
              <ChatPanel />
            </section>
    
            <aside className="lg:col-span-1">
              <LivePreviewPanel />
              {/* Tool calls are already rendered inside CopilotChat */}
              {/* This panel is optional and currently used for experimentation */}
            </aside>
          </div>
    
          {/* Footer */}
          {/* ... footer content omitted ... */}
        </main>
      );
    }
```
4\. Backend: Building the Agent Service (FastAPI + Deep Agents + AG-UI)
-----------------------------------------------------------------------

We will now build the FastAPI backend that hosts our Deep Agent.

Under the `/agent` - a FastAPI server lives in a directory that runs the Job Application agent. Here's the backend project structure.

    .
    ├── agent/                             ← Deep Agents backend
    │   ├── main.py                        ← FastAPI + AG-UI endpoint
    │   ├── agent.py                       ← Deep Agents graph & tools
    │   ├── pyproject.toml                 ← Python deps (uv)
    │   └── uv.lock
    ...

At a high level, the backend is responsible for:

*   Exposes a CopilotKit-compatible agent endpoint (for streaming agent state and tool calls)
*   Provides a `/api/upload-resume` endpoint for parsing resumes
*   Constructs a Deep Agents graph that plans, delegates to sub-agents, and searches the web for matching jobs

The backend uses [uv](https://github.com/astral-sh/uv) for dependency management. Install it if you don't have it installed.  
```bash
    pip install uv
```
![__wf_reserved_inherit](https://cdn.sanity.io/images/y3fjfzcd/production/031a4feeeceacd23af327077cc1178182d80dbef-321x92.png)

Initialize a new UV project using the following command. This will generate a fresh `pyproject.toml`.
```bash
    cd agent
    uv init
```
Most of the AI tooling used in this backend (especially AG-UI Strands) currently expects Python 3.12+, so make sure to tell uv to use a compatible Python version by using this command:  
```bash
    uv python pin 3.12
```
![__wf_reserved_inherit](https://cdn.sanity.io/images/y3fjfzcd/production/514901dd535ffd6cd9b8806630ee4c70252e0b77-591x92.png)

Then install the dependencies. This will also create the project’s virtual environment.  
```bash
    uv add copilotkit deepagents fastapi langchain langchain-openai pypdf python-dotenv python-multipart tavily-python "uvicorn[standard]"
```
*   `copilotkit` : connects agents to a frontend with streaming, tools, and shared state.
*   `deepagents` : planning-first agent framework for multi-step execution.
*   `fastapi` : a web framework that exposes the agent API.
*   `langchain` : agent and tool orchestration layer.
*   `langchain-openai` : OpenAI model integration for LangChain.
*   `pypdf` : extracts text from PDF files.
*   `python-dotenv` : loads environment variables from `.env`
*   `python-multipart` : enables file uploads in FastAPI.
*   `tavily-python` : web search for real-time agent research.
*   `uvicorn[standard]` : ASGI server to run FastAPI.

![__wf_reserved_inherit](https://cdn.sanity.io/images/y3fjfzcd/production/fa3826f0f538ac2e91d2c467671b859894820e9e-800x238.webp)

  
Now run the following command to generate a `uv.lock` file pinned with exact versions.
```bash
    uv sync
```
### Add necessary API Keys

Create a `.env` file under both the `agent` directory and add your [OpenAI API Key](https://platform.openai.com/settings/organization/api-keys) and [Tavily API Key](https://app.tavily.com/home) to the file. I have attached the docs link so it's easy to follow.  
```env
    OPENAI_API_KEY=sk-proj-...
    TAVILY_API_KEY=tvly-dev-...
    OPENAI_MODEL=gpt-4-turbo
```
![__wf_reserved_inherit](https://cdn.sanity.io/images/y3fjfzcd/production/5ab0be047ff459d384bae2ed855c203e61e2a75d-800x201.webp)

  

![__wf_reserved_inherit](https://cdn.sanity.io/images/y3fjfzcd/production/5c5e27b11494bbe8c15df1594a52768c841bfb27-800x463.webp)

  
Step 1: Define the agent’s behavior

We start by defining the agent’s behavior using a single, strict system prompt in `agent.py`.

In Deep Agents, the system prompt acts as the **control layer** for the workflow, combining planning and delegation to decompose complex tasks into ordered steps.

The `MAIN_SYSTEM_PROMPT` coordinates tools and sub-agents by enforcing a fixed execution sequence. This prompt ensures:

*   External actions always happen via tools
*   UI state is updated in a controlled way
*   Execution ends deterministically with `finalize()`  
    

    MAIN_SYSTEM_PROMPT = """
    You are a tool-using agent.
    
    Hard rules:
    - Never include job details, URLs, or JSON in assistant messages.
    - Only output jobs via update_jobs_list(jobs_json).
    - A valid job must be a single job detail page on an ATS or company careers page.
    - Do NOT use job boards or listing/search pages.
    - company MUST be the hiring company (never Lever/Greenhouse/Ashby/Workday/Talent.com/etc).
    
    Schema (exact keys):
    - company, title, location, url, goodMatch
    
    Steps:
    1) Call internet_search(query) exactly once.
    2) From the returned results, select up to 5 valid individual job postings.
    3) Call update_jobs_list(jobs_json) once.
    4) Call finalize().
    5) Output: Found N jobs.
    
    If you cannot find 5 valid jobs, return as many valid ones as possible.
    """

`JOB_SEARCH_PROMPT` defines the behavior of a specialized sub-agent. Its responsibility is limited to finding relevant jobs and returning structured results in a controlled format.  
```python
    JOB_SEARCH_PROMPT = (
        "Search and select 5 real postings that match the user's title, locations, and skills. "
        "Output ONLY this block format (no extra text before/after the wrapper):\n"
        "<JOBS>\n"
        '[{"company":"...","title":"...","location":"...","link":"https://...","Good Match":"one sentence"},'
        ' {"company":"...","title":"...","location":"...","link":"https://...","Good Match":"one sentence"},'
        ' {"company":"...","title":"...","location":"...","link":"https://...","Good Match":"one sentence"},'
        ' {"company":"...","title":"...","location":"...","link":"https://...","Good Match":"one sentence"},'
        ' {"company":"...","title":"...","location":"...","link":"https://...","Good Match":"one sentence"}]'
        "\n</JOBS>"
        "Each job MUST:"
        "- Be a single opening (not a job board, filter page or company jobs index)"
        "- Belong to a specific company with a dedicated job description page"
        "You must:"
        "- Use internet_search to find relevant jobs."
        "- Do NOT output job listings, JSON, or URLs in messages."
        "- Return everything ONLY by calling the parent tool `update_jobs_list` with a JSON string."
    )
```
### Step 2: Add resume parsing and skill extraction utilities

We extract raw text from uploaded PDFs using `pypdf`. This function is used by the FastAPI upload endpoint to turn resumes into plain text.  
```python
    def parse_pdf_resume(file_path: str) -> str:
        with open(file_path, "rb") as file:
            reader = PdfReader(file)
            return "".join(page.extract_text() for page in reader.pages)

Next, we extract lightweight structured signals (languages, frameworks, tools) from the resume. This influences job search queries and match quality.

    def extract_skills_from_resume(resume_text: str) -> List[str]:
        skills_db = {
            "languages": ["Python", "JavaScript", "Go"],
            "frameworks": ["React", "FastAPI", "Django"],
            "cloud": ["AWS", "Docker", "Kubernetes"],
        }
    
        found = set()
        text = resume_text.lower()
    
        for skills in skills_db.values():
            for skill in skills:
                if skill.lower() in text:
                    found.add(skill)
    
        return list(found)

 ``` 
Step 3: Define tools for search, UI updates, and termination

Tools are the integration surface between the agent and the external world / UI.

The `internet_search` tool is responsible for discovering real job postings. It intentionally fetches extra search results, filters out any URL containing a “bad” substring (job boards/search pages) via `BAD_URL_SUBSTRINGS` and returns only the first `max_results` clean hits.  
```python
    BAD_URL_SUBSTRINGS = [
        "linkedin.com/jobs/search",
        "linkedin.com/jobs/",
        "builtin.com/jobs",
        "naukri.com",
        "glassdoor.",
        "/jobs/search",
        "/search?",
    ]
    
    
    def _is_bad(url: str) -> bool:
        u = (url or "").lower()
        return any(p in u for p in BAD_URL_SUBSTRINGS)
    
    
    @tool
    def internet_search(query: str, max_results: int = 10) -> List[Dict[str, Any]]:
        """
        Search for jobs using Tavily API. Always returns up to 5 results.
        """
        tavily_key = os.environ.get("TAVILY_API_KEY")
        if not tavily_key:
            raise RuntimeError("TAVILY_API_KEY not set")
    
        client = TavilyClient(api_key=tavily_key)
        res = client.search(
            query=query,
            max_results=max_results * 3,  # get more, then filter
            include_raw_content=False,
            topic="general",
        )
    
        trimmed = []
        for r in res.get("results", []):
            url = r.get("url") or ""
            if _is_bad(url):
                continue
            trimmed.append(
                {
                    "title": r.get("title"),
                    "url": url,
                    "content": (r.get("content") or "")[:400],
                }
            )
            if len(trimmed) == max_results:
                break
    
        print(f"[SEARCH] Returning {len(trimmed)} filtered results")
        print(trimmed)
        return trimmed
```
The `update_jobs_list` tool is the only way structured job data reaches the frontend, keeping UI updates explicit and JSON out of chat messages.  
```python
    @tool
    def update_jobs_list(jobs_json: str) -> Dict[str, Any]:
        """Send jobs list to UI state."""
        jobs = json.loads(jobs_json)
        print(f"[TOOL] update_jobs_list: {len(jobs)} jobs")
        return {"jobs_list": jobs}
```
`finalize` tool signals that the agent has completed its workflow.  
```python
    @tool
    def finalize() -> dict:
        """Signal completion."""
        print("[TOOL] finalize: Job search complete")
        return {"status": "done"}
```
### Step 4: Assemble the Deep Agents graph with sub-agents

Now we connect everything and build the Deep Agents graph with `build_agent()`.  
```python
    def build_agent():
        """Build Deep Agents graph with proper recursion limit"""
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("Missing OPENAI_API_KEY")
    
        llm = ChatOpenAI(
            model=os.environ.get("OPENAI_MODEL", "gpt-4-turbo"),
            temperature=0.7,
            api_key=api_key,
        )
    
        tools = [
            internet_search,
            update_jobs_list,
            finalize,
        ]
    
        subagents = [
            {
                "name": "job-search-agent",
                "description": "Finds relevant jobs and outputs <JOBS> JSON.",
                "system_prompt": JOB_SEARCH_PROMPT,
                "tools": [internet_search],
            },
        ]
    
        agent_graph = create_deep_agent(
            model=llm,
            system_prompt=MAIN_SYSTEM_PROMPT,
            tools=tools,
            subagents=subagents,
            middleware=[CopilotKitMiddleware()],
            checkpointer=MemorySaver(),
        )
    
        print("[AGENT] Deep Agents graph created")
        print(agent_graph)
    
        return agent_graph
```
### Step 5: FastAPI setup

The last step is to initialize the backend and expose it as a FastAPI app. It also handles resume uploads and PDF parsing, turning raw files into clean text and skills before they are ever sent to the agent.  
```python
    import os
    from fastapi import FastAPI, HTTPException, File, UploadFile
    import uvicorn
    from dotenv import load_dotenv
    from ag_ui_langgraph import add_langgraph_fastapi_endpoint
    from copilotkit import LangGraphAGUIAgent
    from agent import build_agent, parse_pdf_resume, extract_skills_from_resume
    import tempfile
    
    load_dotenv()
    
    app = FastAPI(
        title="Job Application Assistant",
        description="Find personalized job openings based on skills and preferences",
        version="1.0.0",
    )
    
    try:
        agent_graph = build_agent()
        print(agent_graph)
        add_langgraph_fastapi_endpoint(
            app=app,
            agent=LangGraphAGUIAgent(
                name="job_application_assistant",
                description="Job finder",
                graph=agent_graph,
            ),
            path="/",
        )
        print("[MAIN] Agent registered")
    except Exception as e:
        print(f"[ERROR] Failed to build agent: {str(e)}")
        raise
    
    
    @app.get("/healthz")
    async def health_check():
        """Health check"""
        return {
            "status": "healthy",
            "service": "job-application-assistant",
            "version": "1.0.0",
        }
    
    
    @app.post("/api/upload-resume")
    async def upload_resume(file: UploadFile = File(...)):
        """
        Upload and parse resume (PDF, DOCX, TXT).
        Returns extracted text and skills.
        """
        if not file:
            raise HTTPException(status_code=400, detail="No file provided")
    
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                content = await file.read()
                tmp.write(content)
                tmp_path = tmp.name
    
            if file.filename.endswith(".pdf"):
                resume_text = parse_pdf_resume(tmp_path)
            else:
                # for other formats, just read as text
                resume_text = content.decode("utf-8", errors="ignore")
    
            skills = extract_skills_from_resume(resume_text)
    
            os.unlink(tmp_path)
    
            return {
                "success": True,
                "text": resume_text[:1000],
                "skills": skills,
                "filename": file.filename,
            }
    
        except Exception as e:
            print(f"[ERROR] Resume upload failed: {str(e)}")
            raise HTTPException(status_code=500, detail=str(e))
    
    
    def main():
        """Run server"""
        host = os.getenv("SERVER_HOST", "0.0.0.0")
        port = int(os.getenv("SERVER_PORT", 8123))
    
        uvicorn.run(
            "main:app",
            host=host,
            port=port,
            reload=True,
            log_level="info",
        )
    
    
    if __name__ == "__main__":
        main()
```
5\. Running the Application
---------------------------

After completing all the parts of the code, it's time to run it locally. Please make sure you have added the credentials to the `agent/.env`.

From the project root, navigate to the `agent` directory and start the FastAPI server:  
```bash 

    cd agent
    uv run python main.py
```
The backend will start on `http://localhost:8123`.

  

![__wf_reserved_inherit](https://cdn.sanity.io/images/y3fjfzcd/production/e8ee25a8c50be396ff5a3bdc79fb395a356d9b82-800x414.webp)

In a new terminal window, start the frontend development server using:  
```bash 
    npm run dev
```
![image](https://cdn.sanity.io/images/y3fjfzcd/production/5739d42d0fbad5244a017638537419c05ebea2e2-518x326.png)

Once both servers are running, open the frontend in your browser at [http://localhost:3000/](http://localhost:3000/) to view it locally.

![__wf_reserved_inherit](https://cdn.sanity.io/images/y3fjfzcd/production/dccf424a178d682290b7342760aaf9231574ef21-800x454.webp)

You then upload your resume and search for a job query.

![__wf_reserved_inherit](https://cdn.sanity.io/images/y3fjfzcd/production/391b60a5769bf5714b5e9feb446e18ef2ba1faa9-800x560.webp)

  

![__wf_reserved_inherit](https://cdn.sanity.io/images/y3fjfzcd/production/c34e887ce9582a3f05ec80f58db8c5f0f38758cf-780x605.png)

![__wf_reserved_inherit](https://cdn.sanity.io/images/y3fjfzcd/production/298f5a702dccf7e70928034804fde84f03a61986-782x462.png)

Based on the job query, it can fetch a different number of results. Here is another output!

![__wf_reserved_inherit](https://cdn.sanity.io/images/y3fjfzcd/production/22084fc534a7bd98535fe6a3feb1be830218c1d4-771x586.png)

CopilotKit also provides the [Agent Inspector](https://docs.copilotkit.ai/premium/inspector), which is a live AG-UI runtime view that lets you inspect agent runs, state snapshots, messages, and tool calls as they stream from the backend. It's accessible from a CopilotKit button overlaid on your app.

![__wf_reserved_inherit](https://cdn.sanity.io/images/y3fjfzcd/production/91bf22dcd03ab41e5974a1ad3833ed3e488c0da2-800x378.webp)

![__wf_reserved_inherit](https://cdn.sanity.io/images/y3fjfzcd/production/a252357bab8588df5d14dbaedce6345624540b4a-800x388.webp)

6\. Data flow
-------------

Now that we have built both the frontend and the agent service, this is how data actually flows between them. This should be easy to follow if you have been building along so far.  
  

    [User uploads resume & submits job query]
            ↓
    Next.js UI (ResumeUpload + CopilotChat)
            ↓
    useCopilotReadable syncs resume + preferences
            ↓
    POST /api/copilotkit (AG-UI protocol)
            ↓
    FastAPI + Deep Agents (/copilotkit endpoint)
            ↓
    Resume context + skills injected into the agent
            ↓
    Deep Agents orchestration
       ├─ internet_search (Tavily)
       ├─ job filtering & normalization
       └─ update_jobs_list (tool call)
            ↓
    AG-UI streaming (SSE)
            ↓
    CopilotKit runtime receives the tool result
            ↓
    Frontend captures the tool output
            ↓
    Jobs rendered in table + chat stay clean

That’s it! 🎉

You now have a Deep Agents-powered job application assistant with CopilotKit as the frontend layer.

I hope you learned something valuable. Have a great day!

### Want to learn more?

*   [Book a call and connect with our team](https://go.copilotkit.ai/contact-us)
*   Please tell us who you are --> what you're building, --> company size in the meeting description
*   Don't forget to follow CopilotKit on [Twitter](https://go.copilotkit.ai/socials-twitter) and join the [Discord](https://go.copilotkit.ai/discord-community) community.

Happy Building!

Top posts
---------

[See All](/blog)

[

![The Developer's Guide to Generative UI in 2026](/_next/image?url=https%3A%2F%2Fcdn.sanity.io%2Fimages%2Fy3fjfzcd%2Fproduction%2Fff99f879000b0a01c7cb24e74cc43825036eff9a-3200x1800.png&w=3840&q=75)

Anmol Baranwal and Nathan TarbertJanuary 29, 2026

The Developer's Guide to Generative UI in 2026AI agents have become much better at reasoning and planning. The UI layer has mostly stayed the same, and it is holding back the experience. Most agent experiences still rely on chat, even when the task clearly needs forms, previews, controls, or step-by-step feedback. Generative UI is the idea that allows agents to influence the interface at runtime, so the UI can change as context changes. This is usually done through UI specs like A2UI, Open-JSON-UI, or MCP Apps. We'll break down Generative UI, the three practical patterns, and how CopilotKit supports them (using AG-UI protocol under the hood).

](/blog/the-developer-s-guide-to-generative-ui-in-2026)[

![Bring MCP Apps into your OWN app with CopilotKit & AG-UI](/_next/image?url=https%3A%2F%2Fcdn.sanity.io%2Fimages%2Fy3fjfzcd%2Fproduction%2F0a62664940d6f1fda283c99238eaadb5760ca642-1600x900.png&w=3840&q=75)

Anmol Baranwal and Nathan TarbertJanuary 22, 2026

Bring MCP Apps into your OWN app with CopilotKit & AG-UIToday, we are excited to announce CopilotKit’s support for MCP Apps. Now, MCP servers can finally ship an interactive UI that works out of the box in real agent applications.

](/blog/bring-mcp-apps-into-your-own-app-with-copilotkit-and-ag-ui)[

![Oracle adopts AG-UI protocol for Agent Spec](/_next/image?url=https%3A%2F%2Fcdn.sanity.io%2Fimages%2Fy3fjfzcd%2Fproduction%2F80698f00539234c16d5da13ea88abc6042fb718a-1600x900.png&w=3840&q=75)

Nathan Tarbert and Eli BermanDecember 18, 2025

Oracle adopts AG-UI protocol for Agent SpecOne of the most complex problems in agentic systems today isn’t defining intelligent agents, it’s connecting those agents to real, reliable user experiences. Oracle’s Open Agent Specification (Agent Spec) and AG-UI now work together to solve that gap.

](/blog/oracle-adopts-ag-ui-protocol-for-agent-spec)

Are you ready?

Stay in the know
----------------

Subscribe to our blog and get updates on CopilotKit in your inbox.

Subscribe

![Copilot Kit Logo](/icons/copilot-kit-logo-white.svg)

*   [](https://go.copilotkit.ai/discord-community)
*   [](https://go.copilotkit.ai/copilotkit-github)
*   [](https://go.copilotkit.ai/socials-twitter)
*   [](https://go.copilotkit.ai/socials-linkedin)

*   Resources
*   [Docs](https://docs.copilotkit.ai/ "Docs")
*   [Blog](/blog "Blog")

*   Product
*   [AG-UI](/ag-ui "AG-UI")
*   [Use Cases](/#use-cases "Use Cases")

*   About
*   [Pricing](/pricing "Pricing")

© Tawkit, Inc. All rights reserved.

[Terms of service](/terms-of-service "Terms of service")[Privacy Policy](/privacy-policy "Privacy Policy")