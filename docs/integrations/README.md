---
title: "SoulMap AI, Claude integration guide"
description: "Claude Code plugin manifest, Claude.ai Custom Skills packaging, and Claude deployment guidance."
doctrine_source: "SOULMAP.md"
soulmap_version: "0.16.0"
---

# Claude integration guide

Claude is the primary integration target for SoulMap. This guide covers the Claude Code plugin, Claude.ai Custom Skills, and the distinction between those packaging formats.

The behavioral source of truth remains **SOULMAP.md** and the supporting Markdown under **skills/**. Platform metadata describes how Claude discovers the Skill; it must not duplicate product doctrine.

Start with the canonical [Skill entrypoint](../../SKILL.md) and [SoulMap doctrine](../../SOULMAP.md). The Skill entrypoint identifies the supporting [orchestration guide](../../skills/meta/orchestration.md) and the other knowledge resources Claude should load only when relevant.

## Build the artifacts

~~~bash
uv run soulmap build
uv run soulmap dev --once
~~~

The build produces:

- **dist/soulmap-ai.skill** - Claude Code plugin-aware archive. It contains the canonical knowledge files plus **.claude-plugin/plugin.json** and the Git marketplace catalog.
- **dist/soulmap-ai.zip** - portable knowledge archive. It contains **SKILL.md**, **SOULMAP.md**, **LICENSE**, and the supporting **skills/** directory, without Claude-specific plugin metadata.

## Claude Code plugin

### Plugin layout

The Claude Code plugin root has this layout:

~~~text
soulmap-ai/
├── .claude-plugin/
│   ├── plugin.json
│   └── marketplace.json
├── SKILL.md
├── SOULMAP.md
├── LICENSE
└── skills/
    ├── frameworks/
    ├── meta/
    ├── safety/
    ├── voice/
    └── ...
~~~

Claude Code reads the plugin manifest from **.claude-plugin/plugin.json**. Other component directories belong beside **.claude-plugin/** at the plugin root, not inside it.

### Manifest fields used by SoulMap

The manifest follows Anthropic's [Plugins reference - plugin manifest schema](https://code.Claude.com/docs/en/plugins-reference).

| Field | Purpose in this plugin |
| --- | --- |
| **$schema** | Editor autocomplete and JSON validation using the published Claude Code plugin manifest schema. Claude Code ignores this field at runtime. |
| **name** | Stable kebab-case identifier: **soulmap-ai**. |
| **displayName** | Human-readable product name: **SoulMap AI**. Requires Claude Code **v2.1.143 or later**. |
| **version** | Must match the repository release version. |
| **description** | Short discovery description, not a replacement for the Skill instructions. |
| **author** | Maintainer name and public contact/profile details. |
| **homepage**, **repository** | Canonical documentation and source locations. |
| **license** | SPDX license identifier: **MIT**. |
| **keywords** | Search and discovery terms. |
| **skills** | Adds the repository root with **["./"]** to the default **skills/** scan, where the single canonical **SKILL.md** lives. |

The root Skill points to the supporting Markdown in **skills/**. Those files are knowledge resources, not separate plugin Skills. The marketplace entry intentionally omits a **skills** override: a marketplace-root override would replace the default scan and could make marketplace installs differ from local **--plugin-dir** use. The Library builder reads Skill paths from **plugin.json**; release verification rejects marketplace Skill-path overrides. Today the root **SKILL.md** is the only Skill entrypoint, while future `skills/<skill-name>/SKILL.md` entries remain discoverable through the default scan.

The manifest is optional in Claude Code generally, but SoulMap keeps it explicit so plugin identity, version, metadata, and root Skill discovery are machine-readable. Only **name** is required by the manifest schema; the additional fields above are intentional project metadata.

### Validate and test

Validate the built plugin artifact so the CLI checks the exact files that will ship. The repository root also contains a maintainer **CLAUDE.md**; Claude Code does not load that file as plugin context, and it is excluded from the release archives.

~~~bash
uv run soulmap build
tmp_dir="$(mktemp -d)"
unzip -q dist/soulmap-ai.skill -d "$tmp_dir/soulmap-ai"
claude plugin validate "$tmp_dir/soulmap-ai" --strict
claude --plugin-dir "$tmp_dir/soulmap-ai"
~~~

The manifest explicitly sets **skills: ["./"]** because the repository also has a **skills/** directory. Custom **skills** paths add to the default scan; this declaration adds the plugin root and does not replace the default scan. Without it, the root **SKILL.md** would not load automatically because the repository has a **skills/** directory. The repository currently ships no **SKILL.md** under **skills/**, so the default scan adds no additional Skills. The root **SKILL.md** is the only current Skill entrypoint, while files under **skills/** remain supporting Markdown resources referenced by that Skill. Future `skills/<skill-name>/SKILL.md` entries will remain discoverable through the default scan. The **./** path is used instead of **.** because **.** failed manifest validation before Claude Code v2.1.221. The **displayName** field requires Claude Code v2.1.143 or later. The validator checks the plugin manifest and declared component frontmatter; the local plugin launch is the runtime smoke test.

Test representative prompts and confirm the Skill loads the linked doctrine and supporting knowledge. CLI validation does not replace the repository's tests, safety evaluations, packaging checks, or a live behavior review.

### Marketplace and directory publishing

The Git marketplace catalog remains available in **.claude-plugin/marketplace.json** for repository-based Claude Code distribution. Public community submission is a separate review process; follow the current [Claude Code plugin sharing and submission guide](https://code.Claude.com/docs/en/plugins). Anthropic lists a [Claude.ai submission form](https://Claude.ai/admin-settings/directory/submissions/plugins/new) for eligible Team/Enterprise organizations and an [Anthropic Console form](https://platform.Claude.com/plugins/submit) for individual authors.

## Claude.ai Custom Skills

Claude.ai Custom Skills use a different upload wrapper from the Claude Code plugin archive. The custom Skill ZIP must contain a named folder at its root and a lowercase **skill.md** file inside that folder.

1. Build the standard archive using `uv run soulmap build`.
2. Extract **dist/soulmap-ai.zip** into a staging directory named **soulmap-ai/**.
3. In that staging copy only, rename **SKILL.md** to **skill.md**. Do not rename the canonical repository file.
4. ZIP the **soulmap-ai/** folder itself so it is the single top-level entry in the resulting archive.
5. In Claude, open **Customize → Skills → + → Create skill → Upload a skill**, upload the ZIP, enable the Skill, and test it with representative prompts.

Do not upload **dist/soulmap-ai.skill** as a Claude.ai Custom Skills ZIP. That archive preserves Claude Code plugin metadata and has files at its archive root; it is not the named-folder wrapper required by Claude.ai.

Official references: [How to create custom skills](https://support.Claude.com/en/articles/12512198-how-to-create-custom-skills) and [Use Skills in Claude](https://support.Claude.com/en/articles/12512180).

## Claude API

Claude API Skills are a separate integration surface from Claude.ai Custom Skills and Claude Code plugins. Follow the current [Claude API Skills guide](https://platform.Claude.com/docs/en/build-with-claude/skills-guide) for its API upload contract; do not assume that a Claude.ai ZIP or a Claude Code plugin archive can be submitted unchanged.

## Compatibility policy

Treat **SOULMAP.md** as the canonical doctrine and **soulmap_version** front matter as the exact package compatibility marker. The Markdown contract checks both; this policy defines the required human review after that static check.

| Change type | Required Claude action |
| --- | --- |
| Editorial patch with no behavior, safety, upload-set, or Claude workflow change | Review the affected guide only; no Claude deployment update is required. |
| Doctrine, safety, framework-priority, routing, or response-boundary change | Review the root Skill and all Claude guides, rebuild the artifacts, update active Claude deployments, and complete manual acceptance. |
| Knowledge upload-set or packaging-boundary change | Review the **.skill** and **.zip** member sets, verify referenced resources are present, and update the affected Claude distribution surfaces. |
| Claude UI, lifecycle, limits, or supported-file-type change | Update the affected guide, record the verification date, and complete manual acceptance on that Claude surface. |
| Unsupported or behaviorally incompatible Claude surface | Mark that Claude surface unsupported rather than weakening doctrine or claiming compatibility without evidence. |

## Updating Claude deployments

When a new SoulMap release ships:

1. Run `uv run soulmap build` and verify both artifacts.
2. For Claude Code, validate the extracted plugin archive, test it with `claude --plugin-dir`, and update the Git marketplace or submit the plugin through Anthropic's current review process.
3. For Claude.ai Custom Skills, create the named-folder ZIP from the standard archive, rename **SKILL.md** to lowercase **skill.md** in the staging copy, then upload and enable it.
4. For Claude API Skills, follow the separate API upload contract in the [Claude API Skills guide](https://platform.Claude.com/docs/en/build-with-claude/skills-guide); do not reuse either Claude Code or Claude.ai archives without checking that contract.

## Packaging and release rules

- Keep **SKILL.md** as the canonical root entrypoint in the repository.
- Keep all product doctrine and knowledge in Markdown. The Python layer builds, validates, and packages; it does not replace the knowledge source.
- Keep plugin metadata under **.claude-plugin/** and plugin components at the plugin root.
- Keep the release version in **pyproject.toml**, **plugin.json**, **marketplace.json**, and this guide's **soulmap_version** metadata synchronized. The root **SKILL.md** carries identity and discovery metadata, not a release version.
- Verify both archives, their exact member sets, extracted contents, and SHA-256 integrity before release.

For the canonical repository packaging boundary and release workflow, see [UPLOAD.md](../operations/UPLOAD.md) and the [repository contract](../engineering/repo-contract.md).
