from langchain_ollama import ChatOllama

from src.schemas import PipelineState, ResearchNote
from src.tools.web_search import web_search

llm = ChatOllama(model="llama3.1:8b", temperature=0, num_ctx=8192)
structured_llm = llm.with_structured_output(ResearchNote)

RESEARCH_PROMPT = """You are a research agent for a content pipeline.

Given a topic, use ONLY the search results below to produce a structured
research brief: a short summary, a list of 5-10 key facts, and the source
URLs each fact came from. Do not invent facts or sources that are not
present in the search results.

Topic: {topic}

Search results:
{search_results}
"""


def research_node(state: PipelineState) -> dict:
    results = web_search(state.topic, max_results=6)
    formatted = "\n\n".join(
        f"[{i + 1}] {r['title']} ({r['url']})\n{r['content'][:800]}"
        for i, r in enumerate(results)
    )
    note = structured_llm.invoke(
        RESEARCH_PROMPT.format(topic=state.topic, search_results=formatted or "(no results found)")
    )
    return {"research": note, "status": "researched"}
