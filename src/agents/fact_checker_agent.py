from langchain_ollama import ChatOllama

from src.schemas import PipelineState, FactCheckReport
from src.tools.web_search import web_search

llm = ChatOllama(model="llama3.1:8b", temperature=0, num_ctx=8192)
structured_llm = llm.with_structured_output(FactCheckReport)

FACT_CHECK_PROMPT = """You are an independent fact-checking agent. You did
NOT write this article and should not assume it is correct. For each claim
below you are given fresh search results gathered specifically to verify
that claim. Mark each claim "supported", "unsupported", or "uncertain"
based only on the evidence given - do not use outside knowledge. Set
all_clear to false if any claim is unsupported.

Claims and evidence:
{claims_and_evidence}
"""


def fact_checker_node(state: PipelineState) -> dict:
    claims = state.draft.key_claims
    blocks = []
    for claim in claims:
        results = web_search(claim, max_results=3)
        evidence = "\n".join(
            f"- {r['title']}: {r['content'][:300]} ({r['url']})" for r in results
        )
        blocks.append(f"Claim: {claim}\nEvidence:\n{evidence or '(no evidence found)'}")

    report = structured_llm.invoke(
        FACT_CHECK_PROMPT.format(claims_and_evidence="\n\n".join(blocks))
    )
    return {"fact_check": report, "status": "fact_checked"}
