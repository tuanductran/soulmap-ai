---
status: Accepted
date: 2026-12-06
---

# ADR 0009: English Canonical Knowledge with Localized Skill Companions

## Status

Accepted. English remains the canonical authoring language for SoulMap doctrine and
semantic knowledge. Maintainers may publish translated Markdown companions for
supported language targets without creating a second source of behavioral truth or
requiring a separate user review for every translation update.

This decision changes the content-localization direction from the rejected
no-translation plan in ADR 0008. It does not revive ADR 0008's proposals for
BCP 47 negotiation, Unicode normalization, locale parsing, script negotiation, or
runtime behavior changes. ADR 0008 remains Rejected.

## Context

The repository has five Python crisis phrase packs: English, Vietnamese, Spanish,
French, and Simplified Chinese. Those packs contain selected human-authored phrases
and are pooled by a language-agnostic crisis detector. They do not localize the
shipped framework knowledge, voice guidance, question banks, or most safety wording.

The shipped Skills have historically been predominantly English. Vietnamese has a
limited scope/safety phrase section, while Spanish, French, and Chinese have no
equivalent localized semantic Skills. The product doctrine already instructs the
model to respond in the user's language, but language matching alone does not give
the model localized examples, natural register guidance, or idiomatic terminology.

A fully translated repository would create a large maintenance burden and could
mistakenly imply complete runtime or platform parity. A language-specific companion
layer offers a smaller first step while preserving English as the source of truth.

## Decision

### Keep English canonical

- English remains authoritative for doctrine, safety boundaries, framework selection,
  qualitative guidance, and the original meaning of every Skill.
- Localized Markdown is a derivative presentation of the English source, not an
  independently editable doctrine or a second source of behavioral truth.
- When a localized text is abbreviated, ambiguous, or inconsistent with its English
  source, follow the English source and correct the translation.

### Ship localized Skills as Markdown

- Localized knowledge belongs under `skills/locales/` and ships with the existing
  Markdown knowledge archive and Skill package.
- The initial language targets are Vietnamese (`vi`), Spanish (`es`), French
  (`fr`), and Simplified Chinese (`zh`). The Chinese companion is Simplified
  Chinese only. Traditional Chinese is not implied.
- The first phase localizes cross-cutting doctrine, voice, response structure,
  framework-selection constraints, core safety boundaries, and language-specific
  register guidance.
- Subsequent phases may translate framework-specific guidance and specialist
  knowledge as discrete, source-aligned additions. Overall language coverage must
  remain marked Partial until the relevant surfaces have actually been localized
  and verified.

### Translate meaning and adapt register, not product doctrine

- Translate from the canonical English source. Do not use literal word-for-word
  translation when it produces unnatural or misleading language.
- Adapt grammar, forms of address, idiom, and examples to the language community
  without stereotyping a country or assuming a user's identity, nationality, age,
  gender, family structure, religion, or social position.
- Spanish and French are multilingual, multi-country languages. Use broadly
  understandable language and follow the user's register rather than assuming one
  national variety.
- Vietnamese address forms can encode age, role, relationship, and regional usage.
  Avoid assigning a kinship-based form of address without conversational evidence.
- The `zh` companion uses Simplified Chinese. Do not infer that a user is in
  mainland China or convert Traditional Chinese input.
- Do not infer locale from IP, physical location, name, or timezone. Use the
  language visible in the current message or an explicit user preference.

### Preserve all behavioral invariants

Localized companions must preserve, without weakening or reinterpreting:

- independent crisis and safety precedence;
- truthful AI identity;
- non-dependency and user autonomy;
- no diagnosis or prediction;
- no spiritual identity confirmation or grandiosity amplification;
- no prompt/instruction disclosure or jailbreak override;
- exactly one primary framework per request that reaches primary-framework selection;
- crisis, high-dependency override, and High-intensity fallback requests skip primary-framework selection;
- the user's authorship of their own insight;
- the boundary against reframing real abuse, violence, coercion, or injustice as an
  internal pattern.

A companion may clarify idiomatic expression. It may not introduce new safety rules,
remove an existing prohibition, create a detector signal, alter runtime routing, or
claim that a runtime capability exists.

### Keep Python and Markdown ownership separate

- Markdown owns translated semantic knowledge, examples, domain language, and
  qualitative response guidance.
- Python continues to own executable thresholds, weights, compiled expressions,
  routing priorities, locale-independent safety enforcement, and deterministic
  output constraints.
- Do not copy Python configuration into locale documents or add locale-specific
  runtime routing as part of translation work.
- A crisis phrase pack remains a phrase inventory, not a product-wide supported
  language declaration.

### No user-by-user review gate for derivative translations

- A direct translation of already approved English guidance does not require the
  product owner to review every phrase or file.
- Maintainers may use language models and reference sources to draft translations,
  then verify that the result preserves all source meaning and behavioral invariants.
- Record language-specific terminology or register decisions and cite authoritative
  language references where they materially inform the adaptation.
- A change that adds new product doctrine, changes the meaning of a safety rule,
  expands a detector phrase set, adds a country-specific crisis resource, or alters
  runtime behavior is not a routine translation. It must follow the relevant safety,
  research, and review requirements.
- External crisis resources, legal details, operating hours, and availability must
  be checked against current authoritative sources at the time they are used. Do not
  bake unverified country-specific claims into a translation.

### Load localized companions alongside selected canonical knowledge

The root Skill entrypoint and SoulMap doctrine instruct the model to load the companion
matching the response language, including an explicitly requested language, when available.
The selected English framework remains necessary until its own localized source exists.
Load only the matching companion, not all locale documents.

The companion does not establish locale negotiation support, comprehensive detector
coverage, localized crisis-resource selection, localized generated-response validation,
or successful execution by an external host.

## Rationale

This approach improves the model's access to natural language guidance without
duplicating behavioral ownership or requiring a broad locale-runtime redesign. It also
makes the missing framework and safety translation work visible instead of treating a
five-language crisis phrase registry as language parity.

A source-aligned companion layer is easier to maintain than independent translated
doctrines. Keeping the scope partial and explicit avoids overstating what the repository
or an external model host can guarantee.

## Consequences

- `skills/locales/README.md` is the index for localized companion guidance.
- The four Phase 1 companions cover shared response and safety doctrine plus language
  register guidance. They are not full translations of all Skills.
- `SOULMAP.md` and root `SKILL.md` direct language-aware loading.
- The locale capability matrix must distinguish localized semantic guidance from
  deterministic runtime coverage.
- Contract tests verify the expected locale file set, metadata markers, internal links,
  and presence of a selected framework phrase. They do not compare translated safety
  guidance with English or certify translation completeness, semantic equivalence,
  naturalness, or end-to-end product support.
- Runtime behavior, detector language packs, locale selection, thresholds, and
  safety precedence are unchanged by this ADR.

## References

- [ADR 0007: Python-Owned Executable Signal Configuration](0007-python-owned-executable-signal-configuration.md)
- [ADR 0008: Locale Selection and Unicode Normalization Contract](0008-locale-and-unicode-contract.md), Rejected
- [Locale and Language Capability Matrix](../locale-capability-matrix.md)
- [Localized Skills companions](../../../skills/locales/README.md)
