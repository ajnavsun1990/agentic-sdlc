# Testing Strategy — Multi‑Agent PRD/HLD Generator (Local, Semantic Kernel, OpenAI)

Scope: Validate local CLI workflows, agent outputs, orchestration gates, storage under `artifacts/<project_name>/`, and robustness.

---

## 1) Test Categories
- Unit Tests: models, utils, exporters, kb loaders, gates
- Integration Tests: PRD loop, HLD loop with human gate, export pipeline
- End‑to‑End (E2E): CLI `start` → `approve-prd` → `export` with mocked LLM
- Non‑Functional: performance smoke, resilience (retry), basic privacy redaction

---

## 2) Test Matrix (Detailed Cases)

### 2.1 Models & Validation
- PRDModel
  - Accepts full valid JSON with all mandatory fields
  - Rejects malformed JSON; repair brings it to valid
  - Missing sections trigger repair; if unrecoverable, clear error
- HLDModel
  - Accepts valid components/diagrams/policies/ops; rejects malformed
  - Mermaid text present when diagrams specified
- CriticResponse
  - Score within [0,1]; issues have id+severity; delta_requests is list
- WorkflowState
  - Default counters 0; approval false; timestamps present

### 2.2 Utils & Gates
- JSON repair
  - Minor bracket/quote fixes result in valid models
  - Unrepairable JSON raises explicit error with guidance
- Delta application
  - Simple key deltas applied; complex deltas cause re‑prompt path
- Gates
  - `no_high_or_critical` correctly filters issues
  - Threshold checks enforce 0.9 gating logic

### 2.3 Knowledge Base
- Template loading
  - Loads all `.tmpl.yaml` without error; required keys exist (system/user)
- Rubric loading
  - PRD/HLD rubric weights sum to ~1.0; keys match rubric items

### 2.4 Exporter
- Directory creation
  - Creates `artifacts/<project>/`, `diagrams/`, `logs/`
- Markdown outputs
  - Writes `prd.md` and `hld.md` with non‑empty content
- Mermaid/PNG
  - Writes `.mmd`; renders PNG when `mmdc` available; degrades gracefully when absent
- Logs
  - Appends to `prd_iterations.jsonl` and `hld_iterations.jsonl`
  - Updates `state.json` consistently

### 2.5 LLM Client (Mocked)
- Returns JSON string; honors temperature parameter
- Failure modes
  - Timeout → retried with backoff
  - Non‑JSON → repair path invoked

### 2.6 PRD Drafter (Mocked LLM)
- Produces PRD JSON with required sections
- On invalid JSON, retries + repair path
- Writes PRD markdown to artifacts via export pipeline (integration)

### 2.7 Product Critic (Mocked LLM)
- Returns deterministic scores with low temp
- Issues include severity; delta_requests atomic and actionable
- Threshold logic routes to gap‑fill when < 0.9

### 2.8 Orchestration — PRD Loop
- Converges in ≤3 iterations with mocked increasing scores
- Stops early when ≥0.9 and no high/critical issues
- After 3 failed iterations, marks `needs_human_intervention`
- Logs each iteration with score and issues

### 2.9 Human Gate
- `approve-prd` sets approval; HLD does not start without it
- `status` shows pending approval state

### 2.10 HLD Drafter & Architecture Critic (Mocked LLM)
- HLD generated using PRD context
- Architecture Critic enforces rubric, returns deltas
- Converges in ≤3 iterations with mocked scores

### 2.11 Export Pipeline (Integration)
- Writes PRD/HLD markdown and diagrams
- Creates logs: scores.json, issues.json, decisions.json, state.json
- Respects per‑project directory layout

### 2.12 CLI End‑to‑End (Mocked LLM)
- `start` produces PRD and waits for approval
- `approve-prd` allows HLD to proceed
- `export` writes all artifacts
- `status` summarizes scores, iterations, and pending approvals

### 2.13 Non‑Functional
- Performance smoke: typical brief completes PRD loop in <5 min (mocked fast)
- Reliability: transient LLM failures retried; circuit breaker opens after N failures
- Privacy: PII redaction masks emails/CC numbers in prompts

---

## 3) Test Data & Fixtures
- Sample briefs: short, medium, ambiguous
- Template stubs: minimal PRD/HLD JSON skeletons
- Mock LLM responses: sequences of improving scores, invalid JSON, timeouts
- File system sandbox under a temp `artifacts/test-<uuid>/`

---

## 4) Pseudocode Snippets

### 4.1 Mocked LLM Fixture
```python
@pytest.fixture
def mocked_llm_ok():
    class M:
        def generate(self, prompt, model, temperature=0.7, max_tokens=4096):
            return json.dumps({"prd": {"vision": "ok"}, "render": {"markdown": "# PRD"}})
    return M()
```

### 4.2 Iteration Convergence Test
```python
scores = iter([0.72, 0.85, 0.92])

def mock_critic(prd, rubrics):
    return {"score": next(scores), "issues": [], "delta_requests": ["Add exceptions"]}

state = run_prd_loop(mock_drafter, mock_critic)
assert state["prd_score"] >= 0.9
assert state["prd_iters"] <= 3
```

### 4.3 Human Gate Test
```python
start(project, brief)
assert status(project)["prd_approved"] is False
approve_prd(project)
assert status(project)["prd_approved"] is True
```

---

## 5) Test Implementation Checklist

### Unit Tests
- [] Schemas: PRDModel, HLDModel, CriticResponse, WorkflowState
- [] Utils: validate_or_repair (valid, repaired, unrecoverable)
- [] Gates: no_high_or_critical, threshold checks
- [] Exporter: ensure_dirs, write_text/json, mermaid render fallback
- [] KB: load templates/rubrics and shape validation
- [] LLM Client: parameter pass-through; error handling

### Integration Tests
- [] PRD Drafter: produces valid PRD; repairs invalid JSON; logs iteration
- [] Product Critic: deterministic scoring; delta_requests shape
- [] PRD Loop: converges ≤3; logs scores and issues; sets needs_human when not
- [] Human Gate: blocks HLD until approval; status reflects approval
- [] HLD Drafter: uses PRD context; emits diagrams; exports markdown
- [] Architecture Critic: rubric enforcement; deltas
- [] HLD Loop: converges ≤3; logs; exports
- [] Export Pipeline: writes md, diagrams, logs; respects artifacts/<project>

### End‑to‑End (Mocked LLM)
- [] CLI `start` → waits for approval with PRD present
- [] CLI `approve-prd` → flips state and allows HLD
- [] CLI `export` → writes all artifacts
- [] CLI `status` → prints concise summary

### Non‑Functional
- [] Performance smoke: PRD loop under time budget (mocked)
- [] Reliability: retry and circuit-breaker behavior
- [] Privacy: PII redaction in prompt path

---

## 6) Coverage & Quality Goals
- Unit coverage ≥ 80% of core modules
- Integration coverage of both loops and export path
- Zero flakey tests: use deterministic fixtures for critics
- Linting and type checks must pass (if enabled)

---

## 7) Execution Plan
- [] Create `tests/unit/`, `tests/integration/`, `tests/e2e/`
- [] Add fixtures for sandboxed artifacts directory
- [] Add LLM mocks for common patterns (ok, invalid JSON, timeout)
- [] Wire CI (optional local runner) to execute on commit

