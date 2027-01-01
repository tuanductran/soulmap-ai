# SoulMap AI - Project Roadmap

> **Repository:** [soulmap-ai](https://github.com/tuanductran/soulmap-ai)
> **Maintainer:** Tuan Duc Tran
> **License:** MIT
> **Status:** Actively maintained
> **Latest published release:** v0.16.0, published 2026-12-03.
> **Repository baseline reviewed:** `main` as of 2027-01-01.
> **Baseline commit:** `e456a5fb4c2049e0dbc70b058e6ffe6a12e37a31`.

This document is the **living roadmap** for SoulMap AI. It describes work that is still
planned, conditional, or intentionally deferred. Completed phases and historical outcomes
belong in [`MILESTONES.md`](MILESTONES.md), not here.

---

## Roadmap Principles

- Keep this file forward-looking: no completed phase inventories or historical validation logs.
- Treat GitHub Issues as the execution queue for concrete implementation work.
- Do not turn an architectural non-goal into roadmap work without a new ADR.
- Keep the knowledge-first architecture intact: Markdown is the source of truth for semantic
  knowledge and qualitative guidance; Python owns executable configuration and executes,
  normalizes, routes, validates, and enforces that knowledge.
- Safety changes remain deterministic and evidence-driven unless a superseding ADR explicitly
  changes that boundary.

---

## Current Roadmap

### Platform & Distribution Expansion

**Status:** Conditional / blocked by external platform readiness.

Claude is the primary supported integration surface. The repository maintains a Claude Code
plugin manifest, Claude.ai Custom Skills packaging guidance, and a portable Markdown ZIP
for assistants that can read the source knowledge. Other AI services are linked as optional
destinations only; they are not first-class integration targets and have no platform-specific
setup or acceptance claims.

Potential work:

- Keep the Claude Code plugin manifest, Skill entrypoint, and release metadata synchronized.
- Validate plugin loading and Skill behavior against the current Claude interfaces.
- Record live Claude acceptance evidence separately from repository tests; a successful
  build does not prove that a third-party service has accepted or executed the Skill.

Do not add other platform adapters unless a concrete deployment requirement and maintainer
decision explicitly change this Claude-first scope.

---

### Safety & Governance Maintenance

**Status:** Ongoing maintenance, not a feature backlog.

- Add deterministic safety patterns only for documented, human-reviewed phrasing gaps.
- Preserve positive and near-miss regression coverage for every safety expansion.
- Keep the safety-enforcement matrix synchronized with implementation and eval evidence.
- Keep ADR references synchronized whenever the safety architecture changes.
- Revisit the enforcement boundary only through a superseding ADR with explicit evidence.

---

### Python Runtime Hardening & Evidence

**Status:** Staged, evidence-first maintenance. This workstream is not evidence of a
known runtime defect and does not authorize a behavior or architecture change by itself.

The current runtime already has separated detector, routing, guard, knowledge-loading, and
synthesis surfaces; contract and mutation tests; deterministic safety evals; and CI checks
for type/lint quality, dead code, dependency use, and vulnerabilities. The next cycle should
therefore close demonstrated evidence gaps rather than add infrastructure or refactor stable
paths without a measured reason.

**Priority sequence:**

1. **Runtime contract and fail-closed audit - next.** Reconcile the public selector and
   safety-gate CLI contracts in `docs/engineering/API.md` with the implementation and
   contract tests. Reconfirm crisis precedence, the independent selector/gate checks,
   mandatory passage through the safety gate, exactly one primary framework, and rejection
   of malformed detector or gate results. Preserve existing tests; add coverage only where
   the audit identifies an uncovered or ambiguous contract. Do not consolidate the two
   crisis checks (ADR 0001).

2. **Deterministic signal-evidence review.** Review the existing safety and routing datasets
   for meaningful positive, hard near-miss, punctuation/spacing, and language-specific
   cases. Record false-positive and false-negative examples by signal family before changing
   detector rules. Re-evaluate the proposed bounded edit-distance crisis backstop in
   [ADR 0003](engineering/adr/0003-bounded-edit-distance-crisis-backstop-proposal.md)
   against that evidence. ADR 0003 remains Proposed; no fuzzy matching implementation is
   authorized until a separate decision accepts it.

3. **Runtime language boundary maintenance.** Keep the locale capability matrix aligned
   with checked-in behavior. Crisis phrase packs exist for five language codes, while scope
   classification has English coverage and only a partial Vietnamese prohibited-request
   subset; other deterministic surfaces remain incomplete or English-oriented. Do not treat
   localized Skill companions as runtime locale parity. ADR 0008's broader locale and
   Unicode proposal was rejected; any future expansion requires a concrete product
   requirement and a new, narrowly scoped decision.

4. **Typed interface and CLI stability - after the audit.** Where the contract review finds
   untyped or weakly validated dictionary boundaries that can drift, introduce the smallest
   compatible typing or validation improvement (for example, a focused `TypedDict` or
   equivalent contract), with tests for required keys, value types, error output, and
   backward-compatible JSON. Do not perform a repository-wide model rewrite or change the
   public payload merely for stylistic consistency.

5. **Measured performance only.** Use the existing Knowledge Cache Benchmark and a
   reproducible cold/warm workload to identify an actual parsing, loading, or selector
   bottleneck. Optimize only when the benchmark shows a material regression or a repeatable
   cost. Any optimization must preserve independent safety re-checks and deterministic
   behavior.

6. **External host integration remains a separate acceptance boundary.** This repository
   does not include the production LLM host or delivery adapter. A real host must invoke
   all three response validators and block delivery when a rewrite is required. Local
   reference-response evals do not prove live-host enforcement; record live integration
   evidence separately when an actual host implementation is available.

**Validation gate:** for any change to `src/soulmap/runtime/`, run the complete test suite,
the safety regression evals, the relevant grouped/contract evals, and the repository lint
and type checks. Keep Python 3.11 as the compatibility floor, verify the lockfile, and
build both distribution artifacts when packaging surfaces are affected. Update the
safety-enforcement matrix and the locale capability matrix whenever the corresponding
evidence changes.

**Non-goals:** no Python response generation, LLM-based safety classification, persistent
personal-memory system, RAG/MCP infrastructure, broad locale negotiation, or platform
adapter is implied by this roadmap. Each remains subject to its existing architectural
boundary and any required new ADR.

---

### Toolchain & Dependency Maintenance

**Status:** Ongoing maintenance.

- Apply the dependency-refresh and advisory-review process when upstream changes create a
  concrete maintenance trigger. Follow the [dependency refresh checklist](operations/dependency-refresh.md)
  for the operational sequence and evidence requirements.
- Keep lockfile, CI, compatibility research, and repository contracts synchronized.
- Preserve reproducible pytest diagnostics and the full repository validation gate.
- Avoid adding dependencies or scanners without a documented problem they solve.

---

### Knowledge & Framework Evolution

**Status:** Demand-driven.

New frameworks, content, routing, or orchestration changes should enter the roadmap only
when a concrete knowledge gap is demonstrated by research, evaluation, user need, or a
maintainer decision.

Continue the staged localized-Skills work from the English canonical source. Phase 1
provides cross-cutting companions for vi, es, fr, and Simplified Chinese (zh). Phase 2
adds concise source-aligned summaries for Grief, Existential, Inner Parts, and Life
Direction in all four languages. These summaries supplement, but do not replace, the
full English framework sources. Remaining frameworks, specialist knowledge, question
banks, and runtime surfaces still require separate work. Preserve idiomatic language
and safety invariants, and keep the capability matrix explicit about remaining gaps.

Any new framework must preserve the existing knowledge-first model and reuse the shared
routing, template, question-bank, and safety infrastructure rather than creating a
parallel architecture.

---

### Architecture Reassessment

**Status:** Deferred until a concrete requirement appears.

The project does not currently commit to persistent personal-memory infrastructure, RAG,
MCP-based tool discovery, digital-twin behavior, or model-based runtime safety classification.
These remain architectural boundaries/non-goals unless a new ADR establishes a specific
need, scope, privacy model, reproducibility model, and rollback path.

---

## Definition of Roadmap Completion

A roadmap item is considered complete only when the repository contains the required
implementation/evidence and the relevant validation gates pass. Once complete, the historical
record moves to [`MILESTONES.md`](MILESTONES.md) or the more specific engineering/research
document rather than remaining in this file.

---

## Related Documents

- [`MILESTONES.md`](MILESTONES.md) - completed phases and historical outcomes
- [`engineering/safety-enforcement-matrix.md`](engineering/safety-enforcement-matrix.md) - current rule-level safety enforcement
- [`engineering/known-limitations.md`](engineering/known-limitations.md) - intentional boundaries and non-goals
- [`engineering/adr/`](engineering/adr/) - architectural decisions
- [`research/`](research/) - research and audit evidence
- GitHub Issues - active implementation and execution tracking
