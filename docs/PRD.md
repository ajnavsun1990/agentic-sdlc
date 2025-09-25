# PRD — Multi‑Agent System for Automated PRD & HLD with Critic‑in‑the‑Loop (Founders, Cross‑Domain)

---

## 1) Vision
Build a founder‑friendly, cross‑domain agentic system that converts a problem statement into a high‑quality Product Requirements Document (PRD) and a High‑Level Design (HLD) using iterative, critic‑in‑the‑loop validation. Optimize for speed to clarity, repeatability, and governance so founders can go from idea to actionable build specs in minutes.

---

## 2) Goals and Non‑Goals

**Goals**
- Generate a complete PRD in Markdown from a founder’s brief, within minutes.
- Generate a complete HLD after PRD approval, including diagrams.
- Use critic agents to iterate up to 3 cycles per phase until quality ≥ 0.9.
- Enforce human‑in‑the‑loop: founder approval required to pass PRD gate before HLD starts.
- Maintain traceability from PRD requirements to HLD components.

**Non‑Goals (MVP)**
- Low‑level implementation details (DB DDL, Terraform, service code).
- Cost modeling and detailed capacity sizing.
- Full UI wireframes or UX copy libraries.

---

## 3) Primary Persona
- **Founder / Co‑founder**: Needs fast, clear product and architecture docs to align a team, pitch, or kick off engineering.
  - Needs: Speed, clarity, actionable outputs, minimal setup.
  - Pain points: Blank‑page problem, inconsistent quality, hard to verify completeness.

---

## 4) Scope

**In Scope (MVP)**
- Intake of free‑text problem statement and optional context links.
- PRD drafting (Markdown + JSON structure for machine‑readability).
- PRD critic loop (≤3 iterations, target score ≥0.9) producing actionable deltas.
- Human approval gate to start HLD.
- HLD drafting (Markdown + JSON) with component and sequence diagrams (Mermaid).
- HLD critic loop (≤3 iterations, target score ≥0.9).
- Export of artifacts (Markdown + diagrams) and JSON logs (scores, issues, decisions).

**Out of Scope (MVP)**
- Code generation, infrastructure provisioning, or deployment plans.
- Enterprise SSO/MFA and multi‑tenant controls.

---

## 5) User Journeys

1) Founder provides problem statement → System drafts PRD v1 → Product Critic scores and proposes deltas → System applies deltas and re‑drafts (≤3 iterations or until score ≥0.9) → Founder reviews and approves PRD.
2) On PRD approval → System drafts HLD v1 → Architecture Critic scores and proposes deltas → System applies deltas and re‑drafts (≤3 iterations or until score ≥0.9) → Founder reviews and approves HLD → Export artifacts.

---

## 6) PRD Content Requirements (Markdown Output)
- Vision and product positioning.
- Primary persona and needs.
- Scope: in‑scope vs. out‑of‑scope.
- User journeys and key flows.
- Exception/failure flows and UX fallbacks.
- Success metrics (quantified) and acceptance criteria.
- Monitoring signals to operationalize metrics.
- Risks and mitigations.
- AI capabilities (if any): prompting, evaluation hooks, guardrails.

---

## 7) HLD Content Requirements (Generated after PRD Approval)
- Component diagram (Mermaid) and component descriptions.
- Key sequence diagrams for critical flows.
- Policies/constraints (security, privacy hooks, governance, rollout).
- SLOs (latency, reliability) with monitoring plan.
- DR/backup approach (RPO/RTO targets).
- Operability: logging, metrics, tracing, runbooks (high‑level).
- Testability: unit/integration/e2e strategy (high‑level).

---

## 8) Critic Loops and Quality Gates
- Iteration limit: **3** per phase (PRD, then HLD).
- Target quality threshold: **0.9** overall rubric score.
- PRD critic rubric (weights): completeness (0.2), clarity (0.15), persona fit (0.1), measurability (0.15), feasibility (0.15), compliance (0.15), AI hooks (0.1).
- HLD critic rubric (weights): reliability/SLOs (0.2), security/privacy (0.2), scalability/cost (0.15), performance/mobile (0.15), operability/DR (0.15), testability (0.15).
- Stop condition: score ≥ threshold and no high/critical issues OR max iterations hit.
- Human‑in‑the‑loop: founder approval required to pass PRD gate before HLD starts.

---

## 9) Success Metrics (Product)
- ≥90% of generated PRDs/HLDs pass threshold within ≤3 iterations.
- Median time to PRD ≤5 minutes; PRD→HLD end‑to‑end ≤15 minutes.
- Founder satisfaction ≥4.5/5 for clarity and usefulness.

---

## 10) Monitoring & Observability (MVP)
- Track per‑agent latency, success/failure, and retries.
- Track per‑iteration scores and convergence time.
- Emit structured logs with correlation IDs.

---

## 11) Risks & Mitigations
- LLM variability → schema validation, auto‑repair prompts, low‑temperature critics.
- Domain ambiguity → cross‑domain templates and targeted clarifying questions.
- Long runtimes → async orchestration, caching, limit iterations to 3.

---

## 12) Acceptance Criteria
- Given a typical founder problem statement, the system outputs a PRD in Markdown meeting the content requirements above and achieves a critic score ≥0.9 within ≤3 iterations.
- Founder can approve PRD; only after approval, HLD generation starts and reaches ≥0.9 within ≤3 iterations.
- Artifacts (Markdown + diagrams) and JSON logs are exported without errors.

---

## 13) Open Questions (for V1 scoping)
- Preferred LLM/vendor(s) and data handling constraints (zero‑retention, regions)?
- Hosting preference (cloud vs. on‑prem) and access controls?
- Integrations needed first (GitHub/Confluence/Slack/Notion/S3)?
- Target performance SLOs beyond MVP defaults?
- Any regulatory constraints (GDPR/DPDP/SOC2) for early customers?
