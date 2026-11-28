# Claude Code Plugin Metadata

This directory contains the metadata Claude Code reads for the SoulMap plugin.

## Files

- **plugin.json** is the plugin manifest. It defines the canonical plugin identity, release metadata, discovery information, and the root Skill location.
- **marketplace.json** is the Git-based marketplace catalog retained for repository-based Claude Code distribution compatibility.

The canonical manifest reference is the [Claude Code Plugins reference](https://code.Claude.com/docs/en/plugins-reference).

## Manifest contract

- The manifest lives at **.claude-plugin/plugin.json**.
- The plugin identifier is **soulmap-ai**; **displayName** is the user-facing label and requires Claude Code **v2.1.143 or later**.
- The single current Skill entrypoint is the repository-root **SKILL.md**. Only **plugin.json** declares **skills: ["./"]**, adding the plugin root to the default **skills/** scan. The marketplace entry intentionally omits a **skills** override: a marketplace-root override would replace the default scan and could make marketplace installs differ from local **--plugin-dir** use. The Library builder reads Skill paths from **plugin.json**, and release verification rejects marketplace Skill-path overrides. Files under **skills/** remain supporting Markdown resources; future `skills/<skill-name>/SKILL.md` entries remain discoverable through the default scan.
- Supporting reflective knowledge remains in the root **skills/** directory. These Markdown files are resources referenced by the root Skill, not independent Skill entrypoints.
- The manifest is metadata only. Product doctrine and behavioral guidance stay in **SOULMAP.md** and **skills/**.

## Distribution boundary

- Both **plugin.json** and **marketplace.json** are included in **dist/soulmap-ai.skill**.
- The standard **dist/soulmap-ai.zip** excludes **.claude-plugin/** and remains the platform-neutral Markdown knowledge archive.
- This README is repository-only and excluded from both archives.
- Do not move plugin components such as **skills/**, **commands/**, or **hooks/** inside **.claude-plugin/**. The directory is for plugin metadata; components live at the plugin root.
- Validate the extracted plugin directory with `claude plugin validate --strict`, then smoke-test it with `claude --plugin-dir`. Validate the built artifact rather than the repository checkout: the repository's root **CLAUDE.md** is maintainer context, is not loaded as plugin context, and is excluded from the release archives. The manifest uses **skills: ["./"]** because the repository also has a default **skills/** resource directory; this adds the plugin root as an additional Skill path. See the Claude integration guide for the exact commands.

The Git marketplace catalog supports repository-based Claude Code distribution. Public community submission is a separate review process; follow the current [Claude Code plugin submission guide](https://code.Claude.com/docs/en/plugins) and use the [Claude.ai submission form](https://Claude.ai/admin-settings/directory/submissions/plugins/new) or [Anthropic Console form](https://platform.Claude.com/plugins/submit), as appropriate for the publishing account.
