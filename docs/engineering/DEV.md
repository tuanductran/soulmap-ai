# Developer Guide

## Overview

This repository is content-first (Markdown knowledge base) with a canonical Python
runtime in `src/soulmap/runtime/`, canonical maintainer tooling in
`src/soulmap/devtools/`.

Use [`repo-contract.md`](repo-contract.md) as the structural source of truth when
working across multiple layers of the repo.

## Setup

### macOS/Linux (bash)

```bash
uv python install 3.11
bash scripts/bootstrap_venv.sh
```

This bootstrap flow also installs the local Git hooks for:

- `lefthook`
- `commit-msg`

This repo uses `uv.lock` as the canonical locked dependency set. To sync the project
directly from the lock file:

```bash
uv sync --locked --python 3.11
```

`uv sync` installs the project in editable mode for local development, so contributor
workflows stay aligned with `pyproject.toml` and `uv.lock`. Activating `.venv` is
optional when you use `uv run ...`. To activate it in the current shell, source the
helper rather than running it:

```bash
source scripts/activate_venv.sh
```

### Windows (PowerShell)

```powershell
uv python install 3.11
uv run soulmap bootstrap
```

The Windows bootstrap flow also installs the local `lefthook` and `commit-msg`
hooks and syncs dependencies from `uv.lock` on Python 3.11.

## Day-to-day commands

Cross-platform (recommended):

```bash
uv run soulmap format
uv run soulmap markdown-contract --root .
uv run soulmap check-links --root .
uv run soulmap check-case --root .
uv run soulmap check-api-docs --root .
uv run soulmap lint
uv run soulmap eval-groups
uv run soulmap eval-responses
uv run soulmap eval-markdown-contracts
uv run soulmap audit-knowledge
uv run soulmap audit-knowledge-ownership
uv run soulmap build
uv run soulmap dev
uv run soulmap dev --once
uv run python tests/eval_regression/test_safety_evals.py
```

The remaining shell helpers are limited to environment bootstrap and optional shell
activation. Formatting, linting, and packaging use the same cross-platform CLI commands
shown above. The `soulmap` CLI dispatches directly to the canonical maintainer tooling
under `src/soulmap/devtools/`; `bootstrap` remains the only dedicated module entry point
under `src/soulmap/devtools/cli/`.

## Markdown QA

Use these commands when you want focused Markdown checks without running the full lint
stack:

```bash
uv run soulmap markdown-contract --root .
uv run soulmap check-links --root .
uv run soulmap check-case --root .
```

The contract check guards repo Markdown structure and portability. The local Markdown
link checker validates in-repo files, images, and heading anchors without network
access. The case checker enforces a small SoulMap-specific canonical term table such as
`SoulMap`, `SoulMap AI`, `GitHub`, `Claude`, `Codex`, `Pyright`, `Hypothesis`,
`Ruff`, `lefthook`, and `Markdown`.

`uv run soulmap lint` runs all three checks as part of the standard
quality gate.

## API documentation drift check

[`../API.md`](API.md) documents SoulMap's local CLI/JSON contracts by hand: it is prose,
not generated output, and includes policy notes and historical corrections a generator
cannot reconstruct. `uv run soulmap check-api-docs --root .` does not write to that file.
It only checks two narrow, mechanical claims the doc makes about the Python source:

- every `python -m <module>` command the doc references still exists and still has a
  `__main__` entrypoint
- every `primary_framework` value `framework_selector.py` can emit is listed in the
  doc's documented output enum, and vice versa

Both are parsed statically from the AST, the module is never imported.
`uv run soulmap lint` runs this check too. It does not check whether every module with
a `__main__` block has its own doc section, since `API.md` already covers the detector
modules under `src/soulmap/runtime/detectors/` with one blanket paragraph by design,
and several internal modules are intentionally documented elsewhere.

For live external URL validation, use the link checker in opt-in mode:

```bash
uv run soulmap check-links --root . --check-external
```

This keeps normal local lint deterministic. External checks use `HEAD` first, fall
back to `GET` when needed, and treat common anti-bot or rate-limit responses such as
`403` and `429` as warnings unless you also pass `--fail-on-warning`.

The Markdown reference layer uses `markdown-it-py` as a direct project dependency
because `src/soulmap/runtime/io/markdown.py` imports it for CommonMark tokenization. This makes reference links, link titles, nested destinations,
autolinks, images, and fenced-code boundaries more reliable than a regex-only scan while
keeping SoulMap-specific rules (unsafe schemes, repo-root boundaries, anchor policy,
accessibility, and canonical wording) in local code. It is not a runtime HTML renderer.

`mdformat`, `python-frontmatter`, Pydantic, `jsonschema`, and HTML sanitizers remain
evaluated alternatives rather than dependencies: each needs a separate compatibility
contract or a concrete consumer before it should be added. See
[`../research/python-markdown-package-notes.md`](../research/python-markdown-package-notes.md)
for the package comparison and decision boundary.

## What gets generated

- `dist/soulmap-ai.zip`: standard knowledge archive without `.claude-plugin/`.
- `dist/soulmap-ai.skill`: Claude Code plugin-aware archive with `plugin.json` and `marketplace.json` preserved.
- `.soulmap/zip/` and `.soulmap/skill/`: verified extracted trees refreshed by `uv run soulmap dev`.
- `dist/soulmap-ai-library.json`: versioned Library manifest with release metadata and
  SHA-256 digests when `uv run soulmap library-manifest` is used.

For the Library manifest and manual distribution boundary, see [`operations/LIBRARY.md`](../operations/LIBRARY.md).

`uv run soulmap dev` builds both archives, verifies their member sets and content, refreshes
the extracted trees, and prints conservative Python/resource reachability reports. It then
stays active and watches repository sources; changes are debounced, rebuilt, verified, and
extracted again. A failed rebuild is reported without terminating the watcher. Use
`uv run soulmap dev --once` for a single build/verify/extract/audit cycle, or `--no-audit`
to skip inventories. Reachability candidates remain advisory because convention-based and
dynamic consumers may exist; no files are deleted. The watcher runs until Ctrl+C.

## Claude plugin packaging

This repo ships Claude Code plugin metadata:

- `.claude-plugin/plugin.json`: canonical plugin manifest and root Skill declaration.
- `.claude-plugin/marketplace.json`: repository-based marketplace catalog.

`uv run soulmap build` always creates both distribution artifacts. The `.skill` archive
preserves both metadata files; the standard ZIP excludes `.claude-plugin/`.

`.soulmap/` is generated output and is ignored by Git.

## Git hooks (recommended)

```bash
uv run lefthook install
uv run lefthook run pre-commit
```

`lefthook` installs the `pre-commit` and `commit-msg` hooks. The `commit-msg`
hook enforces Conventional Commits via Commitizen (`cz check`).

This repo intentionally does not run a heavy `pre-push` hook. Before pushing, run the
local CI core yourself:

```bash
uv run soulmap lint --skip-tests
uv run soulmap test -n auto -q
```

If you use the repo bootstrap commands above, the commit-time hooks are installed
automatically.

## Pull request formatting

The PR formatting workflow is **check-only**. It runs the canonical formatter on GitHub
Actions and fails when formatting would change the pull request, but it does not push
formatting commits back to the branch.

Run the formatter locally before pushing:

```bash
uv run soulmap format
```

No GitHub App or persisted GitHub credentials are required for this check-only workflow.

## Adding new knowledge files

- Add a new `*.md` under `skills/` (pick the best category folder) only when it is
  shipped semantic knowledge or qualitative AI-facing guidance. Keep internal plans,
  editorial strategy, private founder source notes, founder-specific symbolic tone anchors,
  and future capability roadmaps in `templates/`.
- Keep executable configuration - numeric weights and thresholds, compiled expressions,
  routing maps and priorities, policy switches, and deterministic output parameters - in
  `src/soulmap/runtime/`, not as Python-facing keys or values in Skills Markdown. The
  Markdown may still contain semantic phrases, labels, and human-authored guidance that
  runtime loaders read as knowledge. See [the repository ownership contract](repo-contract.md).
- Use kebab-case filenames (no `_`) and keep headings/links GitHub-friendly.
- Supporting knowledge files under `skills/` must not contain YAML front matter.
  They are Markdown resources, not independently discovered Agent Skills.
- Keep Agent Skills metadata (`name`, `description`, and optional `license`) in
  the actual root `SKILL.md` entrypoint. Future independently discoverable skills
  must use a nested `skills/<skill-name>/SKILL.md` entrypoint.
- Use `uv run soulmap format` as the canonical formatter on every platform.
- Before landing Markdown-heavy changes, run the contract check plus the focused local
  link and case checkers so broken anchors or canonical term drift fail early.

## Release and versioning

- Canonical version lives in `pyproject.toml` under `[project].version`.
- Do not add or maintain an `Unreleased` section manually. The Release Prep workflow
  runs Commitizen from Conventional Commits and generates the versioned changelog.
- Edit [`../CHANGELOG.md`](../../CHANGELOG.md) manually only for explicit historical
  corrections or changelog-generation configuration changes.

### Automated release lifecycle

The release process has two separate workflows:

**Release Prep** (`.github/workflows/release.yml`) runs manually from `main`. It
verifies repository contracts and tests, creates a `release/prep-*` branch, runs
`uv run cz bump --yes`, updates the lockfile, verifies the bumped tree, and opens a
release pull request. It does not publish the GitHub Release.

**Release Finalize** (`.github/workflows/release-finalize.yml`) runs after a
`release/prep-*` pull request is merged. It checks out the exact merge commit,
re-verifies the repository, rebuilds the ZIP, `.skill`, and Library manifest, and
runs the release verification gate. Before publishing, it performs:

- Verifying artifact SHA-256 integrity.
- Verifying extracted ZIP and `.skill` boundaries.
- Generating artifact attestations and creating the immutable version tag.
- Publishing the GitHub Release, uploading all three artifacts (the ZIP, `.skill`,
  and Library manifest) plus the verification and provenance records.

A manual dispatch is available for finalizing an already-merged release commit
without another version bump.

Before starting Release Prep, review:

- [`templates/launch-readiness-checklist.md`](../../templates/launch-readiness-checklist.md) (internal-only, not shipped)
- [`repo-contract.md`](repo-contract.md)
- [`safety-enforcement-matrix.md`](safety-enforcement-matrix.md)

Trigger preparation from GitHub: `Actions` -> `Release Prep` -> `Run workflow`.

## Prompt and safety regressions

Use the eval suite for behavior regressions before shipping framework or prompt changes:

```bash
uv run soulmap eval-responses
uv run soulmap eval-groups
uv run soulmap eval-markdown-contracts
uv run python tests/eval_regression/test_safety_evals.py
uv run soulmap test -n auto -q
```

`uv run soulmap eval-groups` is the lightest taxonomy-level guardrail here. It checks
grouped routing expectations from `evals/datasets/groups.json` and validates the referenced
`skills/` policy sources at the same time. For higher-risk slices,
`groups.json` can also define `source_markers` so evals fail if the cited files no
longer contain the expected policy anchor.

`uv run soulmap eval-markdown-contracts` catches wording drift between runtime
examples, doctrine, and shipped Markdown, for clusters such as crisis ordering and
independence posture.

`uv run soulmap audit-knowledge` cross-checks Python config constants against the
Markdown knowledge base to catch unused constants and Python/Markdown phrase
duplication.

`uv run soulmap audit-knowledge-ownership` checks that runtime consumers resolve
literal source identifiers through the central source registry. It flags unregistered
or unconsumed registry entries and direct `default_skill_path("skills/...")` calls that bypass the registry.

## Shared Python helpers

When editing detector CLIs or lightweight module entrypoints, prefer the shared helpers
before adding more local boilerplate:

- [`../../src/soulmap/runtime/io/cli_payload.py`](../../src/soulmap/runtime/io/cli_payload.py) for stdin JSON parsing, JSON
  error output, and common payload extraction helpers such as `message/history`,
  `message/history/memory`, and `message/history/memory/selection`
- [`../../src/soulmap/runtime/io/text_normalization.py`](../../src/soulmap/runtime/io/text_normalization.py) for repeated
  message normalization such as smart-quote cleanup and whitespace collapsing

Do not force every module through the same helper if its payload contract is genuinely
different. In those cases, explicit local code is preferred over a misleading abstraction.

## Format and lint ordering

`uv run soulmap format` and `uv run soulmap lint` now share a repo lock. If they are
started at the same time, one waits instead of failing because files are being rewritten
mid-check. The lock file is cleaned up automatically when the tool exits.

## Local AI workflow layers

Use these helper layers only as local workflow support:

- `.claude/` for the local Claude workflow layer, see
  [../.claude/README.md](../../.claude/README.md)

This layer does not replace [`../SOULMAP.md`](../../SOULMAP.md), which remains the baseline
SoulMap doctrine and
shipped package contract.

For Claude Code plugin metadata, see
[../.claude-plugin/README.md](../../.claude-plugin/README.md).

## Orchestration Layer

The shipped knowledge base now includes a central orchestration layer in
`skills/meta/`. Key files added in v0.2+:

- [`../skills/meta/orchestration.md`](../../skills/meta/orchestration.md), decision tree
  and framework priority hierarchy
- [`../skills/meta/execution-pipeline.md`](../../skills/meta/execution-pipeline.md),
  deterministic 7-step pipeline
- [`../skills/meta/framework-template-map.md`](../../skills/meta/framework-template-map.md),
  human-readable framework response-structure guidance; executable output constraints are Python-owned
- [`../skills/meta/stage-classifier.md`](../../skills/meta/stage-classifier.md),
  stage names, semantic signals, conversational roles, and qualitative recommendations;
  executable weights, thresholds, recency multipliers, and stage policy settings live in
  `src/soulmap/runtime/knowledge/runtime_config.py` (`STAGE_CLASSIFIER_CONFIG`)
- [`../skills/meta/epistemic-guardrails.md`](../../skills/meta/epistemic-guardrails.md),
  metaphor vs reality enforcement
- [`../skills/meta/observation-seed.md`](../../skills/meta/observation-seed.md), session
  closing seed library

When editing any of these files, re-run the full eval suite:

```bash
uv run soulmap eval-groups
uv run soulmap eval-responses
uv run python tests/eval_regression/test_safety_evals.py
```

### Library manifest and integrity steps

The release package also includes a versioned Library manifest at
`dist/soulmap-ai-library.json`. It records release metadata, artifact sizes, and
SHA-256 digests for the generated distribution files. Generate it with
`uv run soulmap library-manifest`, then verify the recorded sizes and hashes with
`uv run python scripts/verify_artifact_hashes.py`. These steps complement the
archive build and package verification; they do not replace release verification.
