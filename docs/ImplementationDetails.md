# Implementation Details — Multi‑Agent PRD/HLD Generator (Local, Semantic Kernel, OpenAI)

This plan breaks the HLD into executable phases with tasks and sub-tasks. All outputs land in `artifacts/<project_name>/`. Orchestration uses Microsoft Semantic Kernel; LLMs are OpenAI.

---

## Phase 0 — Project Setup
- [x] Initialize repository scaffolding
  - [x] Create `app/` with `cli/`, `core/`, `agents/`, `orch/`
    - [x] `app/core/`: `settings.py`, `llm_client.py`, `schemas.py`, `kb.py`, `exporter.py`, `memory.py`, `utils.py`, `telemetry.py`
    - [x] `app/agents/`: `base.py`, `prd_drafter.py`, `product_critic.py`, `hld_drafter.py`, `architecture_critic.py`
    - [x] `app/orch/`: `workflow.py`, `gates.py`
  - [x] Create `data/templates/` and `data/rubrics/`
  - [x] Add `requirements.txt`, `.env.example`, `README.md`
- [x] Dependency setup
  - [x] Install Python 3.11, create venv
  - [x] Pin deps: `semantic-kernel`, `openai`, `pydantic`, `typer`, `pyyaml`, `rich`, `chromadb` (optional), `pytest`, `pytest-asyncio`, `opentelemetry-api`, `opentelemetry-sdk`, `opentelemetry-exporter-otlp`, `opentelemetry-instrumentation-logging`
- [x] Tooling
  - [x] Add `Makefile` with `setup`, `lint`, `test`, `start` targets
  - [x] Pre-commit hooks (optional)

---

## Phase 1 — Data Contracts, Rubrics, Templates
- [x] Define Pydantic models (`app/core/schemas.py`)
  - [x] [] `PRDModel` (prd object + render.markdown)
  - [x] [] `HLDModel` (hld object + render.markdown)
  - [x] [] `CriticResponse` (score, issues[{id,severity,suggestion}], delta_requests[])
  - [x] [] `WorkflowState` (project, brief, scores, iters, approval)
- [x] Author rubrics (`data/rubrics/prd.yaml`, `data/rubrics/hld.yaml`)
- [x] Author templates (`data/templates/*.tmpl.yaml`)
  - [x] PRD Drafter: system + user templates
  - [x] Product Critic: scoring + deltas
  - [x] HLD Drafter: structure + diagrams
  - [x] Architecture Critic: technical rubric
- [x] Validation utilities
  - [x] Strict JSON parse + auto-repair re-prompt

Pseudo-code (validation):
```python
def validate_or_repair(json_text, model):
    try:
        return model.model_validate_json(json_text).model_dump()
    except Exception:
        repaired = attempt_repair(json_text)
        return model.model_validate_json(repaired).model_dump()
```

---

## Phase 2 — Core Services
- [x] Settings (`app/core/settings.py`)
  - [x] Read `.env` for OpenAI keys, models, thresholds, artifacts dir
- [x] LLM Client (`app/core/llm_client.py`)
  - [x] `generate(prompt, model, temperature)` with `response_format=json_object`
- [x] Knowledge Base (`app/core/kb.py`)
  - [x] Load templates/rubrics from `data/`
  - [x] Optional RAG (Chroma) for future
- [x] Exporter (`app/core/exporter.py`)
  - [x] Ensure dirs under `artifacts/<project>/`
  - [x] Write `prd.md`, `hld.md`, `diagrams/*.mmd` (+PNG if `mmdc` exists), `logs/*.json`
- [x] Memory (`app/core/memory.py`)
  - [x] Append JSONL per iteration, maintain `state.json`
 - [x] Utils (`app/core/utils.py`)
  - [x] Delta application helper; JSON repair helpers; timing & ids
 - [x] Telemetry (`app/core/telemetry.py`)
  - [x] Initialize OpenTelemetry resource with service.name=`agentic-sdlc`
  - [x] Configure TracerProvider and MeterProvider
  - [x] Exporters: OTLP (env-driven) and Console as fallback
  - [x] Logging instrumentation with trace/span correlation (inject trace_id)

Pseudo-code (paths):
```python
def project_paths(project):
    base = Path("artifacts")/project
    return {"prd": base/"prd.md", "hld": base/"hld.md", "diagrams": base/"diagrams", "logs": base/"logs", "state": base/"logs"/"state.json"}
```

---

## Phase 3 — Agents: PRD Drafter
- [x] Draft PRD from brief + KB context → JSON + Markdown
- [x] Enforce schema and auto-repair
- [x] Handle exceptions and log failures

Pseudo-code:
```python
def draft_prd(brief, kb, memory):
    prompt = render_template("prd_drafter.tmpl.yaml", brief=brief, context=kb.context())
    raw = llm.generate(prompt, model=settings.openai_drafter_model, temperature=0.7)
    return validate_or_repair(raw, PRDModel)
```

---

## Phase 4 — Agent: Product Critic
- [x] Score PRD per rubric, produce issues + `delta_requests`
- [x] Low temperature (0.2–0.3) for stable scoring
- [x] Write iteration logs

Pseudo-code:
```python
def critique_prd(prd_json, rubrics):
    prompt = render_template("product_critic.tmpl.yaml", prd=prd_json, rubrics=rubrics)
    raw = llm.generate(prompt, model=settings.openai_critic_model, temperature=0.2)
    return validate_or_repair(raw, CriticResponse)
```

---

## Phase 5 — Orchestration (Semantic Kernel)
- [] Compose planner/graph functions with SK
  - [x] `draft_prd`, `critique_prd`, `apply_prd_deltas`
  - [x] `draft_hld`, `critique_hld`, `apply_hld_deltas`
  - [x] `persist_state`, `check_gate`
- [x] Enforce thresholds (0.9) and max iterations (3)
- [x] Persist artifacts and logs per step

Pseudo-code (PRD loop core):
```python
for i in range(settings.max_iters):
    prd = draft_prd(brief, kb, memory)
    crit = critique_prd(prd, prd_rubrics)
    log_iter("prd", i, crit)
    if crit["score"] >= 0.9 and no_high_or_critical(crit):
        state["prd"], state["prd_score"] = prd, crit["score"]; break
    prd = apply_deltas(prd, crit["delta_requests"])  # re-prompt drafter with delta context
else:
    state["status"] = "needs_human_intervention"
```

---

## Phase 6 — Human Approval Gate (CLI)
- [x] CLI to present PRD summary and prompt approval
- [x] Command: `approve-prd --project <name>` → sets `prd_approved=true` in `state.json`
- [x] Orchestration must check approval before HLD starts

Pseudo-code:
```python
def approve_prd(project):
    st = load_state(paths["state"])
    st["prd_approved"] = True
    save_state(paths["state"], st)
```

---

## Phase 7 — Agents: HLD Drafter & Architecture Critic
- [x] HLD Drafter uses PRD + brief + KB; emits Markdown + diagrams
- [x] Architecture Critic mirrors Product Critic (score + deltas)
- [x] Up to 3 iterations, threshold 0.9, persist logs

Pseudo-code:
```python
for i in range(settings.max_iters):
    hld = draft_hld(brief, prd, kb, memory)
    crit = critique_hld(hld, hld_rubrics)
    log_iter("hld", i, crit)
    if crit["score"] >= 0.9 and no_high_or_critical(crit):
        state["hld"], state["hld_score"] = hld, crit["score"]; break
    hld = apply_deltas(hld, crit["delta_requests"])  # re-prompt drafter with delta context
```

---

## Phase 8 — Export & Diagrams
- [x] Write `artifacts/<project>/prd.md`, `hld.md`
- [x] Create `diagrams/*.mmd` and render to PNG if `mmdc` is present
- [] Write `scores.json`, `issues.json`, `decisions.json`, `state.json`

Pseudo-code:
```python
write_text(paths["prd"], prd["render"]["markdown"])
write_text(paths["hld"], hld["render"]["markdown"])
write_mermaid_and_render(paths["diagrams"]/"components.mmd", hld["diagrams"]["mermaid"]["component"]) 
```

---

## Phase 9 — CLI Application
- [x] Typer commands
  - [x] `start --project <name> --brief "..."` (runs PRD loop, waits for approval)
  - [x] `approve-prd --project <name>` (sets approval)
  - [x] `status --project <name>` (reads logs, prints summary)
  - [x] `export --project <name>` (re-exports artifacts)

---

## Phase 10 — Observability (Local)
- [] OpenTelemetry setup
  - [] Traces: create spans for workflow phases and agent calls
  - [] Metrics: counters/histograms for iterations, durations, errors
  - [] Logs: correlate Python logging records with current span/trace ids
- [x] JSONL iteration logs with timestamps (kept for simple local debugging)
- [] `scores.json` latest scores; `issues.json` unique issues
- [x] CLI `status` aggregates and prints

Pseudo-code (OTel init):
```python
from opentelemetry import trace, metrics
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.exporter.otlp.proto.http.metric_exporter import OTLPMetricExporter

def init_otel(service_name: str = "agentic-sdlc"):
    resource = Resource.create({"service.name": service_name})
    # Tracing
    tracer_provider = TracerProvider(resource=resource)
    tracer_provider.add_span_processor(BatchSpanProcessor(ConsoleSpanExporter()))
    tracer_provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))  # respects OTEL_EXPORTER_OTLP_ENDPOINT
    trace.set_tracer_provider(tracer_provider)
    # Metrics
    meter_provider = MeterProvider(resource=resource, metric_readers=[])
    # Optionally add OTLPMetricExporter via PeriodicExportingMetricReader
    metrics.set_meter_provider(meter_provider)
```

Pseudo-code (instrumentation):
```python
tracer = trace.get_tracer("workflow")
meter = metrics.get_meter("workflow")

agent_duration = meter.create_histogram("agent_duration_ms")
agent_errors = meter.create_counter("agent_errors_total")
iterations = meter.create_counter("iterations_total")

def run_agent(name: str, fn, *args, **kwargs):
    with tracer.start_as_current_span(f"agent.{name}") as span:
        t0 = time.perf_counter()
        try:
            result = fn(*args, **kwargs)
            return result
        except Exception as e:
            agent_errors.add(1, {"agent": name})
            span.record_exception(e)
            span.set_status(Status(StatusCode.ERROR))
            raise
        finally:
            agent_duration.record((time.perf_counter()-t0)*1000.0, {"agent": name})

def prd_loop(...):
    with tracer.start_as_current_span("phase.prd_loop"):
        for i in range(settings.max_iters):
            iterations.add(1, {"phase": "prd"})
            ...
```

Pseudo-code (log correlation):
```python
import logging
from opentelemetry.instrumentation.logging import LoggingInstrumentor
LoggingInstrumentor().instrument(set_logging_format=True)
# Logging formatter will include trace_id/span_id when a span is active
```

---

## Phase 15 — Security & Privacy (Local)
- [x] PII redaction in prompts/logging
  - [x] Regex masks for emails, credit card patterns, SSNs (extendable)
  - [x] Ensure redaction before any LLM call and before writing logs
- [x] Secrets management
  - [x] Read OpenAI keys from env; never log keys or raw headers
  - [x] Sanitize exception messages before logging
- [x] Local-only storage
  - [x] Keep all artifacts under `artifacts/<project>/`; no external uploads
  - [x] Optional: checksum artifacts for integrity

Pseudo-code (PII redaction):
```python
PII_PATTERNS = [
    r"\b[0-9]{13,16}\b",                # simple card numbers
    r"\b[0-9]{3}-[0-9]{2}-[0-9]{4}\b", # SSN
    r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
]

def redact_pii(text: str) -> str:
    redacted = text
    for pat in PII_PATTERNS:
        redacted = re.sub(pat, "[REDACTED]", redacted)
    return redacted

def safe_prompt(prompt: str) -> str:
    return redact_pii(prompt)
```

---

## Phase 11 — Reliability & Error Handling
- [] Retry policy (exponential backoff) for LLM
- [] Circuit breaker per agent (open after N failures; cooldown)
- [x] JSON validation + repair; fail fast if unrecoverable

Pseudo-code:
```python
async def with_retry(fn, attempts=3, base=0.8):
    for i in range(attempts):
        try: return await fn()
        except TransientError: await asyncio.sleep(base*(2**i))
    raise MaxRetriesExceeded()
```

---

## Phase 12 — Testing
- [x] Unit tests: models, utils (validation/repair), delta application
- [x] Integration: PRD loop to threshold with mocked LLM; HLD loop gated by approval
- [] Golden files: basic heading checks for `prd.md` and `hld.md`
- [x] Negative tests: malformed JSON → repair path

---

## Phase 13 — Acceptance Criteria
- [x] PRD reaches ≥0.9 within ≤3 iterations (sample briefs)
- [x] HLD reaches ≥0.9 within ≤3 iterations after approval
- [x] All outputs under `artifacts/<project>/...`
- [x] CLI flows usable end‑to‑end on a local machine

---

## Phase 14 — Stretch Goals (Optional)
- [] Consistency checker (trace PRD → HLD requirements)
- [] Domain template packs and switchable KB
- [] Cached prompts/responses to speed re-runs

---

## End‑to‑End Outline (Pseudo-code)
```python
def run_workflow(project, brief):
    paths = ensure_dirs(project)
    kb = KnowledgeBase()
    state = prd_loop(project, brief, kb, agents, paths)
    if not state.get("prd") or not state.get("prd_score"): return
    if not load_state(paths["state"]).get("prd_approved"): return
    state = hld_loop(project, brief, kb, agents, paths)
    export_all(state, paths)
```

