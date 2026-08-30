"""FastAPI wrapper around the pipeline graph.

Run with:
    uvicorn api.app:app --reload

Endpoints:
    POST /runs/{thread_id}/start     {"topic": "..."}         -> kick off a run
    POST /runs/{thread_id}/decision  {"decision": "...", ...} -> resume after review
    GET  /runs/{thread_id}/state                              -> inspect current state

thread_id is any string you choose to identify a single run - LangGraph
uses it as the checkpoint key so a paused run can be resumed later, even
from a different process (as long as you use a persistent checkpointer).
"""
from typing import Optional

from fastapi import FastAPI
from pydantic import BaseModel
from langgraph.types import Command

from src.graph import build_graph

app = FastAPI(title="Content Pipeline API")
graph_app = build_graph()


class StartRequest(BaseModel):
    topic: str


class DecisionRequest(BaseModel):
    decision: str  # "approve" | "revise" | "reject"
    feedback: Optional[str] = None


def _format_result(result: dict) -> dict:
    if "__interrupt__" in result:
        return {"status": "awaiting_review", "review": result["__interrupt__"][0].value}
    return {
        "status": result.get("status", "done"),
        "outputs": result.get("platform_outputs", {}),
        "guardrail_issues": result.get("guardrail_issues", {}),
    }


@app.post("/runs/{thread_id}/start")
def start_run(thread_id: str, req: StartRequest):
    config = {"configurable": {"thread_id": thread_id}}
    result = graph_app.invoke({"topic": req.topic, "platform_outputs": {}}, config=config)
    return _format_result(result)


@app.post("/runs/{thread_id}/decision")
def submit_decision(thread_id: str, req: DecisionRequest):
    config = {"configurable": {"thread_id": thread_id}}
    result = graph_app.invoke(
        Command(resume={"decision": req.decision, "feedback": req.feedback}),
        config=config,
    )
    return _format_result(result)


@app.get("/runs/{thread_id}/state")
def get_state(thread_id: str):
    config = {"configurable": {"thread_id": thread_id}}
    snapshot = graph_app.get_state(config)
    return {"values": snapshot.values, "next": snapshot.next}


@app.get("/health")
def health():
    return {"status": "ok"}
