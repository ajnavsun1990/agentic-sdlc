# Low Level Design (LLD) — Multi‑Agent PRD/HLD Generator (Local, Semantic Kernel, OpenAI)

Scope: Local-only execution. Orchestration via Microsoft Semantic Kernel. LLM provider: OpenAI. All outputs stored under `artifacts/<project_name>/`.

---

## 1) Technology Stack
- Language: Python 3.11+
- Orchestration: Microsoft Semantic Kernel (planner/graph; function calling)
- LLM: OpenAI (e.g., gpt-4o for drafting, gpt-4o-mini for critics)
- CLI: Typer
- Data models: Pydantic v2
- Knowledge base: YAML templates (optional local ChromaDB for RAG)
- Diagrams: Mermaid CLI (`mmdc`) for PNG/SVG
- Storage: Local filesystem: `artifacts/<project_name>/`
- Logging: JSONL logs per iteration, local metrics JSON
- Testing: pytest, pytest-asyncio

---

## 2) Directory Structure (proposed)
```
app/
  cli/
    __init__.py
    main.py                  # Typer CLI entrypoint
  core/
    __init__.py
    settings.py              # env, model, thresholds
    llm_client.py            # OpenAI wrapper
    schemas.py               # Pydantic models (PRD/HLD/Critic/State)
    kb.py                    # KnowledgeBase loader + (optional) RAG
    exporter.py              # Markdown/diagram/log exporting
    memory.py                # State + JSONL logging helpers
    utils.py                 # validation, repair, timing, ids
  agents/
    __init__.py
    base.py                  # BaseAgent protocol
    prd_drafter.py
    product_critic.py
    hld_drafter.py
    architecture_critic.py
  orch/
    __init__.py
    workflow.py              # SK planner/graph orchestration
    gates.py                 # thresholds, iteration checks, approvals
artifacts/                  # <project_name>/ subfolders created at runtime
  <project_name>/
    prd.md
    hld.md
    diagrams/
      *.mmd, *.png
    logs/
      state.json
      prd_iterations.jsonl
      hld_iterations.jsonl
      scores.json
      issues.json
      decisions.json
data/
  templates/
    prd_drafter.tmpl.yaml
    product_critic.tmpl.yaml
    hld_drafter.tmpl.yaml
    architecture_critic.tmpl.yaml
  rubrics/
    prd.yaml
    hld.yaml
```

---

## 3) Configuration
- Environment: `.env` loaded by `settings.py`
  - `OPENAI_API_KEY`
  - `OPENAI_DRAFTER_MODEL` (default: `gpt-4o`)
  - `OPENAI_CRITIC_MODEL` (default: `gpt-4o-mini`)
  - `PRD_THRESHOLD=0.9`, `HLD_THRESHOLD=0.9`, `MAX_ITERS=3`
  - `ARTIFACTS_DIR=artifacts`

```python
# app/core/settings.py
from pydantic import BaseSettings

class Settings(BaseSettings):
    openai_api_key: str
    openai_drafter_model: str = "gpt-4o"
    openai_critic_model: str = "gpt-4o-mini"
    prd_threshold: float = 0.9
    hld_threshold: float = 0.9
    max_iters: int = 3
    artifacts_dir: str = "artifacts"

settings = Settings()  # loads from env/.env
```

---

## 4) Data Models (Pydantic v2)
```python
# app/core/schemas.py
from typing import List, Dict, Optional, Any
from enum import Enum
from pydantic import BaseModel, Field
from datetime import datetime

class Severity(str, Enum):
    low = "low"; medium = "medium"; high = "high"; critical = "critical"

class Issue(BaseModel):
    id: str
    severity: Severity
    suggestion: str
    category: Optional[str] = None

class CriticResponse(BaseModel):
    score: float = Field(ge=0.0, le=1.0)
    issues: List[Issue]
    delta_requests: List[str] = []

class PRDModel(BaseModel):
    prd: Dict[str, Any]
    render: Dict[str, str]  # {markdown}

class HLDModel(BaseModel):
    hld: Dict[str, Any]
    render: Dict[str, str]

class WorkflowState(BaseModel):
    project: str
    brief: str
    prd: Optional[Dict[str, Any]] = None
    hld: Optional[Dict[str, Any]] = None
    prd_score: Optional[float] = None
    hld_score: Optional[float] = None
    prd_iters: int = 0
    hld_iters: int = 0
    prd_approved: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
```

---

## 5) Knowledge Base
- Load YAML templates and rubrics from `data/`
- Optional: initialize a local ChromaDB for RAG over templates/examples

```python
# app/core/kb.py
class KnowledgeBase:
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.templates = self._load_templates()
        self.rubrics = self._load_rubrics()

    def _load_templates(self) -> Dict[str, Dict[str, Any]]: ...
    def _load_rubrics(self) -> Dict[str, Any]: ...

    def get_template(self, name: str) -> Dict[str, Any]:
        return self.templates[name]

    def get_rubric(self, name: str) -> Dict[str, Any]:
        return self.rubrics[name]
```

Template example (YAML):
```yaml
# data/templates/prd_drafter.tmpl.yaml
system: |
  You are a Senior Product Manager. Output valid JSON matching the PRD schema.
user: |
  Problem brief:
  {{ brief }}
  Context:
  {{ context }}
  Constraints:
  - Output must be valid JSON for PRDModel
```

---

## 6) LLM Client (OpenAI)
- Single method `generate(prompt: dict|str, model: str, temperature: float) -> str`
- Support for “JSON expected” prompting and output repair

```python
# app/core/llm_client.py
from openai import OpenAI
from .settings import settings

class LLMClient:
    def __init__(self):
        self.client = OpenAI(api_key=settings.openai_api_key)

    def generate(self, prompt: str, model: str, temperature: float = 0.7, max_tokens: int = 4096) -> str:
        resp = self.client.chat.completions.create(
            model=model,
            temperature=temperature,
            messages=[{"role":"user","content":prompt}],
            response_format={"type":"json_object"}
        )
        return resp.choices[0].message.content
```

---

## 7) Exporter (Artifacts & Diagrams)
- Ensure project directories exist: `artifacts/<project>/`
- Write Markdown (`prd.md`, `hld.md`)
- Write Mermaid sources under `diagrams/` and render with `mmdc` if available
- Append logs under `logs/`

```python
# app/core/exporter.py
from pathlib import Path
import subprocess, json
from .settings import settings

def ensure_dirs(project: str) -> dict:
    base = Path(settings.artifacts_dir) / project
    paths = {
        "base": base,
        "prd": base / "prd.md",
        "hld": base / "hld.md",
        "diagrams": base / "diagrams",
        "logs": base / "logs",
        "state": base / "logs" / "state.json",
    }
    for p in [paths["base"], paths["diagrams"], paths["logs"]]:
        p.mkdir(parents=True, exist_ok=True)
    return paths

def write_text(path: Path, content: str):
    path.write_text(content, encoding="utf-8")

def write_json(path: Path, obj: dict):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2))

def write_mermaid_and_render(path: Path, mermaid: str):
    path.write_text(mermaid, encoding="utf-8")
    png = path.with_suffix(".png")
    try:
        subprocess.run(["mmdc", "-i", str(path), "-o", str(png)], check=True)
    except Exception:
        # If mermaid-cli not available, keep .mmd only
        pass
```

---

## 8) Memory & State
- Append JSONL logs for iterations: `prd_iterations.jsonl`, `hld_iterations.jsonl`
- Maintain `state.json` with approval flag and scores

```python
# app/core/memory.py
import json
from pathlib import Path
from datetime import datetime

def append_jsonl(path: Path, obj: dict):
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"ts": datetime.utcnow().isoformat(), **obj}) + "\n")

def load_state(path: Path) -> dict:
    return json.loads(path.read_text()) if path.exists() else {}

def save_state(path: Path, state: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, ensure_ascii=False, indent=2))
```

---

## 9) Agents
### 9.1 BaseAgent contract
```python
# app/agents/base.py
from abc import ABC, abstractmethod
class BaseAgent(ABC):
    @abstractmethod
    def run(self, **kwargs) -> dict: ...
```

### 9.2 PRD Drafter
```python
# app/agents/prd_drafter.py
from ..core.llm_client import LLMClient
from ..core.schemas import PRDModel
from ..core.utils import validate_or_repair

class PRDDrafter:
    def __init__(self, llm: LLMClient, template: str):
        self.llm = llm; self.template = template

    def run(self, brief: str, kb_context: str = "") -> dict:
        prompt = self.template.replace("{{ brief }}", brief).replace("{{ context }}", kb_context)
        raw = self.llm.generate(prompt, model=settings.openai_drafter_model, temperature=0.7)
        return validate_or_repair(raw, PRDModel)
```

### 9.3 Product Critic
```python
# app/agents/product_critic.py
from ..core.schemas import CriticResponse
class ProductCritic:
    def __init__(self, llm: LLMClient, template: str):
        self.llm = llm; self.template = template

    def run(self, prd_json: dict, rubrics: dict) -> dict:
        prompt = self.template.replace("{{ prd }}", json.dumps(prd_json)).replace("{{ rubrics }}", json.dumps(rubrics))
        raw = self.llm.generate(prompt, model=settings.openai_critic_model, temperature=0.2)
        return validate_or_repair(raw, CriticResponse)
```

### 9.4 HLD Drafter and Architecture Critic
- Mirror PRD drafter and product critic patterns with `HLDModel` and HLD rubric

---

## 10) Orchestration (Semantic Kernel)
- Compose SK planner/graph with functions: draft → critique → apply_deltas → check_gate
- Maintain iteration counts and thresholds from `settings`
- Block HLD until `state.prd_approved == True`

Pseudo-code:
```python
# app/orch/workflow.py
from .gates import no_high_issues
from ..core.exporter import ensure_dirs, write_text
from ..core.memory import append_jsonl, load_state, save_state

def prd_loop(project: str, brief: str, kb, agents, paths):
    state = load_state(paths["state"]) or {"project": project, "brief": brief}
    for i in range(settings.max_iters):
        prd = agents.prd_drafter.run(brief, kb_context=kb.context())
        critique = agents.product_critic.run(prd, kb.get_rubric("prd"))
        append_jsonl(paths["logs"]/"prd_iterations.jsonl", {"iter": i, "score": critique["score"], "issues": critique["issues"]})
        if critique["score"] >= settings.prd_threshold and no_high_issues(critique):
            state["prd"], state["prd_score"] = prd, critique["score"]; break
        prd = apply_deltas(prd, critique["delta_requests"])  # util
    save_state(paths["state"], state)
    if state.get("prd"): write_text(paths["prd"], state["prd"]["render"]["markdown"])  # export
    return state
```

---

## 11) Gates & Delta Application
```python
# app/orch/gates.py

def no_high_issues(crit: dict) -> bool:
    return all(i.get("severity") not in ("high","critical") for i in crit.get("issues", []))

# app/core/utils.py
import json

def apply_deltas(doc: dict, delta_requests: list[str]) -> dict:
    # Heuristic: feed doc + deltas back to drafter prompt or directly patch if simple keys
    # For MVP, re-prompt the drafter with delta context
    return {**doc}

def validate_or_repair(raw: str, model) -> dict:
    try:
        return model.model_validate_json(raw).model_dump()
    except Exception:
        repaired = attempt_repair(raw)
        return model.model_validate_json(repaired).model_dump()

def attempt_repair(raw: str) -> str:
    # Simple heuristics: ensure closing braces, add missing keys with defaults
    return raw
```

---

## 12) CLI (Typer)
- Commands:
  - `start --project <name> --brief "..."` → runs PRD loop then waits for approval
  - `approve-prd --project <name>` → sets `prd_approved=true` in state.json
  - `status --project <name>` → prints scores/iterations/approval
  - `export --project <name>` → re-exports current artifacts

Pseudo-code:
```python
# app/cli/main.py
import typer
from ..orch.workflow import run_workflow, export_only, approve_prd, show_status

app = typer.Typer()

@app.command()
def start(project: str, brief: str):
    run_workflow(project, brief)

@app.command()
def approve_prd(project: str):
    approve_prd(project)

@app.command()
def status(project: str):
    show_status(project)

@app.command()
def export(project: str):
    export_only(project)

if __name__ == "__main__":
    app()
```

---

## 13) Observability (Local)
- JSONL iteration logs with timestamp and iteration index
- `scores.json` summarizes latest PRD/HLD scores
- `issues.json` aggregates unique issues across iterations
- CLI `status` prints a compact summary

---

## 14) Error Handling & Reliability
- Retry with exponential backoff on LLM errors
- Basic circuit-breaker per agent (open after N failures; cooldown)
- Strict JSON schema validation with auto‑repair round; fail fast with actionable errors if still invalid

Pseudo-code:
```python
async def with_retry(fn, attempts=3, base=0.8):
    for i in range(attempts):
        try: return await fn()
        except TransientError:
            await asyncio.sleep(base * (2**i))
    raise MaxRetriesExceeded()
```

---

## 15) Security & Privacy (Local)
- Redact obvious PII in prompts (emails, card numbers) via regex before sending to LLM
- Do not upload artifacts; keep local under `artifacts/<project>/`
- Store API key only in environment; never commit secrets

---

## 16) Testing Strategy
- Unit tests: schema validation, delta application, utils
- Integration tests: PRD loop convergence with mocked LLM, HLD loop gated by approval
- Golden files: ensure required headings in `prd.md` / `hld.md`
- Failure modes: invalid JSON repaired; if not, informative error

---

## 17) Acceptance Checklist (LLD → Implementation)
- PRD loop converges to ≥0.9 in ≤3 iterations on sample briefs (mocked LLM)
- HLD loop gated by `approve-prd` and converges similarly
- Files written under `artifacts/<project>/` (prd.md, hld.md, diagrams, logs)
- CLI UX is clear and self‑contained; no network services required

---

## 18) Example End‑to‑End Flow (Pseudo-code)
```python
def run_workflow(project: str, brief: str):
    paths = ensure_dirs(project)
    kb = KnowledgeBase()
    agents = Agents(LLMClient(), kb)
    state = prd_loop(project, brief, kb, agents, paths)
    if not state.get("prd") or not state.get("prd_score"):
        return  # present PRD to founder for review
    # Human gate
    if not (load_state(paths["state"]).get("prd_approved")):
        return  # wait for approve-prd CLI
    # HLD
    state = hld_loop(project, brief, kb, agents, paths)
    export_artifacts(state, paths)
```

This LLD aligns with the HLD: Semantic Kernel orchestration, OpenAI LLMs, local CLI execution, and per‑project storage under `artifacts/<project_name>/`.
