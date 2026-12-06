# Repository Contract

This document is the structural source of truth for the SoulMap AI repository.

Use it to answer four questions for every major repo surface:

- what it is for
- whether it ships
- what content belongs there
- how the repo validates it

## Top-Level Contract

| Surface | Purpose | Scope | Allowed content | Validation |
| --- | --- | --- | --- | --- |
| `SOULMAP.md` | Baseline SoulMap doctrine, safety law, response behavior, framework priority, and shipped package guidance | Shipped source text for behavior and package use | SoulMap role, safety rules, framework hierarchy, response doctrine, package structure, and optional-local-file guidance | Indirectly verified by `src/soulmap/runtime/`, tests, evals, and docs alignment |
| `AGENTS.md` | Baseline contract for AI coding agents working in this repository | Local-only, dev/workflow surface, not shipped | Project shape, build/test/lint/packaging commands, workflow rules, and pointers to `SOULMAP.md` for doctrine and to this document for structure | Repository consistency inventory plus manual stale-reference review; `CLAUDE.md` symlink integrity is checked alongside it |
| `.claude/` | Canonical local AI workflow layer for maintainer work | Local-only | Claude README, settings, local hooks, maintainer rules, maintainer skills, and reusable maintainer prompts that stay subordinate to `SOULMAP.md` | Markdown contract checks, repo-wide linting, and manual stale-reference review |
| `.github/` | Repository automation and hosting metadata | Local-only repo operations surface | CI workflows, release automation, Dependabot, funding metadata, and other repository-hosting config | Manual stale-reference review, workflow linting in CI, and release review |
| `.claude-plugin/` | Claude Code plugin metadata preserved only in the plugin-aware `.skill` artifact | Local-only packaging metadata | The plugin manifest (`plugin.json`), Git marketplace metadata, and package-only support files | Claude Code manifest validation, `uv run soulmap build`, extraction checks, and release review |
| `skills/` | Knowledge authoring surface | Shipped Markdown-only knowledge | Semantic phrases, domain knowledge, qualitative AI-facing guidance, and derivative localized companion Markdown; no internal planning material or Python-owned executable configuration | The package member contract rejects non-Markdown and hidden paths; the build-time content audit rejects explicit internal self-declarations; Markdown, eval, runtime-ownership, and packaging contracts verify the shipped boundary |
| `templates/` | Internal-only product, brand, and planning material, not shipped | Local-only | Launch checklist, brand and marketing copy, editorial strategy, founder-only symbolic tone anchors, aspirational design notes, product roadmaps, onboarding, and FAQ copy | Manual stale-reference review, internal-content boundary tests, and exclusion from build packaging |
| `src/soulmap/runtime/` | Canonical executable enforcement, selection, guards, and runtime support | Local runtime source of truth | Detectors, selectors, guards, I/O helpers, and synthesis | Unit tests, evals, compile/lint checks |
| `src/soulmap/devtools/` | Canonical maintainer tooling package | Local tooling source of truth | CLI entry points, eval runners, packaging helpers, formatting, linting, and shared support helpers | Tooling tests, lint checks, and build smoke |
| `tests/` | Automated verification suite for the repository and source distribution | Local verification surface; excluded from AI Skill artifacts and the Python wheel, retained in the source distribution | Unit tests grouped by source domain, contract tests grouped by repository contract, plus integration, regression, mutation, smoke, and eval-regression suites | `uv run soulmap test`, focused CI diagnostics, safety evals, and contract checks |
| Python wheel/sdist | Local developer and test distribution | Local-only | `soulmap` CLI, runtime/tooling source, repository validation and source files needed for checkout workflows; not a standalone knowledge runtime | `uv build`, metadata inspection, lock checks, and local tooling tests |
| `docs/` | Audience-facing explanation of how the system works and how to operate it | Published in the repository, not packaged in `dist/soulmap-ai.zip` or `dist/soulmap-ai.skill` | Contributor, tester, operator, user, architecture, and maintenance docs | Markdown contract checks, including Claude integration doctrine/version metadata, repo-wide linting, and review against repo structure |
| `dist/soulmap-ai.zip` | Standard archive for extraction and document-style AI tooling | Generated release artifact | Packaged `skills/`, root `SKILL.md`, `SOULMAP.md`, and `LICENSE`, excluding `.claude-plugin/` and `templates/` (internal-only) | `uv run soulmap build`, extraction checks, and release review |
| `dist/soulmap-ai.skill` | Claude Code plugin-aware Skill archive | Generated release artifact | Packaged ZIP contents plus `.claude-plugin/plugin.json` and marketplace metadata preserved as-is | Claude Code manifest validation, `uv run soulmap dev`, extraction checks, and release review |
| `.soulmap/` | Local development inspection workspace | Generated, ignored output | Verified extracted trees in `zip/` and `skill/`; never a source or release input | `uv run soulmap dev` validates archive integrity and exact member sets before extraction |
| `dist/soulmap-ai-library.json` | Versioned Library manifest | Generated release artifact | Derived Library inventory, project version, compatibility metadata (`root_manifest`, `skills_root`), release URL, artifact sizes, and SHA-256 digests | `uv run soulmap library-manifest`, Library unit/contract tests, and release review |

## Test organization

Keep `tests/` at the repository root. Tests are repository verification code, not production
modules, and must not be moved into `src/soulmap/` or included in the shipped Skill
artifacts. Unit tests follow the production package boundaries beneath `tests/unit/`:
`runtime/detectors/`, `runtime/guards/`, `runtime/io/`, `runtime/knowledge/`,
`runtime/routing/`, and `runtime/synthesis/`; maintainer tooling is grouped under
`devtools/` by audit, benchmarking, checks, CLI, evals, governance, packaging,
quality, support, and testing; the separately deployable GitHub Action stays under
`action/`. Contract tests stay under `tests/contract/` and are grouped by stable ownership:
`knowledge/`, `safety/`, `runtime/`, `evals/`, `packaging/`, and `repository/`.
The packaging group verifies shipped artifacts, version metadata, and Python
source-distribution boundaries; the repository group verifies workflows,
maintainer processes, toolchain support, and repository governance. Do not create
a directory solely to contain one test file. Keep integration, regression, mutation, smoke, and eval-regression
suites as separate top-level test categories. Do not create a directory solely to
contain one test file.

The CI focused-test command, `scripts/pytest_diagnostics.py`, test discovery, and any
path-sensitive test fixtures must remain synchronized with this layout. File moves must
preserve test semantics and package/distribution boundaries.

## Ownership Boundaries

- Baseline doctrine and shipped package guidance live in [../SOULMAP.md](../../SOULMAP.md).
- The baseline contract for AI coding agents lives in [../AGENTS.md](../../AGENTS.md); `CLAUDE.md` is a symlink to it so Claude Code reads the same file as any other agent.
- Local AI workflow truth lives in `.claude/`.
- Repository automation and hook wiring truth live in `.github/`.
- `.claude-plugin/` holds Claude Code plugin and marketplace metadata only; plugin components remain at the plugin root.
- Shipped `skills/` contains visible Markdown files only. It owns semantic phrases, domain knowledge, and qualitative AI-facing guidance. Python may parse those semantic inputs, but executable configuration - including numeric weights and thresholds, compiled expressions, routing maps and priorities, policy switches, and deterministic output parameters - belongs in `src/soulmap/runtime/`, never as Python-facing keys or values in Skills Markdown. `tests/contract/runtime/test_runtime_policy_ownership.py` protects the specific ownership contracts; packaging member checks and the build-time content audit prevent non-Markdown or explicitly internal-only files from shipping.
- `templates/` is internal-only and is not shipped.
- Tooling implementation truth lives in `src/soulmap/devtools/`.
- Explanatory and operational truth lives in `docs/`.
- Release artifact truth lives in `dist/soulmap-ai.zip`, `dist/soulmap-ai.skill`,
  `dist/soulmap-ai-library.json`, and the tests that verify them.
- Python wheel/sdist output is local tooling only; it must not be described as the AI Skill
  installation surface. Claude Code plugin installs use the generated `.skill` artifact; portable knowledge imports use the standard `.zip` archive.

## Repeatable repository consistency audit

Pull-request CI runs `uv run python scripts/audit_repo_consistency.py --base origin/main`
and uploads the report with the knowledge inventory. This scans comment-cleanup
candidates across tracked files and focuses deleted-path references on the proposed
change range. The weekly governance workflow runs
`uv run python scripts/audit_repo_consistency.py --history` with full Git history
and uploads the broader report as weekly evidence.

The scanner intentionally reports candidates rather than deleting or failing on
them. A matching token is not proof of stale content: changelogs, ADRs, tests,
fixtures, compatibility notes, legal notices, and tool directives can legitimately
preserve historical terms. Review each hit in context, verify the current source of
truth and callers, and record the disposition as remove, rewrite, keep, or track.
Remove comments only when they are demonstrably redundant or commented-out code;
preserve rationale that explains a current invariant. Do not use keyword matching
alone to delete material.

## Drift rules

- Document each important repo surface once as the primary source of truth.
- If a file claims that a path, workflow, or artifact exists, that claim must be
  verifiable in the repo.
- If a rule is release-critical, it must be backed by code, tests, evals, or an
  explicit manual-review note.
- The Claude integration guide must declare its canonical doctrine source and exact package
  compatibility in front matter; `markdown-contract` verifies those fields against
  `SOULMAP.md` and `pyproject.toml`.
- `.claude/` is the canonical local workflow layer. It is not part of the shipped archive, but it must still be documented and structurally validated.
- `.github/` is an operational layer, not product doctrine, and should stay aligned
  with the repo's actual checks, release flow, and local hook wiring.
- `.claude-plugin/` is packaging metadata, not product doctrine, and it should only be
  described as part of `.skill` artifacts.
- Only actual Agent Skills entrypoints (`SKILL.md`) carry Agent Skills YAML front matter;
  supporting Markdown resources under `skills/` do not. `markdown-contract` enforces
  this distinction and the current Agent Skills metadata limits.
- Internal editorial plans, founder-specific symbolic tone anchors, aspirational interface
  design, and future integration roadmaps belong in `templates/`, not shipped `skills/`.
  `tests/contract/packaging/test_internal_content_boundary.py` protects these specific
  separations while keeping registered runtime knowledge sources under `skills/`.
- Shipped `skills/` content must never reference a path that does not ship inside
  `dist/soulmap-ai.zip` or `dist/soulmap-ai.skill` (the package rows above list exactly
  what those archives contain). Runtime integration contracts live outside `skills/`
  and are therefore not part of those archives. Extracted shipped knowledge
  must not reference `docs/`, `tests/`, `.claude/`, `.github/`, `scripts/`,
  `src/soulmap/`, or any other repository-only path, whether or not it is a clickable link.
  `tests/contract/safety/test_epistemic_guardrail_boundary_contract.py::test_shipped_skills_do_not_reference_repository_only_surfaces`
  enforces this; see `.claude/rules/markdown-portability.md`'s shipped-package
  boundary rule for the authoring-time guidance.

## Release-readiness contract

The repo is release-ready only when all of the following are true:

- important behavior, safety, and operations modules are reflected in docs
- major [../SOULMAP.md](../../SOULMAP.md) safety rules map to code, tests, evals, or
  explicit guidance-only notes
- `.claude/` files are intentional, current, and contract-checked
- `.github/` workflows and hook wiring, if present, match the repo's actual tooling and
  release flow
- packaging output matches what docs claim ships
- no stale references remain in [../README.md](../README.md), `docs/`, `.claude/`,
  tests, or build notes

Use [`templates/launch-readiness-checklist.md`](../../templates/launch-readiness-checklist.md) (internal-only, not shipped)
as the release gate and [`docs/engineering/safety-enforcement-matrix.md`](safety-enforcement-matrix.md)
as the evidence map for safety claims. For a narrative walkthrough of how the
runtime and `skills/` knowledge base cooperate end to end, including request
flow and layer ownership, see
[`docs/engineering/safety-architecture.md`](safety-architecture.md). For the
canonical reference on intentional architectural limitations and what the
repository does not do by design, see
[`docs/engineering/known-limitations.md`](known-limitations.md).
