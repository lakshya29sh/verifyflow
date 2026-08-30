"""Central configuration.

The LLM runs locally through Ollama, so no Anthropic API key is needed.
Tavily is still used for web search.
"""
import os
from dotenv import load_dotenv

load_dotenv()

TAVILY_API_KEY = os.environ.get("TAVILY_API_KEY")

if not TAVILY_API_KEY:
    raise RuntimeError(
        "TAVILY_API_KEY is not set. Copy .env.example to .env and fill it in."
    )
