from copilotkit import CopilotKitMiddleware
from deepagents import create_deep_agent
from deepagents.backends.filesystem import FilesystemBackend
from langgraph.checkpoint.memory import MemorySaver

from agent.prompts import ORCHESTRATOR_SYSTEM_PROMPT
from agent.subagents import get_all_subagents
from config import DEFAULT_MODEL
from tools.search import internet_search


def create_marketing_agent():
    """Build the marketing orchestrator deep agent with all sub-agents."""
    backend = FilesystemBackend(root_dir=".", virtual_mode=True)

    subagents = get_all_subagents()

    agent = create_deep_agent(
        model=f"anthropic:{DEFAULT_MODEL}",
        system_prompt=ORCHESTRATOR_SYSTEM_PROMPT,
        tools=[internet_search],
        subagents=subagents,
        middleware=[CopilotKitMiddleware()],
        checkpointer=MemorySaver(),
        backend=backend,
        skills=["./skills/"],
    )

    print("[AGENT] Marketing orchestrator created")
    return agent
