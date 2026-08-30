"""Data contracts shared across all agents.

Every agent reads and writes structured Pydantic objects instead of raw
strings. This is what lets five independently-written agents plug into one
graph without constant text-parsing bugs: the writer agent doesn't need to
know how the fact-checker formats its report, it just reads
`state.fact_check.all_clear`.
"""
from typing import Annotated, Optional
from pydantic import BaseModel, Field


def merge_dicts(current: dict, update: dict) -> dict:
    """Reducer used so parallel formatter agents can each write one key of
    platform_outputs without clobbering each other's writes. LangGraph calls
    this automatically when two parallel branches update the same state key.
    """
    return {**current, **update}


class ResearchNote(BaseModel):
    summary: str = Field(description="2-3 sentence overview of the topic")
    key_facts: list[str] = Field(description="5-10 discrete, sourced facts")
    sources: list[str] = Field(description="URLs the facts were drawn from")


class Draft(BaseModel):
    title: str
    body: str = Field(description="600-900 word article body")
    key_claims: list[str] = Field(
        description="Every specific factual claim made in the body, listed "
        "separately so the fact-checker can verify each one independently."
    )


class ClaimCheck(BaseModel):
    claim: str
    verdict: str = Field(description='one of: "supported", "unsupported", "uncertain"')
    evidence: Optional[str] = None


class FactCheckReport(BaseModel):
    claims: list[ClaimCheck]
    all_clear: bool = Field(description="False if any claim is unsupported")
    notes: str = Field(description="Summary of issues found, empty if all_clear")


class PipelineState(BaseModel):
    """The single object that flows through every node in the graph."""

    topic: str
    research: Optional[ResearchNote] = None
    draft: Optional[Draft] = None
    edited_body: Optional[str] = None
    fact_check: Optional[FactCheckReport] = None
    revision_count: int = 0

    human_decision: Optional[str] = None  # "approve" | "revise" | "reject"
    human_feedback: Optional[str] = None

    platform_outputs: Annotated[dict[str, str], merge_dicts] = Field(default_factory=dict)
    guardrail_issues: Annotated[dict[str, list[str]], merge_dicts] = Field(default_factory=dict)

    status: str = "started"
