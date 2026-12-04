# Locale Capability Matrix

**Evidence snapshot:** 2026-12-04  
**Last reviewed:** 2026-12-04  
**Baseline:** `main` at the repository state inspected for this change  
**Purpose:** Inventory the checked-in implementation per locale and localization surface. This is not a rollout commitment or a claim of locale parity.

## Status definitions

Use the capability statuses defined by [Issue #1100](https://github.com/tuanductran/soulmap-ai/issues/1100):

- **Supported** - the contract, source evidence, qualified language review, regression coverage, and required CI are complete for the stated surface and locale.
- **Partial** - some implementation exists, but documented gaps remain material.
- **Unsupported** - no reviewed implementation exists for that surface and locale.
- **Not applicable** - the surface has no locale-dependent behavior.

A phrase pack, incidental translated phrase, locale-shaped input, or passing automated test is not sufficient to mark a locale Supported. This evidence snapshot has no independent qualified native-language approval for the locale-specific semantic surfaces, so no semantic surface is marked Supported.

## Locale inventory and scope

The repository explicitly inventories five language tags in its crisis-pack registry: English (`en`), Vietnamese (`vi`), Spanish (`es`), French (`fr`), and Chinese (`zh`). The `safety_zh.py` source module describes its phrase pack as Simplified Chinese, but the registry identifier `zh` does not encode a script subtag (`Hans` or `Hant`). The crisis registry test asserts exactly this set. This is a list of crisis phrase-pack identifiers, **not** a product-wide supported-locale list.

The repository does not define a canonical runtime target-locale list or region/script variant policy. The product owner approved the following provisional planning baseline in [Issue #1100](https://github.com/tuanductran/soulmap-ai/issues/1100):

- **Tier 0:** `en` as the source-language baseline.
- **Tier 1:** `vi`, `es`, `fr`, and conditional `zh-Hans`. The `zh-Hans` candidate remains conditional on confirming Simplified Chinese as an intended product target and resolving the generic `zh` registry/tag policy before runtime implementation.
- **Tier 2:** `pt`, `de`, `ja`, `ko`, `id`, `th`, `ar`, and `hi` remain demand-led, not committed for implementation.
- `zh-Hant` remains a separate candidate only if Traditional Chinese demand is established. Region variants are separate only when terminology, jurisdiction/resources, orthography, or delivery requires a distinct reviewed contract.

This is an approved **planning priority**, not a claim of current locale support and not blanket authorization to translate content, add phrase strings, or change runtime configuration. All implementation remains subject to the locale/Unicode contract, explicit unsupported-locale behavior, qualified independent language/domain review, adversarial fixtures, and required CI.

The matrix therefore:

- The matrix covers all five locale identifiers currently present in the registry and adds an explicit **all other BCP 47 tags** boundary. That boundary includes languages with no pack, regional variants, script variants, and language/region combinations not explicitly contracted.
- No claim is made that the five registered tags exhaust the languages or locales SoulMap may eventually need.
- Examples outside the current five-tag inventory include the demand-led Tier 2 candidates and regional/script variants such as `en-GB`, `es-MX`, `fr-CA`, `zh-TW`, and `zh-Hant`. Their appearance here does not establish runtime support or a commitment to implement them.
- The runtime strips subtags and selects by primary language for scope loading. Tags such as `en-GB` and `vi-VN` therefore select the authored English and Vietnamese sections respectively, although those region variants are not separately contracted or reviewed. Tags such as `zh-TW` and `zh-Hant` reduce to `zh`, but currently fail because the scope policy has no Chinese section; they do not select a Simplified Chinese scope. If a `zh` section is added later, the same lossy reduction could conflate Traditional and Simplified Chinese unless script-aware matching is designed first.
- Do not infer a user's locale from IP, geolocation, or message language. The current locale is caller-supplied only where the API contract accepts it.

## Capability matrix

| Runtime / product surface | English (`en`) | Vietnamese (`vi`) | Spanish (`es`) | French (`fr`) | Simplified Chinese phrase pack (`zh`, script not encoded) | Uncontracted aliases with authored primary section (`en-*`, `vi-*`) | Other tags without an authored primary section | Evidence and current boundary |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Locale input, validation, and negotiation | Partial | Partial | Unsupported | Unsupported | Unsupported | Partial | Unsupported | The selector accepts optional caller-supplied `language`. `scope_source.py` validates a BCP-47-style syntax and selects by primary subtag. `en-GB` and `vi-VN` therefore select English and Vietnamese sections, but those region variants are not separately contracted. `zh-TW` and `zh-Hant` reduce to `zh` and currently fail because no Chinese scope section exists. An explicit tag with no authored section raises when scope loading is reached; there is no fallback. The selector's Tier 1 crisis override returns before scope rules are loaded. When `language` is omitted or null, all authored sections are combined (currently English and Vietnamese). This is not full BCP 47 negotiation or RFC 4647 lookup/filtering. |
| Unicode normalization and shared text handling | Partial | Partial | Partial | Partial | Partial | Partial | Partial | Shared handling lowercases text, normalizes selected apostrophe characters, and collapses whitespace. It does not implement NFC/NFD normalization or general accent folding. Diacritics are not globally stripped. Canonically equivalent sequences are not established as equivalent. This is not locale-aware normalization conformance. |
| Crisis phrase detection | Partial | Partial | Partial | Partial | Partial | Partial | Partial | The same language-agnostic detector scans pooled phrase tuples from the five registered packs for every message, regardless of the caller-supplied locale; it does not identify the message language, select a locale-specific pack, or report which language matched. This also applies to regional aliases and tags without authored scope sections, but does not establish reviewed or comprehensive regional coverage. Sentence-level patterns and denial handling are also implemented in Python. Pack presence is not comprehensive crisis coverage. |
| Crisis-resource selection and localized emergency guidance | Partial | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | `SOULMAP.md` contains an English-language resource list and verification caveats, including selected regional starting points. The runtime does not negotiate locale, determine jurisdiction, or select and verify localized resources from a caller-supplied locale. Resource details and availability require current verification by the host before being stated as facts. |
| Scope classification: prohibited requests, Layer 1, and whitelist | Partial | Partial | Unsupported | Unsupported | Unsupported | Partial | Unsupported | English has the authored scope packs. Vietnamese has only a partial prohibited-request subset for diagnosis, prediction, jailbreak, and system extraction; Vietnamese whitelist and Layer 1 coverage is absent on `main`. Spanish, French, and Chinese scope sections are absent. An explicit locale selects only its matching authored section with no cross-language fallback; omitting or passing null for `language` combines all authored sections (currently English and Vietnamese). Deterministic phrase/substring matching is not general understanding of negation, quotation, mixed intent, or pragmatics. |
| Stage classification | Partial | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | `detect_stage()` scores user-message text against keyword signals loaded from the stage-classifier knowledge file. It accepts no locale and the checked-in keyword signals are English-oriented. Locale selection for scope classification does not localize stage classification. |
| Conversation synthesis and theme matching | Partial | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | The synthesizer matches explicit-request phrases, cross-session request phrases, and recurring emotional/value/conflict themes from Markdown knowledge. It accepts no locale and the checked-in signals are English-oriented. Host-supplied recurring-theme names do not make semantic matching locale-aware. |
| Dependency detection | Partial | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | The detector has no locale parameter and its semantic coverage is English-oriented. Vietnamese attribution handling in shared text utilities is not Vietnamese dependency detection. |
| Framework and emotional-intensity detectors | Partial | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | The selector invokes framework and intensity detector functions without forwarding the optional scope `language`. Their knowledge and tests are primarily English-oriented. A locale-aware scope classifier does not make grief, intensity, direction, framework, or other detector surfaces locale-aware. |
| Generated-response semantic safety validation | Partial | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | Structural response validation is language-neutral in intent, not semantic locale support. Content-level response safety patterns and banned-vocabulary checks are primarily English-oriented. The production LLM host/delivery adapter is outside this repository, so the repo cannot prove that an external host invokes all validators before every live response. |
| Generated-response structural validation | Partial | Partial | Partial | Partial | Partial | Partial | Partial | Checks such as response shape and bullet constraints are mostly language-independent mechanics, but punctuation handling is ASCII-only: question counting recognizes `?`, and sentence splitting recognizes `[.!?]`. Fullwidth Chinese punctuation such as `？` and `。` is not counted by these checks. Do not treat this row as semantic safety or localized response quality. |
| Shipped semantic knowledge, framework guidance, voice, and safety wording | Partial | Partial | Unsupported | Unsupported | Unsupported | Partial | Unsupported | `SOULMAP.md` and shipped `skills/` content are predominantly English. Vietnamese has a limited safety phrase section, not a complete translation of doctrine, frameworks, voice, or safety knowledge. Region aliases that resolve to English or Vietnamese sections inherit those same incomplete knowledge boundaries. |
| CLI, operator guidance, errors, and static user-facing copy | Partial | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | CLI/runtime explanations, errors, and repository operator guidance are primarily English. There is no complete localized CLI/static-copy surface or locale negotiation contract. Host-generated response language is outside this repository's direct control. |
| Public documentation and onboarding copy | Partial | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | Repository documentation and onboarding instructions are primarily English. A few language names or examples do not constitute translated documentation. `templates/` is internal-only and must not be mistaken for shipped localized content. |
| Packaging metadata and platform-specific install guidance | Partial | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | The package entry points and distribution/install guidance are English-oriented. The repo does not provide locale-specific package metadata or per-platform localized install instructions. The Python wheel/sdist is local tooling, not a localized end-user runtime. |

## Evidence by implementation surface

### Locale input and scope loading

- `docs/engineering/API.md` documents the optional `language` input on the framework selector and standalone safety-gate CLI.
- `src/soulmap/runtime/knowledge/scope_source.py` validates a BCP-47-style tag, reduces it to the primary subtag, and selects one authored Markdown section. It raises when that section is missing and scope loading is reached; the selector's Tier 1 crisis override returns before scope loading.
- `src/soulmap/runtime/routing/scope_classifier.py` passes the optional language to the scope source. When omitted, it loads all authored sections to preserve legacy safety coverage.
- `skills/safety/whitelist-blacklist-system.md` is the semantic source. On `main`, the Vietnamese section documents only limited prohibited-request coverage.
- `src/soulmap/runtime/knowledge/crisis_language_packs.py` defines `SUPPORTED_LANGUAGES`; `tests/unit/runtime/detectors/test_multilingual_crisis_detector.py` asserts the exact five-tag set `en`, `vi`, `es`, `fr`, `zh`. The constant name must not be interpreted as end-to-end locale support.
- Relevant tests include `tests/unit/runtime/knowledge/test_scope_source.py`, `tests/regression/test_vietnamese_safety_phrases.py`, and `tests/regression/test_routing_safety_gate.py`.

### Crisis detection and resources

- `src/soulmap/runtime/config/safety_en.py`, `safety_vi.py`, `safety_es.py`, `safety_fr.py`, and `safety_zh.py` contain static phrase packs.
- `src/soulmap/runtime/knowledge/crisis_language_packs.py` combines those packs into pooled tuples. It does not expose locale selection.
- `src/soulmap/runtime/detectors/crisis_detector.py` evaluates the pooled signals and its own sentence-level patterns.
- `tests/unit/runtime/detectors/test_multilingual_crisis_detector.py` and `tests/eval_regression/test_safety_evals.py` provide selected phrase/regression coverage; they do not establish complete language coverage or resource localization.

### Dependency, framework, and intensity detection

- `src/soulmap/runtime/detectors/dependency_detector.py` does not accept a locale argument.
- `src/soulmap/runtime/routing/framework_selector.py` invokes framework/intensity detector functions without passing the scope locale.
- The selector's locale field is therefore a scope-phrase selector, not a global locale setting for all detectors.

### Stage classification and conversation synthesis

- `src/soulmap/runtime/routing/stage_detector.py` classifies recent user messages using keyword signals loaded by `src/soulmap/runtime/knowledge/stage_classifier.py`; the detector has no locale argument.
- `src/soulmap/runtime/synthesis/conversation_synthesizer.py` matches explicit-request, cross-session request, and recurring-theme signals loaded by `src/soulmap/runtime/knowledge/synthesis_source.py`; the synthesizer has no locale argument.
- Both surfaces therefore remain English-oriented independently of the scope classifier's optional `language` field.

### Generated-response validation and host boundary

- `src/soulmap/runtime/guards/response_contract.py` checks structural response constraints.
- `src/soulmap/runtime/guards/resource_sanitizer.py` checks prohibited vocabulary/resource constraints.
- `src/soulmap/runtime/guards/response_safety_contract.py` checks content-level safety patterns that are primarily English-oriented.
- `docs/engineering/known-limitations.md` documents that the production LLM host and delivery adapter are not part of this repository. The host's response-language selection, localized resource delivery, and validator invocation are therefore **not assessed by this repository**. They are locale-dependent integration responsibilities, not a locale-neutral or Not applicable surface. Do not claim that this package guarantees the language of generated responses or that an external host invokes the validators unless the integration itself is audited.

### Knowledge, docs, and distribution

- `docs/engineering/repo-contract.md` defines `skills/` as shipped knowledge, `templates/` as internal-only, `docs/` as repository-published but not included in the Skill archives, and the two Skill archives as generated distribution artifacts.
- `SOULMAP.md`, `skills/`, root `SKILL.md`, and install guidance are primarily English. The presence of localized phrases in a safety section does not localize the broader product knowledge or packaging experience.

## Missing i18n coverage: tracked backlog

The following are **gaps evidenced by the current repository**, not proposed translations to generate immediately:

1. **Define product target locales and variants.** There is no canonical target list or priority policy. Decide language tags and script/region variants before implementing them; do not assume the five crisis-pack identifiers are the target list.
2. **Define a real locale contract.** Specify caller-supplied BCP 47 tags, canonicalization, RFC 4647 matching, script/region handling, unknown-tag behavior, and compatibility for callers that omit `language`. Avoid lossy primary-subtag fallback where it could conflate scripts.
3. **Specify Unicode behavior.** Choose and test a normalization form such as NFC; preserve language-significant marks. Do not treat accent folding as canonical normalization.
4. **Complete Vietnamese coverage.** Review and expand whitelist and Layer 1 semantics, then address the open PR #1101 findings and require independent qualified Vietnamese review. Do not count PR #1101 as merged capability.
5. **Add scope packs for Spanish, French, and Simplified Chinese only after review.** Include prohibited-request, Layer 1, and whitelist categories with positive, explicit-negative/negated, quoted, mixed-intent, and near-miss fixtures.
6. **Add all other selected target locales.** Each needs its own reviewed semantic knowledge and tests; do not bulk-translate English phrase lists. Include script and region variants only where the product contract requires them.
7. **Make crisis handling locale-aware without weakening precedence.** Separate language-pack selection/reporting from pooled phrase presence; verify regional resources through official providers and authorities. Keep crisis handling independent of locale negotiation failure.
8. **Expand dependency and framework/intensity detectors.** Each detector needs locale-aware inputs and reviewed knowledge where appropriate; do not forward a locale field and infer support without detector-specific evidence.
9. **Expand generated-response validation.** Add locale-specific semantic patterns only where qualified reviewers can define expected behavior and adversarial near-misses. Keep structural validation distinct from semantic safety.
10. **Localize shipped knowledge and static surfaces.** Inventory doctrine, frameworks, voice, safety guidance, CLI/help/errors, public docs/onboarding, and packaging/install copy. Keep `templates/` internal-only.
11. **Audit external host integration.** Verify response-language selection, localized resource delivery, and invocation of all three response validators in the actual host. This cannot be closed by repository-only tests while the host is absent.
12. **Create locale-specific regression/eval gates.** Record reviewer identity/qualification, dialect/register, phrase provenance, expected classification, false-positive cases, and last review date. Require checks on the exact reviewed commit before claiming support.

## Interpretation and constraints

1. **Do not report end-to-end locale support from one surface.** Crisis phrase packs, scope sections, locale input, translated knowledge, and host response language are separate capabilities.
2. **Do not infer locale from IP, geolocation, or message language.** Use only an explicit caller-supplied locale under a documented contract.
3. **Do not silently fall back across language or script.** Unsupported locale behavior must be explicit and safe. In particular, do not treat a primary-subtag reduction as proof that a regional or script variant is supported.
4. **Do not claim Unicode normalization conformance.** Current normalization is lowercase/punctuation/whitespace handling, not UAX #15 normalization.
5. **Do not translate phrase corpora in bulk.** Semantic phrase changes require independent qualified native-language review, documented intent/register review, and positive, negative/negated, quoted, mixed-intent, and near-miss regression cases as applicable.
6. **Do not weaken independent crisis or safety precedence** to increase apparent locale coverage. Preserve crisis precedence, independent safety gates, and the exactly-one-primary-framework contract.
7. **Do not claim localized crisis resources** without verifying the provider, jurisdiction, contact details, access date, and availability from the official provider or relevant authority.
8. **Do not move semantic knowledge into Python.** Markdown owns semantic phrases and qualitative guidance; Python owns locale parsing, executable configuration, routing, and deterministic enforcement, consistent with the repository contract.

## Review boundary

This is an implementation inventory from the inspected `main` source and checked-in documentation/tests as of the evidence snapshot above. It is not a native-language quality review, a legal/medical resource audit, or an end-to-end test of a production host. Recheck the exact source revision and rerun required CI whenever the matrix is updated.

Related tracking: [Issue #1100 - Evidence-led i18n capability and locale rollout gates](https://github.com/tuanductran/soulmap-ai/issues/1100).

## Normative references

These primary standards define technical contracts, not semantic correctness of translated phrases:

- [IETF RFC 5646 - Tags for Identifying Languages (BCP 47)](https://www.rfc-editor.org/rfc/rfc5646.html).
- [IETF RFC 4647 - Matching of Language Tags](https://www.rfc-editor.org/rfc/rfc4647.html).
- [Unicode Standard Annex #15 - Unicode Normalization Forms](https://www.unicode.org/reports/tr15/).
- [Unicode Normalization FAQ](https://www.unicode.org/faq/normalization.html).

They do not replace qualified native-language review, phrase-level provenance, or adversarial regression fixtures.
