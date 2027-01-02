# Localized Skills companions

This directory contains language-specific companion guidance derived from the canonical English SoulMap doctrine and Skills. These files are shipped semantic knowledge, not runtime locale configuration and not independent claims of language parity.

## Available companions

- [Vietnamese](vi.md) - Vietnamese (vi)
- [Spanish](es.md) - neutral pan-Hispanic Spanish (es)
- [French](fr.md) - broadly understandable French (fr)
- [Simplified Chinese](zh.md) - Simplified Chinese (zh)

## Loading and precedence

1. Read [the canonical doctrine](../../SOULMAP.md) first.
2. Select the user's current response language from the message itself or an explicit user preference. Do not infer it from location, nationality, name, IP address, or timezone.
3. Load the matching companion when one exists. The zh companion is Simplified Chinese only. It is not a Traditional Chinese (zh-Hant) guide.
4. Load [orchestration](../meta/orchestration.md) and relevant safety or voice sources as usual. When a request reaches primary-framework selection, load the selected framework; crisis and high-dependency overrides and High-intensity fallback skip that selection. For Grief, Existential, Inner Parts, Life Direction, Soulmate Longing, or Partnership Patterns, also load only the matching section from [localized framework companions](frameworks/README.md). When the English Relationship Reflection guide is loaded as supporting knowledge, load only its matching section from that same guide. It is not a primary framework and does not change routing.
5. The English source remains authoritative when a localized summary is abbreviated or unclear. A companion may clarify idiom and register, but it cannot override doctrine, change framework priority, add a safety exception, or invent runtime coverage.

## Coverage boundary

These are Phase 1, Phase 2, Phase 3, and Phase 4 localized companions. They translate the cross-cutting response contract, voice, framework-selection constraints, core safety boundaries, and language-specific interaction guidance. They do not yet fully translate every framework, question bank, specialist topic, brand guide, spiritual lens, writing resource, detector signal, or runtime message. Phase 2 adds concise localized summaries for Grief, Existential, Inner Parts, and Life Direction. Phase 3 adds summaries for Soulmate Longing and Partnership Patterns in all four target languages. Phase 4 adds a supporting summary for Relationship Reflection in all four target languages. The full English source remains mandatory for every selected framework. Treat overall localized semantic coverage as **partial**.

The companions are derivative documents. When the canonical English source changes, update the companions in the same workstream where practical and keep the meaning aligned. Do not copy executable thresholds, routing maps, detector patterns, policy switches, or other executable runtime configuration into these files.

## Localization principles

- Translate meaning, not English syntax or idioms.
- Use accessible, contemporary language. Do not imitate a national stereotype or assume the user's identity, beliefs, family structure, age, gender, class, or region.
- Mirror the user's own register and forms of address when safe and natural. When uncertain, choose wording that avoids unsupported relationship or identity assumptions.
- Do not add culturally specific spiritual claims, social expectations, diagnoses, or family obligations.
- Do not localize crisis telephone numbers, operating hours, or legal/emergency claims by memory. Verify region, provider, contact method, and current availability at response time.
- A localized guide does not mean automatic detectors, resource selection, validators, or the production host support that language end to end.
