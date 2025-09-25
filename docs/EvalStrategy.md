# Evaluation Strategy — Multi‑Agent PRD/HLD Generator (Local, Semantic Kernel, OpenAI)

This document defines how we evaluate the system’s output quality, process reliability, and operational performance. It is designed for local runs with OpenAI models and per‑project artifacts under `artifacts/<project_name>/`.

---

## 1) Objectives and Scope
- Ensure PRD and HLD meet or exceed quality thresholds (≥0.9) consistently in ≤3 iterations.
- Validate process quality (schema validity, iteration efficiency, gate correctness).
- Verify consistency/traceability from PRD → HLD.
- Confirm security/privacy guardrails in prompts and artifacts.
- Track regressions across versions and datasets.

---

## 2) Evaluation Dimensions

### 2.1 Document Quality (Content)
- PRD rubric (weights): completeness (0.2), clarity (0.15), persona fit (0.1), measurability (0.15), feasibility (0.15), compliance (0.15), AI hooks (0.1).
- HLD rubric (weights): reliability/SLOs (0.2), security/privacy (0.2), scalability/cost (0.15), performance/mobile (0.15), operability/DR (0.15), testability (0.15).

Outputs:
- Overall scores [0–1] per document.
- Section coverage metrics (e.g., % required sections present and non‑empty).

### 2.2 Process Quality
- JSON validity rate (first‑pass, after repair).
- Convergence rate (≥0.9 within ≤3 iterations).
- Average iterations to pass gate (PRD and HLD separately).
- Gate correctness (HLD gated on PRD approval only).

### 2.3 Consistency & Traceability
- Mapping PRD requirements → HLD components (coverage ≥ X%).
- Unimplemented requirements (target 0 high, ≤ N low).
- Orphan components (target 0).

### 2.4 Security, Privacy & Governance
- Prompt redaction efficacy (no raw emails/credit cards leaked).
- Model usage policy (OpenAI) adhered (e.g., zero PII leakage in logs).
- Artifact integrity (export completeness; checksum optional).

### 2.5 Robustness & Reliability
- Retry success rate for transient errors.
- Circuit breaker open events (should trend to zero in steady state).
- Determinism for critics (low variance at fixed seeds/temps).

### 2.6 Performance (Local)
- Time to PRD (≤ 5 minutes typical brief, mocked/fast path in CI).
- Time PRD→HLD end‑to‑end (≤ 15 minutes typical brief, mocked in CI).

---

## 3) Datasets & Fixtures
- Synthetic Briefs: short, medium, long, ambiguous; include domain diversity.
- Golden PRD/HLD Examples: minimal but valid structures for schema checks.
- Adversarial Cases: missing context, conflicting requirements, noisy inputs.
- Privacy Cases: seeded PII tokens to verify redaction.

Dataset organization:
```
data/evals/
  briefs/
    short/*.txt
    medium/*.txt
    hard/*.txt
  golden/
    prd_skeleton.json
    hld_skeleton.json
  adversarial/
    ambiguity/*.txt
    pii/*.txt
```

---

## 4) Scoring Methodology

### 4.1 Model‑as‑Judge (MAJ) with Calibration
- Use Product Critic and Architecture Critic (low temperature) to score.
- Calibrate critics on a small human‑rated set; adjust rubrics/templates to align.
- Track inter‑rater reliability on the calibration set (Cohen’s κ ≥ 0.6 target).

### 4.2 Heuristic & Structural Checks
- Mandatory section presence and non‑empty checks.
- Regex or structural validations for metrics/diagrams fields.
- Traceability: presence of PRD requirement IDs referenced in HLD.

### 4.3 Aggregate Score
- For each doc: critic overall score.
- For each run: min(PRD, HLD) used for readiness.
- Process multipliers (optional): penalize missing approvals, schema failures.

Acceptance (per HLD):
- PRD score ≥ 0.9, HLD score ≥ 0.9, no high/critical issues, ≤3 iterations each, PRD approved before HLD.

---

## 5) Evaluation Protocols

### 5.1 Offline (Development) Eval
- Run on a fixed set of briefs with mocked LLM (deterministic) to verify plumbing.
- Then run with real LLM on a small sampled set; store artifacts under `artifacts/evals/<run_id>/`.

### 5.2 Pre‑Release Quality Gates
- Gate 1 (Plumbing): ≥ 99% JSON validity; zero crashes.
- Gate 2 (Content): ≥ 80% of briefs pass thresholds in ≤3 iterations.
- Gate 3 (Traceability): ≥ 90% PRD requirements mapped; 0 orphan components.
- Gate 4 (Privacy): 0 PII leaks in prompts/logs/artifacts on seeded tests.

### 5.3 Continuous (Local Regression Tracking)
- Keep last K eval runs; compare pass rates and medians (iterations, scores).
- Flag regressions exceeding MDE (e.g., −5% pass rate drop).

---

## 6) Statistical Rigor & Variance Control
- Seeds & Temperature: critics at low temp (0.2–0.3); set seed where supported.
- Sample Size: ≥ 30 briefs per tier for CI‑like local benchmarking.
- Confidence: report Wilson interval for pass rates.
- Report medians and IQR for iteration counts and times.

---

## 7) Tooling & Automation

### 7.1 CLI
- `python -m app.eval run --dataset data/evals/briefs` → executes evals.
- `python -m app.eval report --run-id <id>` → generates Markdown summary.

### 7.2 Storage
- Results under `artifacts/evals/<run_id>/`:
```
artifacts/evals/<run_id>/
  summary.json             # aggregates (pass rates, medians)
  summary.md               # human‑readable report
  cases/
    <case_id>/
      prd.md
      hld.md
      logs/*.jsonl
      scores.json
      issues.json
      traceability.json
```

### 7.3 Metrics Tracked (per run)
- Pass/Fail per brief (per phase), with reasons.
- Scores (PRD/HLD), iterations used, JSON validity attempts.
- Traceability coverage, orphan count.
- Redaction checks (PII presence).
- Timing per phase and total.

---

## 8) Reporting
- Markdown report with:
  - Overview: dataset, model versions, settings.
  - Tables: pass rates, median iterations/time, average scores.
  - Histograms: score distribution (optional).
  - Failures: top issue categories and examples.
- JSON summary for programmatic gates.

---

## 9) Governance & Privacy Eval
- PII Detection:
  - Run seeded PII briefs; assert no raw PII appears in prompts, logs, artifacts.
- Consent/Retention (local): ensure no external storage; artifacts confined to local.
- Vendor Policy: verify model usage adheres to OpenAI terms; no disallowed content.

---

## 10) Failure Analysis & Continuous Improvement
- Bucket failures: schema errors, low completeness, traceability gaps, privacy flags.
- Root cause analysis with links to artifacts.
- Create prompt deltas/rubric adjustments; re‑run on failed cases.
- Maintain an “improvement backlog” per failure bucket.

---

## 11) Release Criteria
- Plumbing: JSON validity ≥ 99%; zero critical errors.
- Quality: ≥ 80% pass rate across dataset; PRD/HLD both ≥ 0.9 where passed.
- Traceability: ≥ 90% requirement coverage; 0 orphans.
- Privacy: 0 PII leaks; redaction efficacy 100% on seeded tests.
- Performance: median iterations ≤ 2 per phase on typical briefs (target).

---

## 12) Pseudocode — Eval Harness
```python
def run_eval(dataset_dir: str, run_id: str):
    results = []
    for case in load_briefs(dataset_dir):
        project = f"eval-{run_id}-{case.id}"
        start(project, case.brief)               # runs PRD loop only
        approve_prd(project)                     # auto‑approve for eval
        continue_hld(project)                    # run HLD loop
        metrics = collect_metrics(project)       # scores, iterations, validity
        trace = compute_traceability(project)    # map PRD→HLD
        privacy = check_redaction(project)       # PII scan
        results.append({"id": case.id, **metrics, **trace, **privacy})
    write_summary(run_id, results)
    write_markdown_report(run_id, results)
```

---

## 13) Responsibilities
- Owner: Engineering (agents, orchestration) and PM (rubrics) co‑own.
- Review: Weekly evaluation run; review failures and backlog items.

---

## 14) Open Questions
- Minimum dataset size for reliable gating at local scale?
- Desired domain weighting (cross‑domain vs founder primary verticals)?
- Should we preserve complete eval artifacts for comparison across runs (disk budget)?

