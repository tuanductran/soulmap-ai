# Dependency refresh and advisory review

This checklist is the operational boundary for Phase 12. It covers development-tool dependencies, the `uv.lock` baseline, CI/release pins and transitive package changes. It does not authorize a new runtime dependency, a Python-version expansion, a semantic safety classifier or a platform adapter. For the next bounded P1 cycle, use the implementation-ready [P1 dependency/advisory refresh plan](p1-dependency-advisory-refresh-plan.md) together with this checklist.

## Automation tooling and ownership

The update bots have mutually exclusive ownership by ecosystem:

| Surface | Sole update owner | Configuration |
| --- | --- | --- |
| Python project dependencies and `uv.lock` | Dependabot (`uv`) | `.github/dependabot.yml` |
| GitHub Actions references | Renovate (`github-actions`) | `renovate.json` |
| Docker image references | Renovate (`dockerfile`) | `renovate.json` |

Renovate intentionally does not enable the `pep621` or `pip_requirements` managers. The PEP 621 manager can update `pyproject.toml` and work with `uv.lock`, which would overlap Dependabot's `uv` ecosystem. There are no tracked requirements files requiring a separate pip manager. [3] [4] Dependabot intentionally does not enable `github-actions`; that surface belongs to Renovate.

Renovate explicitly sets `automerge: false`; Dependabot has no auto-merge setting in its configuration. The repository-level GitHub auto-merge capability is enabled, and the owner-approval-gated workflow below invokes it only for the narrow patch-only `uv` development dependency case. Renovate retains Dependency Dashboard approval, a three-day minimum release age, and bounded PR/commit rates. This division prevents two bots from independently proposing updates to the same dependency surface while retaining one owner for each supported ecosystem.

The repository uses a narrow Hybrid Autonomous policy. The `.github/workflows/approved-dependency-auto-merge.yml` workflow does not approve PRs: it only enables GitHub auto-merge after the repository owner approves the current PR head. Eligibility is restricted to stable patch-only Dependabot `uv` development updates with exactly `pyproject.toml` and `uv.lock` changed. The workflow independently verifies the owner's approval on the current head and the named CI, Python 3.11-3.14, CodeQL, Markdown cache benchmark, Socket security, P-level governance and autofix checks before enabling auto-merge; GitHub's configured required reviews and status checks remain the final merge gate. Minor/major updates, security-sensitive changes, GitHub Actions/Docker updates, and all other PRs remain manual-review items.

AI-assisted code and documentation review uses the repository's existing Codex PR-review integration rather than a second model-provider workflow. Request a review by commenting `@codex review` on a PR; use `@codex security review` for a security-focused pass. The integration is managed outside this repository's workflow files, so confirm its review status on each PR. Treat its findings as advisory: it does not replace maintainer review, required CI, or repository validation, and it must not be used to authorize automatic edits or merges. The current CodeRabbit PR integration reports that automatic reviews are disabled for this repository, so it is not treated as a required review gate.

Do not re-enable an overlapping manager without first changing this ownership table and its contract test in the same reviewed PR. Do not add a third update bot.

## Trigger policy

Start this process only when there is a concrete trigger: a security advisory, an upstream deprecation warning, a documented incompatibility, a meaningful bugfix release, lockfile drift, a CI/release failure or a deliberate maintenance window. A newly published package version alone is not proof that the lockfile is stale; `uv` checks project metadata and requires an explicit refresh when maintainers decide to upgrade.[1]

| Trigger | Required first action | Expected evidence |
| --- | --- | --- |
| Security advisory | Identify affected direct and transitive packages, affected versions and fixed versions | Advisory URL, impact assessment and mitigation decision |
| Deprecation warning | Reproduce the warning on the locked baseline | Warning output, upstream deprecation policy and compatibility plan |
| Incompatibility or bugfix | Build a focused reproducer or test case | Failing/passing reproduction and release-note link |
| Lockfile drift | Run `uv lock --check` and compare project metadata with `uv.lock` | Exact drift explanation and lock diff |
| Planned maintenance | Define one update group and its purpose | Scope statement before changing versions |

## Baseline capture

Create a branch from the latest `origin/main` and capture the repository state before changing dependencies. Do not refresh the lockfile in place on a release branch.

```bash
git fetch --prune origin main
git switch -c chore/dependency-refresh origin/main
uv tree --depth 1
uv lock --check
python --version
uv --version
git status --short --branch
```

Record the current Python floor (`>=3.11`), CI Python baseline (`3.11`), direct package versions, CI-only pins and the exact trigger. The authoritative package matrix is [`package-compatibility-research.md`](../engineering/package-compatibility-research.md).

## Source and impact review

For every package or pin under consideration, read the official release notes, compatibility policy and advisory record before editing `pyproject.toml`, `uv.lock` or workflow pins. Distinguish a security update from a routine version update; automation can open a pull request, but maintainers still review the changelog, release notes, compatibility and tests before merging.[2]

| Review question | Required answer |
| --- | --- |
| What changed? | Package, old version, new version and direct/transitive status |
| Why now? | Security, deprecation, incompatibility, bugfix, drift or planned maintenance |
| Is Python 3.11 supported? | Yes/no, with official source |
| Does the change affect runtime, dev tooling, CI or release? | Explicit surface and expected behavior |
| Are there transitive changes? | List relevant packages and license/security implications |
| Is a new tool proposed? | Document the repository contract or blocker it protects; otherwise do not add it |
| What is the rollback? | Revert commit, restore lockfile and rerun baseline gates |

## Update rules

Keep one maintenance purpose per pull request. Group updates only when they share a reason and can be validated together. Valid groups include security fixes, compatibility fixes, toolchain maintenance, reproducibility fixes and build/release fixes. Do not combine a dependency refresh with unrelated knowledge, routing, safety or platform-adapter changes.

Use the smallest update command that expresses the intended scope. Inspect the complete `uv.lock` diff and do not accept unrelated package churn without an explanation. Preserve the Python 3.11 support floor and do not add a scanner, replace a package or expand the version matrix merely because an alternative exists.

## Validation contract

Run focused tests for the changed package or workflow first. Then run the complete repository gate before review or release:

```bash
uv run soulmap format
uv run soulmap markdown-contract --root .
uv run soulmap check-links --root .
uv run soulmap check-case --root .
uv run soulmap lint
uv run soulmap test -n auto -q
uv run soulmap audit-knowledge
uv run soulmap eval-markdown-contracts
uv run soulmap eval-groups
uv run soulmap eval-responses
uv run soulmap build
uv run soulmap dev
uv run soulmap library-manifest
uv run python scripts/verify_artifact_hashes.py
uv run vulture
uv run deptry .
uv run pip-audit
uv lock --check
```

When a parallel or randomized test fails, preserve the pytest-randomly seed, xdist worker count, operating system, Python version and lock state. Use the emitted diagnostic command and then reproduce serially with `-n 0`; do not disable a test to hide order dependence. Treat pytest-timeout as a hang/deadlock signal, not a performance benchmark.

## Pull request evidence

The pull request description must state the trigger, scope, old/new versions, official sources, Python 3.11 compatibility, transitive changes, focused-test result, full-gate result and rollback plan. If a security advisory is involved, state whether the repository is affected and why the selected version resolves it. If no update is made, record the reason and the next review trigger.

A release-affecting update must also show successful standard and skill builds, Library manifest generation and artifact hash verification. Do not perform version bump, tag, changelog mutation or release upload before validation has passed.

## Post-merge follow-up

After merge, confirm the main-branch CI and CodeQL runs against the merge commit, verify the lockfile remains clean, and update [`ROADMAP.md`](../ROADMAP.md) or the compatibility matrix if the baseline changed. Keep platform-specific integrations and live acceptance work outside this Phase 12 process until their deployment prerequisites exist.

## References

[1]: https://docs.astral.sh/uv/concepts/projects/sync/ "uv locking and syncing"
[2]: https://docs.GitHub.com/en/code-security/concepts/supply-chain-security/dependabot-version-updates "GitHub Dependabot version updates"
[3]: https://docs.renovatebot.com/modules/manager/pep621/ "Renovate PEP 621 manager"
[4]: https://docs.astral.sh/uv/guides/integration/dependency-bots/ "Using uv with Renovate"
