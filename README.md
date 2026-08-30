# Multi-agent content pipeline (local LLM edition)

This runs on **Ollama + Llama 3.1 8B** locally instead of a paid API — no
Anthropic/OpenAI credits required. Web search still uses Tavily (it has a
free tier). See [`SETUP.md`](./SETUP.md) for the full step-by-step guide,
including VS Code setup. Quick version:

```bash
ollama pull llama3.1:8b   # one-time download, ~4.7GB
ollama serve               # start the local server (often already running)
```

Keep the Ollama server running, then follow the Python setup below.

Turns a topic into a fact-checked, edited article and repurposes it for
multiple platforms — using separate LangGraph agents for research, writing,
editing, fact-checking, and per-platform formatting, with a human approval
gate before anything is considered ready to publish.

```
research -> writer -> editor -> fact_checker
    -> (issues found) -> back to writer, up to 2 revisions
    -> (clean)         -> human review (pause here)
human review -> approve -> parallel: twitter / linkedin / blog / video script
             -> revise  -> back to writer
             -> reject  -> stop
formatted output -> guardrail checks -> done
```

## Why multiple agents instead of one prompt

Each stage needs different context and has a different failure mode. The
fact-checker is deliberately a **separate agent from the writer and
researcher** — it re-searches every claim independently instead of grading
its own homework. The formatter agents run in **parallel**, not one after
another, since generating the LinkedIn version doesn't depend on the
Twitter version. And nothing publishes without a **human-in-the-loop gate**.

## Project layout

```
src/
  schemas.py          Pydantic models for agent I/O and the shared graph state
  config.py            Loads API keys from .env
  guardrails.py         Deterministic checks run right before publish
  graph.py              Wires all agents into the LangGraph StateGraph
  main.py                CLI entry point
  agents/
    research_agent.py       Web search -> structured research brief
    writer_agent.py          Research brief (+ style examples) -> draft
    editor_agent.py           Draft -> polished body (facts untouched)
    fact_checker_agent.py      Re-searches each claim independently
    formatter_agent.py          One node per platform, run in parallel
  tools/
    web_search.py         Tavily wrapper
    vector_store.py        Chroma wrapper for optional brand-voice RAG
api/
  app.py                  FastAPI service (start / decision / state endpoints)
ui/
  review_app.py            Streamlit human-review dashboard
tests/
  test_graph.py             Smoke tests, no API calls required
examples/
  seed_brand_voice.py        Seed the vector store with your own past posts
```

## Setup

**1. Clone and install**

```bash
git clone <your-repo-url>
cd content-pipeline
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

**2. Add API keys**

```bash
cp .env.example .env
```

Edit `.env` and fill in:
- `TAVILY_API_KEY` — used by the research and fact-checker agents for web
  search (free tier at [tavily.com](https://tavily.com))

No LLM API key is needed — every agent calls a locally running Ollama
server instead.

**3. (Optional) seed your brand voice**

```bash
python -m examples.seed_brand_voice
```

Edit `examples/seed_brand_voice.py` first and drop in a few of your own
past posts — the writer agent will pull the closest matches as style
examples. Skip this step entirely and the pipeline still works fine.

## Running it

**Option A — terminal only**

```bash
python -m src.main "why small teams ship faster than big teams"
```

This runs the whole graph and drops you into an interactive prompt when it
reaches the human review step. Approve, revise, or reject right there.

**Option B — API + review dashboard** (closer to a real setup)

```bash
# terminal 1
uvicorn api.app:app --reload

# terminal 2
streamlit run ui/review_app.py
```

Open the Streamlit URL it prints, enter a topic, and hit "Start run." When
the pipeline pauses for review you'll see the draft and fact-check report
right in the dashboard.

**Option C — Docker (API only)**

```bash
docker build -t content-pipeline .
docker run --env-file .env -p 8000:8000 content-pipeline
```

## Running tests

```bash
pytest tests/
```

These are smoke tests only — they check the graph compiles and has the
expected nodes, without calling any external APIs.

## Extending this

- **New platform**: add a prompt to `PLATFORM_PROMPTS` in
  `src/agents/formatter_agent.py` and a matching node/edge pair in
  `src/graph.py`. It'll automatically join the parallel fan-out.
- **New agent**: write a `node(state: PipelineState) -> dict` function, add
  a field to `PipelineState` in `schemas.py` if it produces new data, and
  wire it into `graph.py`.
- **Persistent runs**: swap `MemorySaver` in `src/graph.py` for
  `langgraph.checkpoint.sqlite.SqliteSaver` or
  `langgraph.checkpoint.postgres.PostgresSaver` so a paused run survives a
  process restart — needed for a real production deployment.
- **Observability**: set `LANGCHAIN_TRACING_V2=true` and `LANGCHAIN_API_KEY`
  in `.env` to get full traces of every agent call in
  [LangSmith](https://smith.langchain.com).
- **Evaluation**: once you have a handful of real runs, consider adding
  [RAGAS](https://github.com/explodinggradients/ragas) or a custom
  LLM-judge script under `tests/` to score factuality and tone
  automatically before you tweak prompts.
- **Real publishing**: the `guardrails` node is the last stop before
  publish — add actual platform API calls after it (or leave it as a
  review queue if you'd rather post manually).

## Notes

- `revision_count` is capped at 2 in `src/graph.py` (`MAX_REVISIONS`) so a
  stubborn fact-check disagreement can't loop forever — it falls through to
  human review either way.
- All agents currently use `llama3.1:8b` via Ollama. If you have the RAM
  for it, consider a larger model (e.g. `llama3.1:70b` or `qwen2.5:14b`)
  for the writer/fact-checker agents specifically — structured-output
  reliability (the Pydantic schema parsing) improves noticeably with model
  size, more so than plain prose quality does.
- Every `ChatOllama` call sets `num_ctx=8192` instead of Ollama's 2048-token
  default. The research prompt alone can stuff in 5000+ characters of
  search results, and a truncated context is the most common cause of
  malformed structured output from local models.
