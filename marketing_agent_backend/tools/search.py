import os
from typing import Literal

from langchain_core.tools import tool
from tavily import TavilyClient
from pydantic import BaseModel, Field
from typing import List, Dict, Any
# tavily_client = TavilyClient(api_key=os.environ.get("TAVILY_API_KEY", ""))

# class InternetSearchSchema(BaseModel):
#     """
#     Search the internet for information
#     """
#     query: str = Field(description="The query to search for")
#     max_results: int = Field(description="The maximum number of results to return", default=3)

@tool
def internet_search(query: str, max_results: int = 3) -> List[Dict]:
    """
    Perform a search using the Tavily API.

    Args:
        query (str): The search query.
        max_results (int): Number of results to return (default 3).

    Returns:
        list[dict]: A list of dictionaries with keys like 'title', 'content', and 'url'.
        Content is truncated to 2000 chars to prevent context overflow.
    """
    tavily_key = os.environ.get("TAVILY_API_KEY")
    if not tavily_key:
        raise RuntimeError("TAVILY_API_KEY not set")

    client = TavilyClient(api_key=tavily_key)
    try:
        res = client.search(
            query=query,
            max_results=max_results,  
            include_raw_content= False,
            topic="general",
        )

        trimmed = []
        for r in res.get("results", []):
            url = r.get("url") or ""
            trimmed.append(
                {
                    "title": r.get("title"),
                    "url": url,
                    "content": (r.get("content") or "")[:400],
                }
            )
            
        return trimmed
    except Exception as e:
        return [{"error": str(e)}]  # For LLM-friendly agents

tool_mapping = {
    "internet_search": internet_search,
}