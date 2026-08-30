from langchain_ollama import ChatOllama

from src.schemas import PipelineState

llm = ChatOllama(model="llama3.1:8b", temperature=0.3, num_ctx=8192)

EDIT_PROMPT = """You are an editor agent. Improve the clarity, flow, and tone
of the draft below WITHOUT changing any facts, numbers, or claims - your job
is prose quality, not content. Tighten sentences, fix structure and
transitions, make it more engaging to read. Return only the revised body
text, no preamble or commentary.

Title: {title}

Draft body:
{body}
"""


def editor_node(state: PipelineState) -> dict:
    response = llm.invoke(
        EDIT_PROMPT.format(title=state.draft.title, body=state.draft.body)
    )
    return {"edited_body": response.content, "status": "edited"}
