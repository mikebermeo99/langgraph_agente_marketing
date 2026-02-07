import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from ag_ui_langgraph import add_langgraph_fastapi_endpoint
from copilotkit import LangGraphAGUIAgent

from agent import create_marketing_agent
from config import PORT, validate_config

load_dotenv()
validate_config()

app = FastAPI(
    title="Marketing Agent Backend",
    description="Multi-agent marketing system powered by Deep Agents",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

agent_graph = create_marketing_agent()

add_langgraph_fastapi_endpoint(
    app=app,
    agent=LangGraphAGUIAgent(
        name="marketing_orchestrator",
        description="Marketing strategy coordinator with 6 specialized sub-agents for research, planning, copywriting, SEO, email, and creative ideation.",
        graph=agent_graph,
    ),
    path="/",
)


@app.get("/healthz")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "marketing-agent-backend",
        "version": "0.1.0",
    }


def main():
    """Run the uvicorn server."""
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=PORT,
        reload=True,
    )


if __name__ == "__main__":
    main()
