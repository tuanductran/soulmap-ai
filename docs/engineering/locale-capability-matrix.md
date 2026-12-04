# Locale Capability Matrix

**Evidence snapshot:** 2026-12-04  
**Last reviewed:** 2026-12-04  
**Baseline:** `main` at the repository state inspected for this change  
**Purpose:** Record what the checked-in implementation actually does per locale and runtime surface. This is an inventory, not a rollout commitment or a claim of locale parity.

## Status definitions

Use the capability statuses defined by [Issue #1100](https://github.com/tuanductran/soulmap-ai/issues/1100):

- **Supported** — the contract, source evidence, qualified language review, regression coverage, and required CI are complete for the stated surface and locale.
- **Partial** — some implementation exists, but the documented gaps remain material.
- **Unsupported** — no reviewed implementation exists for that surface and locale.
- **Not applicable** — the surface has no locale-dependent behavior.

The matrix is deliberately conservative. A phrase pack, incidental translated phrase, or passing automated test is not sufficient to mark a locale Supported. This snapshot does not have evidence of independent qualified native-language approval for the locale-specific semantic surfaces, so it does not assign Supported to any locale.

## Capability matrix

Locales shown: English (`en`), Vietnamese (`vi`), Spanish (`es`), French (`fr`), and Simplified Chinese (`zh`). These are the language packs currently represented in the repository, not a claim that every surface supports them.

| Runtime surface | English | Vietnamese | Spanish | French | Simplified Chinese | Evidence and current boundary |
| --- | --- | --- | --- | --- | --- | --- |
| Locale input and negotiation | Partial | Partial | Unsupported | Unsupported | Unsupported | The selector accepts an optional caller-supplied `language` string. The locale-aware behavior is limited to Markdown-backed scope phrase selection. `scope_source.py` validates a BCP-47-style syntax, reduces the tag to its primary subtag, and selects an authored heading. `en` and `vi` sections exist on `main`; the loader's mapping for `es`, `fr`, and `zh` does not create those sections. An explicit missing section raises; it does not fall back. This is not full BCP 47 negotiation or RFC 4647 lookup/filtering. |
| Unicode normalization and text handling | Partial | Partial | Partial | Partial | Partial | Shared normalization lowercases text, normalizes selected apostrophe characters, and collapses whitespace. It does not implement NFC/NFD normalization or general accent folding. Vietnamese diacritics are preserved rather than stripped. Canonically equivalent sequences are not established as equivalent by this implementation. |
| Crisis detection | Partial | Partial | Partial | Partial | Partial | Human-authored crisis packs exist for these five languages and are combined into pooled tuples. The detector checks the pool without identifying the message language, selecting a locale-specific pack, or reporting which language matched. Sentence-level patterns and denial handling are also implemented in Python. Pack presence is not comprehensive crisis coverage. |
| Crisis-resource selection | Partial | Unsupported | Unsupported | Unsupported | Unsupported | The crisis guidance contains a static English-language resource list and verification caveats, including named regional starting points. The runtime does not negotiate locale, determine jurisdiction, or select and verify a localized resource set from a caller-supplied locale. Resource details and availability still require current verification by the host before being stated as facts. |
| Scope classification | Partial | Partial | Unsupported | Unsupported | Unsupported | English has all four authored scope packs. Vietnamese has only a partial prohibited-request subset for diagnosis, prediction, jailbreak, and system extraction. Vietnamese whitelist and Layer 1 phrase coverage is not present on `main`. Spanish, French, and Chinese scope sections are absent. Matching is deterministic phrase/substring-style classification, not general understanding of negation, quotation, mixed intent, or pragmatics. |
| Dependency detection | Partial | Unsupported | Unsupported | Unsupported | Unsupported | The dependency detector consumes Markdown-backed semantic signals and Python-owned scoring/configuration, but its public detector contract has no locale parameter and its semantic coverage is English-oriented. Vietnamese attribution handling in shared text utilities is not evidence of Vietnamese dependency detection. |
| Framework and emotional-intensity detectors | Partial | Unsupported | Unsupported | Unsupported | Unsupported | The selector runs the framework and intensity detectors without forwarding the optional scope `language` value to them. Their knowledge and tests are primarily English-oriented. A locale-aware scope classifier does not make framework, grief, intensity, direction, or other detector surfaces locale-aware. |
| Generated-response safety validation | Partial | Unsupported | Unsupported | Unsupported | Unsupported | Structural response validation is language-neutral and therefore not evidence of semantic locale support. The content-level response safety patterns and banned-vocabulary checks are primarily English-oriented. The repository also does not include the production LLM host/delivery adapter, so it cannot prove that an external host invokes all validators before every live response. |
| CLI/operator guidance and user-facing static copy | Partial | Unsupported | Unsupported | Unsupported | Unsupported | CLI/runtime explanations and repository operator guidance are primarily English. No complete localized CLI/static-copy surface or locale negotiation contract is present. The language of host-generated responses is outside this repository's direct control. |

## Evidence by implementation surface

### Locale input and scope loading

- `docs/engineering/API.md` documents the optional `language` input on the framework selector and standalone safety-gate CLI.
- `src/soulmap/runtime/knowledge/scope_source.py` validates a BCP-47-style tag, normalizes the primary subtag, and selects one authored Markdown section. It raises when that section is missing.
- `src/soulmap/runtime/routing/scope_classifier.py` passes the optional language to the scope source. When omitted, it loads all authored sections to preserve legacy safety coverage.
- `skills/safety/whitelist-blacklist-system.md` is the semantic source. On `main`, the Vietnamese section explicitly documents its limited prohibited-request coverage.
- Relevant tests include `tests/unit/runtime/knowledge/test_scope_source.py`, `tests/regression/test_vietnamese_safety_phrases.py`, and `tests/regression/test_routing_safety_gate.py`.

### Crisis detection and resources

- `src/soulmap/runtime/config/safety_en.py`, `safety_vi.py`, `safety_es.py`, `safety_fr.py`, and `safety_zh.py` contain static human-authored phrase packs.
- `src/soulmap/runtime/knowledge/crisis_language_packs.py` combines those packs into pooled tuples. It does not expose locale selection.
- `src/soulmap/runtime/detectors/crisis_detector.py` evaluates the pooled signals and its own sentence-level patterns.
- `tests/unit/runtime/detectors/test_multilingual_crisis_detector.py` and `tests/eval_regression/test_safety_evals.py` provide selected phrase/regression coverage; they do not establish complete language coverage or resource localization.

### Dependency, framework, and intensity detection

- `src/soulmap/runtime/detectors/dependency_detector.py` does not accept a locale argument.
- `src/soulmap/runtime/routing/framework_selector.py` invokes the framework/intensity detector functions without passing the scope locale.
- The selector's locale field is therefore a scope-phrase selector, not a global locale setting for all detectors.

### Generated-response validation

- `src/soulmap/runtime/guards/response_contract.py` checks response structure.
- `src/soulmap/runtime/guards/resource_sanitizer.py` checks prohibited vocabulary/resource constraints.
- `src/soulmap/runtime/guards/response_safety_contract.py` checks content-level safety patterns that are primarily English-oriented.
- `docs/engineering/known-limitations.md` documents that the production LLM host and delivery adapter are not part of this repository.

## Interpretation and constraints

1. **Do not report end-to-end locale support from one surface.** Crisis phrase packs, scope sections, and a locale field are separate capabilities.
2. **Do not infer locale from IP, geolocation, or message language.** The only current locale input is an explicit caller-supplied field, and its behavior is limited to scope phrase selection.
3. **Do not silently fall back.** An explicit scope locale without an authored section currently raises. Preserve this behavior unless a separately reviewed contract changes it.
4. **Do not claim Unicode normalization conformance.** Current normalization is lowercase/punctuation/whitespace handling, not UAX #15 normalization.
5. **Do not translate phrase corpora in bulk.** Semantic phrase changes require independent qualified native-language review, documented intent/register review, and positive, negative/negated, quoted, mixed-intent, and near-miss regression cases as applicable.
6. **Do not weaken independent crisis or safety precedence** to increase apparent locale coverage. Existing safety gates and the exactly-one-primary-framework contract remain independent requirements.
7. **Do not claim localized crisis resources** without verifying the provider, jurisdiction, contact details, access date, and availability from the official provider or relevant authority.

## Review boundary

This is an implementation inventory from the inspected `main` source and its checked-in documentation/tests as of the evidence snapshot above. It is not a native-language quality review, a legal/medical resource audit, or an end-to-end test of a production host. Recheck the exact source revision and rerun required CI whenever the matrix is updated.

Related tracking: [Issue #1100 — Evidence-led i18n capability and locale rollout gates](https://github.com/tuanductran/soulmap-ai/issues/1100).

## Normative references

These primary standards define technical contracts, not semantic correctness of translated phrases:

- [IETF RFC 5646 — Tags for Identifying Languages (BCP 47)](https://www.rfc-editor.org/rfc/rfc5646.html).
- [IETF RFC 4647 — Matching of Language Tags](https://www.rfc-editor.org/rfc/rfc4647.html).
- [Unicode Standard Annex #15 — Unicode Normalization Forms](https://www.unicode.org/reports/tr15/).
- [Unicode Normalization FAQ](https://www.unicode.org/faq/normalization.html).

They do not replace qualified native-language review, phrase-level provenance, or adversarial regression fixtures.
