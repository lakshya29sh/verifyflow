from langchain_ollama import ChatOllama

from src.schemas import PipelineState, Draft
from src.tools.vector_store import get_style_examples

llm = ChatOllama(model="llama3.1:8b", temperature=0.7, num_ctx=8192)
structured_llm = llm.with_structured_output(Draft)

WRITE_PROMPT = """You are a writer agent. Write a draft article based on the
research brief below. If style examples are given, match that voice.
Produce a title, a 600-900 word body, and a list of every specific factual
claim made in the body (so it can be independently verified later).

Topic: {topic}

Research brief:
{research}

Style examples (may be empty):
{style_examples}

Revision feedback to address (may be empty - if present, this is your
highest priority: fix exactly what it describes):
{feedback}
"""


def writer_node(state: PipelineState) -> dict:
    style_examples = get_style_examples(state.topic)

    feedback = ""
    if state.fact_check and not state.fact_check.all_clear:
        feedback = f"Fact-checker found issues: {state.fact_check.notes}"
    elif state.human_feedback:
        feedback = f"Human reviewer said: {state.human_feedback}"

    draft = structured_llm.invoke(
        WRITE_PROMPT.format(
            topic=state.topic,
            research=state.research.model_dump_json() if state.research else "(none)",
            style_examples="\n---\n".join(style_examples) if style_examples else "(none)",
            feedback=feedback or "(none - this is the first draft)",
        )
    )

    # Only count as a revision if we were actually responding to feedback
    increment = 1 if feedback else 0
    return {
        "draft": draft,
        "status": "drafted",
        "revision_count": state.revision_count + increment,
    }
