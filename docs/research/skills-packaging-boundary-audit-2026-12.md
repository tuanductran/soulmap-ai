# Agent Skills and shipped-knowledge boundary audit

Date: 2026-12-04

## Scope and method

This review covered the root Agent Skills entrypoint, the current repository and
packaging contracts, the runtime source registry, the current contents of the
shipped `skills/` tree, relevant internal `templates/` resources, and the
history of earlier knowledge migrations.

The review distinguishes three different questions:

- Is a document valid Markdown or a valid Agent Skills entrypoint?
- Is its content appropriate to ship as AI-facing product knowledge?
- Is it a runtime source that must remain at its registered path?

A document can pass structural validation and still be in the wrong distribution
boundary. Conversely, a file can contain the word "internal" while correctly
describing a boundary that the shipped product must enforce.

## Relevant history

- Commit `983c7e0` made `templates/` internal-only and removed it from both Skill
  artifacts. It records that `response-structure.md`, `redirect-templates.md`,
  and `quick-reference.md` had already moved into `skills/meta/` because they
  contain live response guidance. Those files remain shipped.
- Commit `ac072317` moved `strategic-direction-2026.md` out of shipped knowledge
  after discovering that a roadmap of aspirational features was being loaded as
  product truth. It added a content-based guard against files that explicitly
  declare themselves internal.
- The same commit explicitly reviewed and retained `founder-personal-brand.md`
  because it contains the founder voice used in public copy, not an unshipped
  feature plan. A later privacy review removed private founder calibration details
  and kept only a boundary directing such material to an access-controlled space.
- Commit `182bac0` deliberately kept founder numerology free of names, dates, and
  other personal identifiers. This audit changes its distribution classification,
  not that historical privacy decision.

## Relationship to the 2026-10 quality audit

The earlier quality audit primarily assessed safety, evidential framing, and whether
content needed correction. This audit answers a separate distribution question:
whether a safe and accurate document belongs in the shipped conversational knowledge
base at all.

The 2026-10 audit explicitly noted that content-pillar percentage allocations were
internal editorial planning, but made no content-safety change at that time. This
review now moves that planning material to `templates/` so the package boundary
matches its actual purpose. The earlier review of founder numerology and the
numerology profile established non-identifying, non-evidential framing; those
privacy and epistemic decisions remain intact, while founder/product-specific tone
calibration is reclassified as internal. Earlier visual-identity reviews corrected
unsupported claims and product-status wording; the remaining aspirational design
direction is still internal planning, not shipped response guidance.

## Resources reclassified as internal

The following material is useful to maintainers or to SoulMap's own product and
brand work, but is not needed as shipped conversational knowledge:

| Previous path | Internal path | Reason |
| --- | --- | --- |
| `skills/brand/content-pillars.md` | `templates/content-pillars.md` | Editorial strategy, content-volume allocation, founder-fit themes, and market-facing content planning |
| `skills/brand/visual-identity.md` | `templates/visual-identity.md` | Aspirational UI, audio, and motion design direction; not current runtime behavior or shipped interface capability |
| `skills/spiritual/founder-numerology.md` | `templates/founder-numerology.md` | Founder-specific symbolic tone anchors, not user-facing numerology guidance |
| `skills/spiritual/numerology-profile.md` | `templates/numerology-profile.md` | Product-level internal tone calibration, not a user-facing numerology framework |
| Section `Integration Roadmap` in `skills/frameworks/somatic-wellbeing.md` | `templates/somatic-integration-roadmap.md` | Future product integrations are planning material, not current capabilities |

The somatic framework itself remains in `skills/frameworks/somatic-wellbeing.md`.
Its detection signals, detection policy, and guidance remain in place for the
Python-owned runtime source registry. Only the future-integration section moved.

The writing resources no longer link to the internal content-pillar document.
`reflection-to-page.md` owns the anti-reengagement ending rule, and
`platform-shapes.md` points to that source. Internal social and founder-copy
templates link to the internal content-pillar resource within `templates/`.
The astrology and tarot symbolic lenses no longer link to the internal
numerology profile; they point to `numerology-chakra-policy.md` for the shared
symbolic-use and consent boundaries that remain appropriate to ship.

## Resources deliberately retained

- `skills/brand/founder-personal-brand.md` remains because its current content is
  public founder voice and copy guidance. It explicitly excludes private founder
  source notes; this audit does not reverse the earlier decision recorded in
  `ac072317`.
- `skills/brand/surfaces-and-scope.md` remains because its internal/public/live
  surface distinction is a product boundary that prevents internal strategy from
  being echoed to users as certainty.
- `skills/brand/brand-positioning.md` and `message-hierarchy.md` remain the
  canonical bounded product-positioning and public-message references.
- Registered framework and safety Markdown sources remain in `skills/`. Their
  content is consumed by the runtime or needed for live response behavior; moving
  them based on a keyword scan would break ownership contracts.
- The former `templates/` response documents remain in `skills/meta/` because
  their role is live response behavior, not internal marketing or product planning.

## Agent Skills conformance work

The root `SKILL.md` remains the single shipped entrypoint. Its description now
states the user intents that should activate SoulMap and the near-miss tasks that
should not. The entrypoint remains concise and uses progressive-disclosure links;
the repository's nested knowledge taxonomy is preserved.

The Markdown contract now recognizes the optional specification fields
`compatibility`, `metadata`, and `allowed-tools`, checks compatibility's
1-500 character limit, validates string scalar types, rejects empty descriptions
and optional scalar fields, and detects duplicate top-level and metadata keys.
The repository's lightweight parser accepts block-style string-to-string metadata
mappings (and an empty `{}` map); it does not claim to parse every YAML flow form. Supporting knowledge Markdown
still has no Agent Skills front matter.

A 20-query trigger dataset contains ten positive and ten negative cases. CI checks
its shape and keeps the expected description synchronized with `SKILL.md`.
Actual model invocation is intentionally a manual Claude Code evaluation: run each
query three times in fresh sessions and inspect whether the `soulmap-ai` Skill is
invoked. The fixture test is not presented as proof of model trigger performance.

## Preserved boundaries and non-goals

- No detector, selector, threshold, routing priority, crisis gate, or safety
  behavior changed.
- No registered runtime knowledge source was moved.
- `skills/` remains the shipped knowledge surface; `templates/` remains excluded
  from both `dist/soulmap-ai.zip` and `dist/soulmap-ai.skill`.
- Moving a file to `templates/` changes package inclusion only. It does not make
  the repository private or erase the file from Git history. No history rewrite
  was performed.
