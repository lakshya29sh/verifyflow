# Setup guide

Everything you need to open this project in VS Code and run it, end to end,
using a local model (Ollama) instead of a paid API.

## 0. Prerequisites

- **Python 3.11+** — check with `python3 --version`
- **VS Code** with the **Python extension** (`ms-python.python`) — VS Code
  will prompt you to install it when you open this folder, or install it
  from the Extensions panel (`Ctrl+Shift+X` / `Cmd+Shift+X`).
- **Ollama** — download from [ollama.com/download](https://ollama.com/download)
  (macOS, Windows, Linux all supported).
- **A free Tavily API key** — sign up at [tavily.com](https://tavily.com).
  This is the only external service the pipeline uses; the LLM itself is local.

## 1. Open the project in VS Code

Unzip the project, then:

```bash
code content-pipeline
```

(or: VS Code → File → Open Folder... → select the `content-pipeline` folder)

VS Code will detect `.vscode/extensions.json` and offer to install the
recommended Python extension if you don't have it — click **Install**.

## 2. One-command setup

Open a terminal **inside VS Code** (`` Ctrl+` `` / `` Cmd+` ``) and run:

**macOS / Linux**
```bash
bash scripts/setup.sh
```

**Windows (PowerShell)**
```powershell
powershell -ExecutionPolicy Bypass -File scripts\setup.ps1
```

This creates a `.venv` virtual environment, installs all Python
dependencies, copies `.env.example` to `.env`, and pulls the `llama3.1:8b`
model through Ollama (a one-time ~4.7GB download).

If you'd rather do it manually, or the script fails partway:

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # Windows: copy .env.example .env
ollama pull llama3.1:8b
```

## 3. Add your Tavily key

Open `.env` (VS Code: `Ctrl+P` then type `.env`) and fill in:

```
TAVILY_API_KEY=tvly-your-real-key-here
```

No LLM API key is needed — the pipeline talks to your local Ollama server.

## 4. Point VS Code at the right interpreter

`Ctrl+Shift+P` / `Cmd+Shift+P` → **Python: Select Interpreter** → choose the
one at `./.venv/bin/python` (or `.venv\Scripts\python.exe` on Windows). If
you ran the setup script, VS Code usually picks this up automatically.

## 5. Make sure Ollama is running

Ollama typically starts a background server automatically after install.
Verify it:

```bash
curl http://localhost:11434/api/tags
```

If that fails, start it manually in its own terminal: `ollama serve`

## 6. Run it

You have three ways to run this, all reachable from inside VS Code:

### A. Command Palette tasks (easiest)

`Ctrl+Shift+P` / `Cmd+Shift+P` → **Tasks: Run Task** → pick one:
- **Run: CLI pipeline** — runs the full pipeline in the terminal with an
  interactive approve/revise/reject prompt
- **Run: API server** — starts the FastAPI backend on port 8000
- **Run: Streamlit review UI** — starts the review dashboard (start the API
  server first, in a separate task/terminal)
- **Test: pytest** — runs the smoke tests

### B. Debugger (F5)

Open the **Run and Debug** panel (`Ctrl+Shift+D`) and pick a configuration
from the dropdown: **CLI: run pipeline**, **API: FastAPI (uvicorn)**, or
**Tests: pytest**, then press `F5`. This lets you set breakpoints in any
agent file and step through a real run.

### C. Plain terminal

```bash
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m src.main "why small teams ship faster than big teams"
```

For the API + dashboard combo:
```bash
# terminal 1
uvicorn api.app:app --reload

# terminal 2
streamlit run ui/review_app.py
```

## Troubleshooting

**"Connection refused" / "connect: connection refused" from Ollama**
The Ollama server isn't running. Run `ollama serve` in a separate terminal
and keep it open.

**The pipeline hangs for a long time on the first request**
Normal on CPU-only machines — `llama3.1:8b` is slower per-token than a
hosted API. Give it a minute, especially for the research and fact-checker
agents, which each make multiple LLM calls.

**A `ValidationError` or parsing error from an agent (research/writer/fact_checker)**
These three agents ask the model for structured JSON output, which small
local models are less reliable at than hosted models. If this happens
often: confirm `ollama pull llama3.1:8b` fully completed, try re-running
(temperature-based variance means a retry often succeeds), or try a larger
model (edit the `model=` argument in the relevant file under
`src/agents/`, e.g. `qwen2.5:14b` if you have the RAM).

**`ModuleNotFoundError` for something in `src`**
You're running from the wrong directory, or the wrong interpreter is
selected. Run commands from the project root (`content-pipeline/`), and
confirm VS Code's selected interpreter is the `.venv` one (see step 4).
