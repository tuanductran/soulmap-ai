# Content Contract (Markdown)

This repository is content-first. Many automated tools (including AI tooling) can
accidentally damage structure if they rewrite files without respecting the repo's
conventions. This document defines the non-negotiable constraints that keep the
knowledge base stable.

## File naming

- Use kebab-case for Markdown filenames.
- Do not use underscores (`_`) in Markdown filenames.

Examples:

- ✅ `numerology-profile.md`
- ❌ `numerology_profile.md`

## Metadata ownership

YAML front matter is reserved for files that are actual machine-discovered entrypoints
or carry a separate documented integration contract:

- The root `SKILL.md` is the shipped Agent Skill entrypoint and must declare
  `name` and `description`. Optional Agent Skills fields are `license`,
  `compatibility` (1-500 characters), `metadata` (a block-style string-to-string mapping), and
  `allowed-tools` (a space-separated string; experimental). The validator enforces
  the required name/description limits, compatibility length, optional-field shapes,
  duplicate-key checks, and unknown top-level-key rejection.
- A future `skills/<skill-name>/SKILL.md` is also an Agent Skill entrypoint and
  must follow the Agent Skills metadata contract.
- Supporting knowledge files under `skills/**/*.md` are Markdown resources loaded
  through the root Skill's progressive-disclosure links. They must not contain YAML
  front matter.
- `docs/integrations/**.md` may declare its documented integration metadata, which
  the repository validates against doctrine and package version.
- `templates/` is internal-only and does not require front matter.

The repository enforces these distinctions via `uv run soulmap markdown-contract`
and the packaging contract tests.

## Source hygiene

Tracked Markdown must not contain:

- absolute local filesystem paths
- source-specific bundle names
- temporary working paths
- metadata markers copied from import or extraction output

If source material is sensitive or source-specific, rewrite it into abstractions and
reusable patterns before it enters `skills/`, `templates/`, or `docs/` (`templates/` is
internal-only, but the same sensitivity rule still applies there).

The repository enforces this via `uv run soulmap markdown-contract`.

## Ordered lists

This repo uses sequential ordered-list numbering:

```md
1. first
2. second
3. third
```

Do not normalize ordered lists to repeated `1.` markers. Repo checks and release tooling
expect sequential numbering.

## Formatter safety (preserve entrypoint metadata)

Some Markdown formatters can rewrite or relocate YAML front matter.

To avoid structural damage:

- Use the canonical `uv run soulmap format` and `uv run soulmap lint` commands.
- Keep front matter intact in actual entrypoints such as the root `SKILL.md` and
  integration guides. Supporting Markdown under `skills/` has no front matter to
  preserve.

## Skill discovery and trigger evaluation

The root Skill description must explain both the work SoulMap performs and the user
requests that should activate it. Keep it within the Agent Skills 1-1024 character
limit and make near-miss boundaries explicit without turning the description into a
full behavior manual.

The balanced prompt set lives in
`evals/datasets/agent_skills_trigger_cases.json`. It contains positive and negative
queries with rationales. Its contract test validates the dataset and keeps its
description synchronized with root `SKILL.md`; it does not claim to measure model
invocation.

For an actual trigger evaluation, install the built Skill in a clean Claude Code
environment and run each query in an independent session three times. Observe whether
Claude Code invokes the `Skill` tool for `soulmap-ai`. A positive query passes when
the invocation rate is above 0.5; a negative query passes when it is below 0.5. These
0.5 thresholds are repository review heuristics, not Agent Skills specification rules.
Record
the invocation evidence and review false positives and false negatives before
changing the description. This manual client-level evaluation is separate from
deterministic repository CI.
