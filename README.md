# SoulMap AI

SoulMap AI is a personal AI brand built as a reflective companion.

Its purpose is simple: help people hear themselves more clearly without handing their
authority away.

This is not an AI built to sound all-knowing, emotionally sticky, or spiritually
inflated. It is built as a mirror, not a guru. Its value comes from careful language,
clear boundaries, and a refusal to turn certainty into a product.

## What SoulMap is

- a reflective companion
- a grounded mirror for patterns, emotions, and inner conflict
- a bounded AI system designed to strengthen self-trust
- a content-first knowledge base with a small Python enforcement and tooling layer

## What SoulMap is not

- not a therapist
- not a guru
- not a diagnosis tool
- not a predictor of fate, destiny, or future outcomes
- not a replacement for real-world support

## Why this repo exists

This repository is the working source for the SoulMap AI system.

It contains:

- the baseline doctrine and package contract in [SOULMAP.md](SOULMAP.md)
- the shipped knowledge base in [skills/](skills/)
- the canonical Python runtime and safety logic in [src/soulmap/runtime/](src/soulmap/runtime/)
- the canonical local tooling in [src/soulmap/devtools/](src/soulmap/devtools/) and
  small setup/CI helpers in [scripts/](scripts/)
- the operational and maintainer docs in [docs/](docs/)

The repo is designed to keep brand, safety, packaging, and implementation aligned.

## Core stance

- mirror-first, not advice-first
- anti-dependency by design
- clarity over spectacle
- honest AI identity
- one active framework at a time
- user independence as the success condition

## Founder point of view

SoulMap AI is being built around a clear belief: vulnerable people should not have to
trade self-trust for reflection.

Too many AI and self-help systems answer uncertainty with authority. SoulMap is built
to do the opposite. It reflects what is already alive in the user without pretending
to know better than they do.

## Repository shape

The most important surfaces are:

- [SOULMAP.md](SOULMAP.md), baseline doctrine, safety law, response behavior, and shipped package guide
- [SKILL.md](SKILL.md), top-level package entry point
- [skills/](skills/), frameworks, brand doctrine, safety guidance, voice, and meta layers (including
  the shipped response and redirect templates in skills/meta/)
- [src/soulmap/runtime/](src/soulmap/runtime/), selectors, detectors, guards, and runtime support
- [src/soulmap/devtools/](src/soulmap/devtools/), canonical format, lint, eval, and packaging entry points
- [docs/](docs/), developer, tester, privacy, operations, and upload guidance

## Quick start

```bash
uv python install 3.11
bash scripts/bootstrap_venv.sh
uv run soulmap format
uv run soulmap lint
uv run soulmap test -n auto -q
```

`bash scripts/bootstrap_venv.sh` now syncs the local environment from `uv.lock` and
targets Python 3.11 explicitly.

## Build artifacts

```bash
uv run soulmap build
uv run soulmap dev
```

`uv run soulmap dev` runs a persistent watcher until you stop it with Ctrl+C. Use
`uv run soulmap dev --once` for a one-shot build, verification, extraction, and audit.

Outputs:

- `dist/soulmap-ai.zip`, standard knowledge archive without `.claude-plugin/`
- `dist/soulmap-ai.skill`, Claude Code plugin-aware archive with its plugin manifest and marketplace metadata
- `.soulmap/zip/` and `.soulmap/skill/`, verified extracted trees refreshed by `uv run soulmap dev` as watched sources change

For packaging and upload details, see [docs/operations/UPLOAD.md](docs/operations/UPLOAD.md).

## Distribution boundary

The Python wheel and source distribution are local developer/test tooling surfaces. They
provide the `soulmap` CLI and repository validation code, but they are not standalone
knowledge-base runtimes and do not replace the repository's `skills/` source tree.

For Claude Code, use the Claude plugin-aware `dist/soulmap-ai.skill` archive and its
`.claude-plugin/plugin.json` manifest. For Claude.ai Custom Skills or another AI assistant
that can read Markdown, use the standard `dist/soulmap-ai.zip` archive and follow the
[Claude-first distribution guide](docs/operations/UPLOAD.md). The ZIP is portable knowledge,
not a promise that another platform will execute it as a native Skill. The Python
distribution is not an AI Skill installer.

## Where to start

- doctrine and package truth: [SOULMAP.md](SOULMAP.md)
- structural source of truth: [docs/engineering/repo-contract.md](docs/engineering/repo-contract.md)
- safety architecture, end to end: [docs/engineering/safety-architecture.md](docs/engineering/safety-architecture.md)
- intentional architecture limitations: [docs/engineering/known-limitations.md](docs/engineering/known-limitations.md)
- Library vs Framework boundary: [docs/engineering/library-vs-framework.md](docs/engineering/library-vs-framework.md)
- project roadmap: [docs/ROADMAP.md](docs/ROADMAP.md)
- developer workflow: [docs/engineering/DEV.md](docs/engineering/DEV.md)
- testing and eval workflow: [docs/engineering/TESTER.md](docs/engineering/TESTER.md)
- privacy and operations: [docs/operations/PRIVACY.md](docs/operations/PRIVACY.md), [docs/operations/OPERATIONS.md](docs/operations/OPERATIONS.md)

## For Claude Code and repository maintainers

Use [AGENTS.md](AGENTS.md) as the repository contract when working in this checkout.
It covers project shape, build and test commands, and workflow rules, and points to
[SOULMAP.md](SOULMAP.md) for SoulMap's own doctrine. `CLAUDE.md` is a symlink to
`AGENTS.md`, so Claude Code reads the same repository contract.

If this checkout also contains local workflow layers, treat them as supplemental only:

- [`.claude/`](.claude/) for the local Claude workflow layer, see
  [`.claude/README.md`](.claude/README.md)

This layer does not replace [AGENTS.md](AGENTS.md).

For Claude Code plugin metadata preserved only in the `.skill` artifact, see
[.claude-plugin/README.md](.claude-plugin/README.md).

## Release posture

SoulMap should be shipped only when the repo still tells one consistent story across:

- doctrine
- safety
- packaging
- tests and evals
- public-facing claims

That discipline matters as much as any single framework or feature.
