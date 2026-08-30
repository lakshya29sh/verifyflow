"""Smoke tests that don't require API keys or network access - they only
check the graph compiles and is wired up correctly. Add real integration
tests (with a mocked LLM) as you extend the pipeline.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

# Provide dummy keys so src.config doesn't raise at import time
os.environ.setdefault("TAVILY_API_KEY", "tvly-test")

from src.graph import build_graph  # noqa: E402


def test_graph_builds():
    app = build_graph()
    assert app is not None


def test_graph_has_expected_nodes():
    app = build_graph()
    node_names = set(app.get_graph().nodes.keys())
    expected = {
        "research",
        "writer",
        "editor",
        "fact_checker",
        "human_review",
        "guardrails",
        "format_twitter",
        "format_linkedin",
        "format_blog_seo",
        "format_video_script",
    }
    assert expected.issubset(node_names)
