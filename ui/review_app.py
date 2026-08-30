"""Minimal human-review dashboard.

Run with:
    streamlit run ui/review_app.py

Make sure the API is running first:
    uvicorn api.app:app --reload
"""
import requests
import streamlit as st

API_URL = "http://localhost:8000"

st.set_page_config(page_title="Content pipeline review", layout="centered")
st.title("Content pipeline review")

thread_id = st.text_input("Run ID", value="run-1")
topic = st.text_input("Topic")

if st.button("Start run", disabled=not topic):
    with st.spinner("Running research -> writer -> editor -> fact-checker..."):
        resp = requests.post(f"{API_URL}/runs/{thread_id}/start", json={"topic": topic})
        resp.raise_for_status()
        st.session_state.result = resp.json()

result = st.session_state.get("result")

if result:
    if result["status"] == "awaiting_review":
        review = result["review"]
        st.subheader(review["title"])
        st.write(review["body"])

        with st.expander("Fact-check report"):
            st.json(review["fact_check"])

        st.caption(f"Revision attempts so far: {review['revision_count']}")

        decision = st.radio("Decision", ["approve", "revise", "reject"], horizontal=True)
        feedback = ""
        if decision == "revise":
            feedback = st.text_area("Feedback for the writer agent")

        if st.button("Submit decision"):
            with st.spinner("Resuming pipeline..."):
                resp = requests.post(
                    f"{API_URL}/runs/{thread_id}/decision",
                    json={"decision": decision, "feedback": feedback},
                )
                resp.raise_for_status()
                st.session_state.result = resp.json()
                st.rerun()

    elif result["status"] == "ready_to_publish":
        st.success("Pipeline complete - ready to publish")
        for platform, content in result["outputs"].items():
            with st.expander(platform, expanded=True):
                st.code(content, language=None)

    elif result["status"] == "guardrails_failed":
        st.error("Guardrail checks failed - review before publishing")
        for platform, issues in result["guardrail_issues"].items():
            st.write(f"**{platform}**: {issues}")
        for platform, content in result["outputs"].items():
            with st.expander(platform):
                st.code(content, language=None)

    else:
        st.write(result)
