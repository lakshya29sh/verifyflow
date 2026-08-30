"""Run the pipeline end-to-end from the terminal.

Usage:
    python -m src.main "the topic you want an article about"
"""
import sys

from langgraph.types import Command

from src.graph import build_graph


def run_pipeline(topic: str, thread_id: str = "cli-thread") -> None:
    app = build_graph()
    config = {"configurable": {"thread_id": thread_id}}

    result = app.invoke({"topic": topic, "platform_outputs": {}}, config=config)

    while "__interrupt__" in result:
        payload = result["__interrupt__"][0].value
        print("\n" + "=" * 60)
        print("HUMAN REVIEW NEEDED")
        print("=" * 60)
        print(f"\nTitle: {payload['title']}\n")
        print(payload["body"][:1500])
        if len(payload["body"]) > 1500:
            print("... (truncated)")
        print("\nFact check report:")
        print(payload["fact_check"])

        decision = input("\nDecision [approve/revise/reject]: ").strip().lower()
        while decision not in ("approve", "revise", "reject"):
            print(f"'{decision}' is not a valid option.")
            decision = input("Type exactly approve, revise, or reject: ").strip().lower()

        feedback = ""
        if decision == "revise":
            feedback = input("Feedback for the writer agent: ").strip()

        result = app.invoke(
            Command(resume={"decision": decision, "feedback": feedback}),
            config=config,
        )

    print("\n" + "=" * 60)
    print("PIPELINE COMPLETE")
    print("=" * 60)
    print("Status:", result.get("status"))

    issues = result.get("guardrail_issues") or {}
    if issues:
        print("\nGuardrail issues found:")
        for platform, platform_issues in issues.items():
            print(f"  {platform}: {platform_issues}")

    for platform, content in result.get("platform_outputs", {}).items():
        print(f"\n--- {platform} ---\n{content}\n")


if __name__ == "__main__":
    topic_arg = sys.argv[1] if len(sys.argv) > 1 else input("Topic: ")
    run_pipeline(topic_arg)
