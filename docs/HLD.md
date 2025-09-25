# High Level Design — Multi‑Agent PRD/HLD Generator (Founders, Cross‑Domain)

---

## 1) Overview
A multi‑agent system that takes a founder’s problem statement, generates a PRD, routes it through a Product Critic for up to 3 iterations (target ≥0.9), requires human approval, then generates an HLD routed through an Architecture Critic (again ≤3 iterations, ≥0.9). Outputs Markdown artifacts and diagrams, plus machine‑readable JSON logs for traceability.

---

## 2) Architecture (Components)

```mermaid
graph TD
  ORCH[Orchestrator / State Machine]
  PRD[PRD Drafter]
  PCRIT[Product Critic]
  HUMAN[Human Approval Gate]
  HLD[HLD Drafter]
  ACRIT[Architecture Critic]
  KB[(Knowledge Base)]
  MEM[(Project Memory)]
  EXP[Exporter]

  ORCH-->PRD
  PRD-->PCRIT
  PCRIT-->PRD
  PRD-->HUMAN
  HUMAN--Approved-->HLD
  HLD-->ACRIT
  ACRIT-->HLD
  HLD-->EXP

  ORCH-->KB
  ORCH-->MEM
  PRD-->KB
  HLD-->KB
  PCRIT-->MEM
  ACRIT-->MEM
  EXP-->MEM
```

Key responsibilities:
- Orchestrator (Semantic Kernel): drives phases, applies gates, enforces max iterations (3) and thresholds (0.9), persists state.
- PRD Drafter: drafts PRD Markdown + JSON per schema.
- Product Critic: scores PRD, returns issues and delta requests.
- Human Gate: explicit approval to proceed to HLD.
- HLD Drafter: produces HLD Markdown + diagrams (Mermaid) + JSON.
- Architecture Critic: scores HLD, returns issues and deltas.
- Knowledge Base: templates, rubrics, domain inserts (cross‑domain packs).
- Project Memory: decisions, issues, scores; vector + JSON history.
- Exporter: writes artifacts (md, mmd/png) and logs under `artifacts/<project_name>/`.

---

## 3) Workflow (State Machine)

```mermaid
stateDiagram-v2
  [*] --> Intake
  Intake --> DraftPRD
  DraftPRD --> CritiquePRD
  CritiquePRD --> GapFillPRD: score < 0.9 AND iters < 3
  GapFillPRD --> CritiquePRD
  CritiquePRD --> PRDApproval: score >= 0.9
  PRDApproval --> DraftHLD: human_approved == true
  DraftHLD --> CritiqueHLD
  CritiqueHLD --> GapFillHLD: score < 0.9 AND iters < 3
  GapFillHLD --> CritiqueHLD
  CritiqueHLD --> Export: score >= 0.9
  Export --> [*]
```

Stopping conditions:
- Threshold met (≥0.9) and no high/critical issues.
- Or max 3 iterations reached (route to “Needs human intervention”).

---

## 4) Data Contracts (summaries)
- PRD JSON (excerpt): vision, persona, scope, journeys, exceptions, metrics, monitoring, risks, ai_capabilities, render.markdown.
- HLD JSON (excerpt): components, diagrams.mermaid, policies, slos, ops.dr, render.markdown.
- Critic response: { score, issues[{id,severity,suggestion}], delta_requests[] }.

All agent outputs validated against schemas; on invalid JSON re‑prompt with repair.

---

## 5) Diagrams

Component diagram is embedded above. Example sequence for PRD loop:

```mermaid
sequenceDiagram
  participant U as Founder
  participant ORCH as Orchestrator
  participant PRD as PRD Drafter
  participant PCRIT as Product Critic
  U->>ORCH: Submit problem statement
  ORCH->>PRD: Draft PRD v1
  PRD-->>ORCH: PRD v1 (md+json)
  ORCH->>PCRIT: Critique PRD v1
  PCRIT-->>ORCH: score/issues/deltas
  ORCH->>PRD: Apply deltas and re‑draft (≤3)
  ORCH->>U: Present PRD for approval
```

---

## 6) Non‑Functional Requirements
- Reliability: idempotent steps, persisted state, retry with backoff for LLM calls.
- Performance (MVP): PRD ≤5 min; full PRD→HLD ≤15 min.
- Security: redact PII in prompts; encrypt at rest/in transit.
- Observability: metrics per agent; iteration counts; structured logs with trace IDs.
- Extensibility: plug‑in KB packs per domain; add future auditors (privacy, consistency).

---

## 7) Interfaces (local CLI, no service)
- Run: `python -m app.run start --brief "<problem statement>"`
- Status: `python -m app.run status --project-id <id>` (reads local state/logs)
- Approve PRD (human gate): `python -m app.run approve-prd --project-id <id>`
- Export artifacts: `python -m app.run export --project-id <id>`
  - Outputs to: `artifacts/<project_name>/` (e.g., `artifacts/my-startup/`)

---

## 8) Tech Choices (localized)
- Runtime: Python 3.11.
- Orchestration: Microsoft Semantic Kernel planner (function calling + step-wise planner).
- Execution: Local CLI (Typer/Click); no web service.
- LLM: OpenAI (gpt‑4/4o/mini as configured) via thin client; low temp for critics, moderate for drafters.
- KB: ChromaDB (local) for RAG; template/rubric YAML files on disk.
- Diagrams: Mermaid CLI for PNG/SVG.
- Storage: local filesystem only with per‑project directories:
  - `artifacts/<project_name>/prd.md`
  - `artifacts/<project_name>/hld.md`
  - `artifacts/<project_name>/diagrams/*.mmd|.png`
  - `artifacts/<project_name>/logs/*.json`
- Tests: pytest + pytest‑asyncio.
- Packaging: Optional virtualenv/uv; containers not required.

---

## 9) Risks & Mitigations
- LLM variability → strict schemas, repair prompts, low‑temp critics, caching.
- Ambiguous briefs → prompt for targeted clarifications automatically.
- Timeouts → exponential backoff, circuit breaker per agent.

---

## 10) How to Build (step‑by‑step)
1. Schemas & rubrics
   - Define PRD/HLD JSON schemas, critic rubric weights, severity taxonomy.
2. Core services
   - Implement `LLMClient`, `KnowledgeBase` (templates + RAG), `MemoryStore` (JSON + vector), `Exporter`.
3. Agents
   - PRD Drafter (outputs valid PRD JSON + Markdown), Product Critic (stable scoring, delta_requests).
   - HLD Drafter (Markdown + Mermaid), Architecture Critic (scoring, deltas).
4. Orchestrator
   - Implement Semantic Kernel planner/graph with iteration counters and gates (0.9, max 3).
   - Persist local state and decisions per iteration; add repair on invalid JSON.
5. Human gate
   - Provide CLI approval command (`approve-prd`) or accept a local approval file (e.g., `approvals/<id>.approved`); block HLD until approved.
6. Export & diagrams
   - Write `artifacts/<project_name>/prd.md`, `artifacts/<project_name>/hld.md`, `artifacts/<project_name>/diagrams/*.mmd|.png`, and `artifacts/<project_name>/logs/*.json`; zip bundle later.
7. Observability
   - Metrics: per‑agent duration/success/error; iterations; score trend; logs with correlation IDs.
8. Tests
   - Unit tests for agent contracts and schema validation; integration test full loop with mocks.
9. Packaging
   - Local-only: provide `Makefile`/CLI scripts and requirements.txt; containers and CI are optional follow-ups.

Deliver this in thin vertical slices: PRD loop first (draft→critic→iterate→approve), then add HLD loop, then polish export/observability.

