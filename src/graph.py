"""Builds the pipeline graph.

Flow:
    research -> writer -> editor -> fact_checker
        -> (issues found, under revision cap)  -> back to writer
        -> (clean, or cap hit)                 -> human_review
    human_review -> interrupt(), waits for a human decision
        -> approve -> parallel: format_twitter, format_linkedin,
                                 format_blog_seo, format_video_script
        -> revise  -> back to writer
        -> reject  -> END
    all format_* nodes -> guardrails -> END
"""
from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt
from langgraph.checkpoint.memory import MemorySaver

from src.schemas import PipelineState
from src.agents.research_agent import research_node
from src.agents.writer_agent import writer_node
from src.agents.editor_agent import editor_node
from src.agents.fact_checker_agent import fact_checker_node
from src.agents.formatter_agent import make_formatter_node, PLATFORMS
from src.guardrails import check_content

MAX_REVISIONS = 2


def human_review_node(state: PipelineState) -> dict:
    """Pauses the graph and waits for a human to call resume with a decision.
    See api/app.py or src/main.py for how the resume side works.
    """
    decision = interrupt(
        {
            "title": state.draft.title,
            "body": state.edited_body,
            "fact_check": state.fact_check.model_dump() if state.fact_check else None,
            "revision_count": state.revision_count,
        }
    )
    return {
        "human_decision": decision.get("decision", "revise"),
        "human_feedback": decision.get("feedback"),
    }


def guardrail_node(state: PipelineState) -> dict:
    all_issues = {}
    for platform, content in state.platform_outputs.items():
        issues = check_content(platform, content)
        if issues:
            all_issues[platform] = issues
    status = "guardrails_failed" if all_issues else "ready_to_publish"
    return {"guardrail_issues": all_issues, "status": status}


def route_after_fact_check(state: PipelineState) -> str:
    needs_revision = state.fact_check and not state.fact_check.all_clear
    if needs_revision and state.revision_count < MAX_REVISIONS:
        return "writer"
    return "human_review"


def route_after_human_review(state: PipelineState):
    if state.human_decision == "approve":
        # Returning a list of node names fans out to all of them in parallel
        return [f"format_{p}" for p in PLATFORMS]
    if state.human_decision == "revise":
        return "writer"
    return END


def build_graph():
    graph = StateGraph(PipelineState)

    graph.add_node("research", research_node)
    graph.add_node("writer", writer_node)
    graph.add_node("editor", editor_node)
    graph.add_node("fact_checker", fact_checker_node)
    graph.add_node("human_review", human_review_node)
    graph.add_node("guardrails", guardrail_node)

    for platform in PLATFORMS:
        graph.add_node(f"format_{platform}", make_formatter_node(platform))

    graph.add_edge(START, "research")
    graph.add_edge("research", "writer")
    graph.add_edge("writer", "editor")
    graph.add_edge("editor", "fact_checker")

    graph.add_conditional_edges(
        "fact_checker",
        route_after_fact_check,
        {"writer": "writer", "human_review": "human_review"},
    )

    graph.add_conditional_edges("human_review", route_after_human_review)

    for platform in PLATFORMS:
        graph.add_edge(f"format_{platform}", "guardrails")
    graph.add_edge("guardrails", END)

    # MemorySaver keeps state in-process only - swap for a Postgres/SQLite
    # checkpointer (langgraph.checkpoint.postgres / .sqlite) if you need
    # runs to survive a process restart.
    checkpointer = MemorySaver()
    return graph.compile(checkpointer=checkpointer)
