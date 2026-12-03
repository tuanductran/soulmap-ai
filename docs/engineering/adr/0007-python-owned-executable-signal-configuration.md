---
status: Accepted
date: 2026-12-04
supersedes: ADR 0006
---

# ADR 0007: Python-Owned Executable Signal Configuration

## Status

Accepted. This ADR establishes the current ownership boundary for executable
detector expressions and deterministic signal-routing mappings. It supersedes
ADR 0006 as the current dependency-ownership reference. ADRs 0005 and 0006
remain historical records of the earlier decisions.

## Context

The repository contract assigns semantic knowledge and qualitative, AI-facing
guidance to shipped Skills Markdown, while Python owns executable configuration
and runtime integration. Python loads many Markdown phrase lists and guidance
tables by design; their being machine-readable does not alone make them Python
configuration.

An audit of Python consumers found two exceptions that cross this boundary:

- `skills/safety/dependency-detection.md` contained a table of six regular
  expressions. `dependency_detector.py` loaded each expression and passed it to
  `re.compile()` for executable matching.
- `skills/frameworks/life-direction.md` contained a Lens-to-signal-group table.
  `direction_detector.py` read that mapping to choose which signal groups drive
  the deterministic suggested-lens selection.

The previous dependency ADR explicitly classified regex expressions as Markdown
semantics. That was inconsistent with how the runtime compiles and executes
these expressions and with the Python-ownership rule for deterministic routing
mappings. Other audited Skill data consists of semantic phrases, labels used as
loader/schema interfaces, or user-facing guidance and remains Markdown-owned.

## Decision

Python owns data that directly configures deterministic execution, including
expressions compiled and run as code and mappings that determine runtime signal
routing. Specifically:

- The six dependency expressions and their diagnostic labels live in
  `DEPENDENCY_REGEX_PATTERNS` in
  `src/soulmap/runtime/knowledge/runtime_config.py`. The dependency detector
  validates and compiles those patterns without reading a regex table from
  Skills Markdown.
- The life-direction Lens-to-signal-group mapping lives in
  `DIRECTION_LENS_SIGNAL_GROUPS` in
  `src/soulmap/runtime/knowledge/runtime_config.py`. The corresponding
  `Lens signals` table is removed from `skills/frameworks/life-direction.md`.
- Numeric weights, thresholds, scoring controls, routing priorities, and policy
  switches remain Python-owned as before.

Skills Markdown remains the canonical source for semantic phrase groups and
user-facing guidance. In particular, dependency keywords, decision-seeking and
isolation cues, context-exclusion cues, and response guidance remain in
`skills/safety/dependency-detection.md`; life-direction phrase groups,
natural-language Lens routing guidance, and recommendations remain in
`skills/frameworks/life-direction.md`. Readable group labels and guidance-table
labels may remain as structural or semantic keys when their values are
human-authored knowledge or prose; this ADR does not migrate all Markdown data
merely because Python parses it.

The migration preserves the six regex expressions and the existing lens-to-
signal-group mapping exactly. It is not intended to change detector scores,
matching, routing, safety behavior, or user-facing wording.

## Rationale

Keeping executable expressions and behavior-selecting mappings in Python makes
the execution boundary explicit and reviewable. Keeping semantic phrase
vocabulary and qualitative guidance in Markdown preserves the repository's
knowledge-first authoring model and avoids moving user-facing content into
runtime code.

## Alternatives Considered

### Keep compiled regex expressions in Markdown

Rejected because the runtime compiles and executes them as programmatic match
patterns; the expressions are not merely explanatory or qualitative knowledge.

### Keep the Lens-to-signal-group routing map in Markdown

Rejected because the mapping selects which detector signal groups control the
runtime's deterministic lens choice. Its values are behavior configuration, not
user-facing guidance.

### Move all parsed Markdown tables and phrase lists to Python

Rejected because parsing alone does not change ownership. Semantic phrases,
domain labels, and natural-language guidance intentionally remain editable in
their shipped knowledge files. The audit found no basis for broad migration of
those authored knowledge surfaces.

## Consequences

- ADR 0006 is superseded as the current dependency-ownership reference; ADR 0005
  remains an immutable historical record of the original Markdown migration.
- `runtime_config.py` is the single owner of the dependency regex tuple and the
  life-direction lens-signal mapping.
- The two Skills sources retain their semantic phrases and qualitative guidance
  but no longer contain those executable structures.
- Regression and ownership-contract tests verify the exact configuration and
  guard against reintroducing it into Markdown.
- Future changes to these patterns or the lens-to-group mapping require Python
  runtime configuration changes and corresponding regression tests. Changes to
  the authored phrase vocabulary or guidance remain in Skills Markdown.
