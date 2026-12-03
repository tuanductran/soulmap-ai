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
  `name` and `description`. Optional Agent Skills metadata such as `license`
  may be included when applicable.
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
