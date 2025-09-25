# Developer Setup and Run Guide

This project is a local, CLI‑oriented multi‑agent system (Semantic Kernel orchestration planned) using OpenAI. Artifacts are stored under `artifacts/<project_name>/`.

---

## 1) Prerequisites
- Python 3.11+
- pip (bundled with Python)
- make (optional, for Makefile targets)
- Mermaid CLI (optional, for diagram PNGs): `npm i -g @mermaid-js/mermaid-cli`

---

## 2) Clone and Environment
```bash
# clone your fork/repo
git clone <your_repo_url> agentic-sdlc
cd agentic-sdlc

# create and activate venv
python3 -m venv .venv
. .venv/bin/activate  # Windows: .venv\Scripts\activate

# install dependencies
pip install -r requirements.txt
```

Environment variables (copy `.env.example` to `.env` if desired):
- `OPENAI_API_KEY`: required only when using real OpenAI calls. When missing, the LLM client falls back to an offline minimal JSON shell for tests/dev loops.
- `OPENAI_DRAFTER_MODEL` (default `gpt-4o`)
- `OPENAI_CRITIC_MODEL` (default `gpt-4o-mini`)
- `PRD_THRESHOLD=0.9`, `HLD_THRESHOLD=0.9`, `MAX_ITERS=3`
- `ARTIFACTS_DIR=artifacts`

---

## 3) Quick Start (Tests)
```bash
# run all tests
pytest -q

# run a single test file
pytest tests/unit/test_schemas_utils.py -q
```

If you see `ModuleNotFoundError: yaml`, re‑install deps:
```bash
pip install -r requirements.txt
```

---

## 4) Running the Workflow (CLI)
The CLI supports running PRD and HLD phases locally. If `OPENAI_API_KEY` is not set, a local offline fallback is used for tests/dev.

Run PRD phase (draft + critic loop):
```bash
python -m app.cli.main start <project_name> "<problem brief>"
```

Approve PRD (human gate):
```bash
python -m app.cli.main approve-prd <project_name>
```

Run HLD phase (requires PRD approval):
```bash
python -m app.cli.main continue-hld <project_name> "<problem brief>"
```

Export artifacts (markdown and optional diagrams) and print status:
```bash
python -m app.cli.main export <project_name>
python -m app.cli.main status <project_name>
```

Artifacts are stored at:
- `artifacts/<project>/prd.md`
- `artifacts/<project>/hld.md`
- `artifacts/<project>/diagrams/*.mmd` (+`.png` if Mermaid CLI is installed)
- `artifacts/<project>/logs/*` (includes `state.json`, iteration logs)

---

## 5) Running the PRD Loop (Python snippet alternative)
If you prefer a Python snippet rather than the CLI, use:

```bash
python - <<'PY'
from app.core.kb import KnowledgeBase
from app.core.exporter import ensure_dirs
from app.core.llm_client import LLMClient
from app.agents.prd_drafter import PRDDrafter
from app.agents.product_critic import ProductCritic
from app.orch.workflow import prd_loop, AgentsBundle

project = "sample-project"
brief = "Founder app idea: track monthly spend and auto-categorize with summaries."

kb = KnowledgeBase()
llm = LLMClient()  # uses offline fallback if OPENAI_API_KEY is not set

prd_t = kb.get_template('prd_drafter') or {"system": "", "user": "Problem brief:\n{{ brief }}\nContext:\n{{ context }}"}
critic_t = kb.get_template('product_critic') or {"system": "", "user": "PRD:\n{{ prd }}\nRubrics:\n{{ rubrics }}"}

drafter = PRDDrafter(llm, prd_t)
critic = ProductCritic(llm, critic_t)
state = prd_loop(project=project, brief=brief, kb=kb, agents=AgentsBundle(drafter, critic))
print(f"Done. PRD score: {state.get('prd_score')}")
print("Artifacts written to:", (ensure_dirs(project)['base']).resolve())
PY
```

Artifacts are stored under `artifacts/<project>/` as above.

---

## 6) Project Layout (key paths)
- `app/core/`: settings, LLM client, schemas, KB loader, exporter, memory, telemetry, utils
- `app/agents/`: PRD/HLD drafters and critics
- `app/orch/`: orchestration loops and gates
- `docs/`: PRD/HLD/LLD/ImplementationDetails/TestingStrategy/EvalStrategy
- `data/`: templates and rubrics
- `artifacts/<project>/`: outputs for each project
- `tests/`: unit and integration tests

---

## 7) Troubleshooting
- `pydantic BaseSettings moved`: ensure `pydantic-settings` is installed (already in requirements) and Python path points to repo root during tests (`tests/conftest.py` handles this).
- Mermaid PNGs not rendering: install Mermaid CLI or use `.mmd` sources only.
- OpenAI errors: leave `OPENAI_API_KEY` unset for offline/dev mode; set it to use real calls.

---

## 8) Makefile Targets (optional)
```make
setup:
	python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
start:
	python -m app.cli.main start --project sample --brief "My idea..."  # (CLI to be implemented)
lint:
	python -m pip check || true
test:
	pytest -q
```

---

## 9) Coverage & CI (optional local)
Run the full suite with coverage:
```bash
pytest -q --cov=app --cov-report=term-missing
```

Target is >90% overall (current test suite exercises core, agents, orchestration, and CLI).

---

## 10) Observability (optional)
To enable OpenTelemetry locally (no external services required):
- Set `OTEL_EXPORTER_OTLP_ENDPOINT` if you want to export to an OTLP collector; otherwise, ConsoleSpanExporter prints spans to stdout.
- Initialize in your entrypoint via `from app.core.telemetry import init_otel; init_otel()`.

You can keep using JSONL logs under `artifacts/<project>/logs/` for lightweight debugging.
