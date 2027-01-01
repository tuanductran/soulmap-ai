# SoulMap AI - Completed Milestones

> **Repository:** [soulmap-ai](https://github.com/tuanductran/soulmap-ai)
> **Purpose:** Historical record of completed roadmap phases and milestones.
> **Current roadmap:** [ROADMAP.md](ROADMAP.md)

This file records completed project milestones. It is historical context, not an active
work queue. Detailed engineering evidence remains in the relevant ADRs, audits, research
notes, tests, and release records.

---

## Completed Phases

| Phase | Milestone | Outcome |
| --- | --- | --- |
| 1 | Foundation | Established doctrine, package contract, initial shipped skill structure, and core safety templates. |
| 2 | QA Hardening & Grouped Eval Harness | Added grouped evals, red-team hardening, shared tooling, build flags, hooks, and CI workflow hardening. |
| 3 | Content Gap Closure & Central Orchestration | Established central orchestration, first-session behavior, framework expansion, and knowledge/config synchronization. |
| 4 | Brand & Numerology Enrichment | Enriched founder/brand material while separating user-facing content from implementation details and hardened CI. |
| 5 | Framework Expansion & QA Closure | Shipped additional frameworks and stabilized the development toolchain and Markdown quality. |
| 6 | Knowledge Migration & Audit Tooling | Moved detector knowledge toward Markdown as the source of truth and added repository knowledge auditing. |
| 7 | Response Safety & Multilingual Crisis Detection | Added response-safety contracts, multilingual crisis detection, and Markdown-aware safety validation. |
| 8 | Test Coverage Hardening | Raised detector, guard, synthesis, audit, eval, packaging, and tooling coverage to the project targets. |
| 9 | Knowledge, Routing & Synthesis Alignment | Routed the remaining spiritual frameworks and aligned synthesis, activation targets, session guidance, and release-time coverage. |
| 10 | Deterministic Response-Safety Governance | Established the deterministic safety-gate regression model, multilingual morphology coverage, and identity-boundary enforcement. |
| 11 | Platform & Distribution Expansion - foundation | Established versioned platform integration contracts, distribution manifests, and release metadata; remaining platform work is conditional. |
| 12 | Toolchain Support & Test Reproducibility | Completed toolchain compatibility research, deterministic diagnostics, local CI installers, and CLI wrapper coverage. |
| 13 | Repo-wide Hardening Pass | Closed runtime, safety, knowledge, testing, release, and documentation gaps identified by the full v0.9.1 audit. |
| 14 | Enforcement Ceiling Clarity | Distinguished package-enforceable rules from intentional host-layer boundaries and formalized `bounded` enforcement. |
| 15 | Regression-strength Verification | Added curated mutation tests and the revert-and-confirm-red standard for safety-critical regression tests. |
| 16 | Soulmate Skill Layer | Added the soulmate skill category, soulmate/partnership routing, supporting knowledge, and corresponding contract coverage. |
| 17 | Post-Phase-16 Audit | Removed routing duplication, improved detector failure observability, and completed a strict repository audit without changing routing semantics. |
| 18 | API Documentation Drift Detection | Added contract coverage for API documentation drift and integrated the checker into the repository validation surface. |
| 19 | Forensic Repository Audit | Audited repository configuration, permissions, tooling, lockfile, automation, and non-`src/` surfaces for hidden gaps. |
| 20 | Shipped-Skills Reference Boundary | Closed a shipped-skill reference gap where boundary validation did not cover a repository-only surface. |
| 21 | Competitive Evolution Audit | Reviewed external AI/agent patterns and deliberately retained the existing architecture where no missing capability justified adoption. |
| 22 | Shipped-Package Boundary | Audited and tightened the boundary between repository-only material and the shipped package. |
| 23 | Dead-Code Audit | Audited for unused code and retained only intentional surfaces, with no unsupported cleanup introduced. |
| 24 | Research & Audit Tooling | Consolidated research/audit findings into repository-native evidence and process guidance rather than adding speculative runtime features. |
| 25 | Safety Matrix Closure | Resolved the remaining safety-matrix status gaps; the matrix now distinguishes enforced, bounded, and guidance-only rules without open `partial` rows. |
| 26 | Tiered Trusted Sources | Established tiering for trusted sources and aligned source governance with SoulMap's epistemic and safety doctrine. |
| 27 | v0.14.0 Audit & Release Integrity | Added review-only Python/resource reachability inventories, stale-path and detector-knowledge drift checks, incomplete-scan reporting, relative-import resolution, and Docker Action workspace trust; verified release finalization, cross-platform CI, Python compatibility, and CodeQL. |
| 28 | Audit False-Positive Reduction & Reference Repair | Reduced confirmed stale-path and Markdown-reference audit false positives; included CLI, Docker Action, and P-level governance entrypoints in reachability analysis; corrected stale maintainer rule paths and a deleted-module docstring reference. The follow-up inventory found no actionable source deletion; the docstring-only `safety.py` remains review-only and is retained. |
| 29 | Skills Quick-Reference De-duplication | Merged PR #686 to remove duplicated master routing, response-structure, and response-quality checklists from `skills/meta/quick-reference.md`, while retaining situation-specific cues and required contract language. No runtime, safety implementation, or canonical knowledge source was changed. |
| 30 | Knowledge Ownership & Shipped-Package Boundary | Consolidated the Markdown/Python ownership split for detector semantics and executable policy; added source-registry and Python-identifier leakage contracts; made shipped-content checks follow the package builder's actual member set. Evidence: ADR 0006, the October/November runtime-ownership audits, and PRs #730-#772, #952-#985, #998, and #1001. |
| 31 | Detector Attribution & Safety-Gate Hardening | Added user-attribution protections across detectors and history scoring; preserved multilingual Tier 1/Tier 2 crisis behavior, explicit-denial near misses, Tier 2 Sanctuary fallback, fail-closed gate contracts, and session/inquiry guardrails. Evidence: PRs #784-#789, #979, #982, #984, #988, and #995, with the current safety-enforcement matrix and regression suites. |
| 32 | Repository Governance, Release Integrity & Toolchain Synchronization | Reorganized tests by domain; strengthened shipped-artifact and release-provenance verification; clarified manual release-finalize trust boundaries; synchronized dependency-bot ownership, CI uv pins, compatibility research, and safety-architecture documentation. Evidence: PRs #1006-#1017 and the release operations contract. |
| 33 | v0.15.0 Release & Markdown/Packaging Hardening | Published v0.15.0 with CommonMark-aware contract validation, fenced-code exclusions across knowledge parsing and runtime registry checks, cross-platform Markdown cache fixes, safer archive/marketplace path handling, fail-closed eval/provenance validation, and a verified immutable release with SHA-256 provenance and artifact attestations. Evidence: PRs #1018-#1039, release PR #1040, tag `v0.15.0`, and Release Finalize run #44350784442. |
| 34 | v0.16.0 Release & Claude-first Workflow Expansion | Published immutable v0.16.0 with the source watcher, Claude Code plugin metadata and integration guidance, canonical build governance, dependency/toolchain maintenance, and hardened release provenance. Evidence: PRs #1055-#1091, release PR #1091, immutable tag `v0.16.0`, and its published ZIP, `.skill`, Library manifest, verification, and provenance assets. |
| 35 | English-first Policy & Strict Skills Boundary | Adopted English-first knowledge authoring, preserved user-language response guidance, and documented deterministic language limits. Narrowed selected Spanish/French crisis phrases with positive and near-miss regressions, added Python 3.11 compatibility coverage, and enforced visible Markdown-only, non-internal shipped Skills at build time. Evidence: PRs #1106 and #1108, with post-merge CI on the final main commit. |
| 36 | Localized Skills & Vietnamese Prohibited-Request Coverage | Shipped source-aligned Phase 1 companions and Phase 2 framework summaries for vi, es, fr, and Simplified Chinese (zh); expanded the authored Vietnamese prohibited-request scope pack to six categories with explicit/omitted-locale, diacritic/no-diacritic, and near-miss regression coverage; synchronized known limitations, safety enforcement, and locale capability evidence. Coverage remains partial and does not claim full runtime locale parity. Evidence: PRs #1110, #1113, #1116, and #1132-#1136. |
| 37 | Runtime Contract & Fail-Closed Safety-Gate Hardening | Reconciled the selector and safety-gate result contract; rejected malformed gate envelopes before returning a selection; validated status, reason, flags, and the complete primary selection shape while preserving optional secondary-layer metadata, independent crisis checks, and routing precedence; added malformed-result regression and AST contract coverage; synchronized API, safety matrix, and roadmap baseline. Evidence: PR #1145 (baseline synchronization), PR #1148, exact-head CI, Python compatibility, CodeQL, P-level governance, and Codex review. |
| 38 | Deterministic Signal-Evidence Review | Inventoried current crisis, scope, dependency, emotional-intensity, and routing signal sources and their test/eval coverage; catalogued positive and hard near-miss fixtures; identified two source-traced, unexecuted high-consequence crisis candidates (third-party quoted Tier 1 attribution ambiguity and an English Tier 1 wording gap); recorded Unicode, punctuation, attribution, and locale boundaries; retained ADR 0003 as Proposed and made no runtime or matrix changes. Evidence: `docs/research/deterministic-signal-evidence-review-2027-01.md`, PRs #1150-#1151. |
| 39 | Crisis Candidate Baseline Characterization | Added direct detector and independent safety-gate characterization regressions for the quoted third-party Tier 1 phrase and the English `I don't want to live anymore` wording; recorded current classifications and routing (`CRISIS_TIER1` / `OVERRIDE` for C-01; `NO_CRISIS` / `PASS` for C-02) without changing runtime behavior; retained third-party safety handling as an unresolved policy question and kept ADR 0003 Proposed. Evidence: PR #1153, exact-head CI. |
| 40 | Explicit English Tier 1 Crisis Wording Coverage | Added a narrow first-person English Tier 1 regex for `I do not/don't/dont want to live anymore/any longer`; covered contraction and smart-apostrophe variants, four location/living-arrangement hard near-misses, selector-first routing, and the independent raw-message safety-gate override; added safety corpus case T087 and synchronized the evidence report, safety matrix, and roadmap. C-01 attribution behavior remains unchanged; ADR 0003 remains Proposed. Evidence: PR #1155, exact-head CI. |
| 43 | Runtime CLI Payload Contract Validation | Replaced unchecked detector CLI payload casts and direct JSON decoding with the shared bounded parser and message-list validator for pattern and dependency detectors. Preserved supported top-level array/object forms, per-message normalization, the dependency detector's empty-input `NO_DATA` response, and existing error envelopes. Added smoke regressions for malformed containers and compatibility behavior. No detector semantics, Skills content, scoring, thresholds, regexes, routing priorities, or safety policy changed. Evidence: PR #1172, exact-head CI, Python 3.11-3.14 compatibility, safety evals, CodeQL, baseline audit, knowledge benchmark, and build. |
| 42 | Python-Skills Consistency Audit & Markdown Parser Security Floor | Inventoried the repository-wide Python and Skills surfaces (261 Python files, 80 Skills Markdown files, 30 runtime source-registry entries, and 83 shipped-knowledge resources); verified the knowledge audit and existing detector/knowledge, routing-priority, runtime-policy-ownership, and Skill/Python-token contracts. Corrected the stale locale/runtime baseline, roadmap and C-01/C-02 evidence status, and documented the Tier 1 `context.risk_subject` API contract. Confirmed `markdown-it-py` is a runtime dependency and raised its minimum to 4.4.0, synchronizing `uv.lock` metadata without changing the resolved version or adding dependencies. No Skill semantic rewrite, detector/routing policy change, folder move/deletion, or distribution-boundary change. Evidence: PRs #1165-#1166; exact-head review/CI on both and post-merge CI on #1166. |
| 41 | Attribution-Aware Tier 1 Context & English Phrase Coverage | Added deterministic `risk_subject` context (`user`, `third_party`, `both`, `unknown`) without weakening Tier 1 escalation; hardened explicit attribution and farewell handling; added the narrow English `they want to kill themselves` Tier 1 phrase variant with detector, selector, independent-gate, and near-miss regressions; synchronized ADR 0010, the safety matrix, locale matrix, and roadmap. No fuzzy matching, tier/threshold changes, or language-parity claim. Evidence: PRs #1162-#1164, exact-head CI and post-merge CI. |

## Post-Merge Audit Verification

The canonical inventory jobs ran in [CI run 38692440277](https://github.com/tuanductran/soulmap-ai/actions/runs/38692440277) on PR #679 commit `2401299fc71d6e16fa8dff9330451537c037b58d`, a documentation-only branch based on post-merge `main` at `3e4b279207c956b9a5df795be874df6c61d16cd0`. The runtime and audit implementation matched `main`; the full-history scan also included the documentation-branch commits. The report artifact is `soulmap-knowledge-inventory`.

- Knowledge inventory: 11 safety-protected overlaps; zero exact detector/Markdown overlaps; 15 active config constants and zero orphaned constants; zero Markdown implementation-reference findings.
- Python reachability: 99 reachable modules and one review-only candidate, `src/soulmap/runtime/config/safety.py`. It contains no runtime constants, but remains referenced by architecture/tests and is retained; reachability alone is not proof of safe deletion.
- Resource inventory: no missing resource targets or incomplete-scan marker; 5 eval datasets, 17 internal templates, 10 maintainer prompts, 13 maintainer rules, 23 maintainer skills, 2 plugin metadata files, 78 shipped-knowledge files, and 46 supporting documents. Unreferenced resources remain review-only.
- Current-branch consistency audit: zero deleted paths/directories examined and zero path/directory candidates because the PR contains documentation-only changes.
- Full-history audit: 140 deleted paths and 38 deleted directories examined; 24 path candidates, 10 directory candidates, and 2 comment candidates. Manual classification found the remaining path hits to be historical changelog references, test fixtures/negative guards, basename-only matches to relocated/current files, or supporting-document references. The directory hits describe an intentionally absent product-level source folder, a historical pre-package layout, and a shell-rule glob. The two comment candidates explain test intent. No additional source deletion or runtime change was justified.

The audit artifacts are review evidence, not a deletion list. Reopen this workstream only if a later source, entrypoint, packaging, or knowledge change produces new actionable findings.

## Current Historical Baseline

Phases 1-43 record the architecture and completed project milestones through attribution-aware Tier 1 response context, the narrow English phrase-coverage follow-up, the Python-Skills consistency audit, and runtime CLI payload contract validation merged on 2027-01-01. Phase 34 records the v0.16.0 release and its Claude-first distribution, developer workflow, and release-integrity work. Phase 35 records the English-first language policy and the stricter shipped-Skills boundary. Phase 36 records localized Skills companions and partial Vietnamese prohibited-request coverage. Phase 37 records the selector result-contract hardening; Phase 38 the deterministic signal-evidence review; Phase 39 baseline characterization; Phase 40 first-person English Tier 1 wording coverage; and Phase 41 bounded risk-subject attribution plus the separate English third-person phrase variant; Phase 42 the Python/Skills ownership audit and Markdown parser security floor; and Phase 43 deterministic CLI payload validation for the pattern and dependency detectors. These phases are milestone summaries, not a substitute for the detailed ADRs, audits, tests, and release evidence. The canonical inventory verification is recorded above from CI run
[`38692440277`](https://github.com/tuanductran/soulmap-ai/actions/runs/38692440277),
which ran on the documentation-only PR #679 branch against the merged runtime and audit
implementation. No separate source-change work item remains from that audit; reopen this
workstream only if a later source, entrypoint, packaging, or knowledge change produces
new actionable findings. The v0.14.0 and v0.15.0 releases strengthened review-only repository inventories,
release provenance, Markdown parsing, and package-boundary validation. The v0.16.0
release extended the Claude-first developer and distribution workflow. The subsequent
English-first, Skills-boundary, and runtime-contract updates preserve the project's
knowledge-first and deterministic-safety rules.
The project deliberately
does not treat the following as completed or implicitly committed work:

- third-party platform deployment claims without operator evidence;
- additional non-Claude platform adapters unless an explicit maintainer decision changes the Claude-first scope;
- model-based runtime safety classification without a superseding ADR;
- persistent personal-memory infrastructure, RAG, MCP discovery, or digital-twin behavior
  unless a new architectural decision explicitly revisits those boundaries.

For rule-level safety status, use
[`engineering/safety-enforcement-matrix.md`](engineering/safety-enforcement-matrix.md).
For intentional boundaries and non-goals, use
[`engineering/known-limitations.md`](engineering/known-limitations.md).
For architecture decisions, use [`engineering/adr/`](engineering/adr/).
For detailed research and audit evidence, use [`research/`](research/).
