"""Thin wrapper around Tavily search.

Both the research agent and the fact-checker agent use this — but they call
it with different queries and for different purposes, which is the whole
point of keeping them as separate agents rather than one "research and
verify" step.
"""
from tavily import TavilyClient

from src.config import TAVILY_API_KEY

_client: TavilyClient | None = None


def _get_client() -> TavilyClient:
    global _client
    if _client is None:
        _client = TavilyClient(api_key=TAVILY_API_KEY)
    return _client


def web_search(query: str, max_results: int = 5) -> list[dict]:
    """Return a list of {title, url, content} dicts for the given query."""
    client = _get_client()
    response = client.search(query=query, max_results=max_results)
    return [
        {
            "title": r.get("title", ""),
            "url": r.get("url", ""),
            "content": r.get("content", ""),
        }
        for r in response.get("results", [])
    ]
