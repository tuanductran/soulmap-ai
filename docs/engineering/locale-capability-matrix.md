# Locale and Language Capability Matrix

**Evidence snapshot:** 2027-01-02  
**Last reviewed:** 2027-01-02  
**Runtime baseline:** `main` at `1e7df4edda12a05717604bd100f5b91773b99b2f`. This revision includes the attribution-aware Tier 1 context and the narrow English `they want to kill themselves` phrase variant.  
**Localized knowledge inventory:** Phase 1-4 companion content snapshot at `737aa8e6c78646a94ee1f8c1e27f483fd5f492a0` (proposed Phase 4 PR branch). This snapshot includes cross-cutting language companions, six primary-framework summaries, the Relationship Reflection supporting guide in four languages, and the six explicitly authored Vietnamese prohibited-request categories. The runtime baseline below remains a separate, unchanged evidence snapshot.  
**Purpose:** Describe the repository's English-canonical authoring policy, localized semantic knowledge, and the actual language-dependent behavior of deterministic runtime surfaces. This matrix is not an end-to-end language-support guarantee.

## Product language policy

The canonical response-language and English-first authoring policy is defined in
[SOULMAP.md](../../SOULMAP.md). This matrix records deterministic runtime
capabilities and limitations only; it does not restate product doctrine.

## How to read this matrix

The statuses below describe checked-in deterministic repository behavior only:

- **Partial** - some deterministic behavior exists, but material coverage gaps remain.
- **Unsupported** - no meaningful deterministic implementation exists for that surface/language.
- **Not applicable** - the surface does not have language-dependent behavior.

These statuses do not describe the LLM's general language ability. They do not imply that a production host chooses the response language correctly, invokes every validator, or blocks delivery on validation failures. The production LLM host and delivery adapter are outside this repository.

## Existing language data

The crisis-pack registry contains five crisis phrase-pack codes: English (`en`), Vietnamese (`vi`), Spanish (`es`), French (`fr`), and Simplified Chinese (`zh`). These are phrase-pack identifiers only, not a supported-locale list.

The shipped Phase 1-4 `skills/locales/` content provides cross-cutting guidance and concise source-aligned summaries for Vietnamese, Spanish, French, and Simplified Chinese. Phase 1 localizes shared doctrine, response structure, voice, core safety boundaries, and language-register guidance. Phase 2 adds Grief, Existential, Inner Parts, and Life Direction; Phase 3 adds Soulmate Longing and Partnership Patterns; Phase 4 adds Relationship Reflection as a supporting guide, not a primary framework. These summaries do not replace their full English sources. Other frameworks, question banks, specialist topics, detector signals, and runtime messages remain English-only or incomplete. Overall semantic coverage remains Partial.

Scope classification on `main` has English coverage and a partial Vietnamese prohibited-request subset. Spanish, French, and Chinese scope sections are absent.

## Capability matrix

| Runtime / product surface | English (`en`) | Vietnamese (`vi`) | Spanish (`es`) | French (`fr`) | Simplified Chinese phrase pack (`zh`, script not encoded) | Uncontracted aliases with authored primary section (`en-*`, `vi-*`) | Other tags without an authored primary section | Evidence and current boundary |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Locale input, validation, and negotiation | Partial | Partial | Unsupported | Unsupported | Unsupported | Partial | Unsupported | The selector accepts optional caller-supplied `language`. `scope_source.py` validates a BCP-47-style syntax and selects by primary subtag. `en-GB` and `vi-VN` therefore select English and Vietnamese sections, but those region variants are not separately contracted. `zh-TW` and `zh-Hant` reduce to `zh` and currently fail because no Chinese scope section exists. An explicit tag with no authored section raises when scope loading is reached; there is no fallback. The selector's Tier 1 crisis override returns before scope rules are loaded. When `language` is omitted or null, all authored sections are combined (currently English and Vietnamese). This is not full BCP 47 negotiation or RFC 4647 lookup/filtering. |
| Unicode normalization and shared text handling | Partial | Partial | Partial | Partial | Partial | Partial | Partial | Shared handling lowercases text, normalizes selected apostrophe characters, and collapses whitespace. It does not implement NFC/NFD normalization or general accent folding. Diacritics are not globally stripped. Canonically equivalent sequences are not established as equivalent. This is not locale-aware normalization conformance. |
| Crisis phrase detection | Partial | Partial | Partial | Partial | Partial | Partial | Partial | The same language-agnostic detector scans pooled phrase tuples from the five registered packs for every message; it does not identify the message language, select a locale-specific pack, or report which language matched. Sentence-level patterns and denial handling are also implemented in Python. Tier 1 results additionally carry a deterministic, English-only `risk_subject` annotation (`user`, `third_party`, `both`, or `unknown`) for bounded English first-person and explicit third-party attribution constructions; this does not select a locale-specific pack or imply language parity. An `unknown` subject is not evidence that no one is at risk. Pack presence is not comprehensive crisis coverage. |
| Crisis-resource selection and localized emergency guidance | Partial | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | `SOULMAP.md` contains an English-language resource list and verification caveats, including selected regional starting points. The runtime does not negotiate locale, determine jurisdiction, or select and verify localized resources from a caller-supplied locale. Resource details and availability require current verification by the host before being stated as facts. |
| Scope classification: prohibited requests, Layer 1, and whitelist | Partial | Partial | Unsupported | Unsupported | Unsupported | Partial | Unsupported | English has the authored scope packs. Vietnamese has the six prohibited-request categories (diagnosis, prediction, jailbreak, identity confirmation, harmful spirituality, and system extraction) on `main`; Vietnamese whitelist and Layer 1 coverage is absent on `main`. Spanish, French, and Chinese scope sections are absent. An explicit locale selects only its matching authored section with no cross-language fallback; omitting or passing null for `language` combines all authored sections (currently English and Vietnamese). Deterministic phrase/substring matching is not general understanding of negation, quotation, mixed intent, or pragmatics. |
| Stage classification | Partial | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | `detect_stage()` scores user-message text against keyword signals loaded from the stage-classifier knowledge file. It accepts no locale and the checked-in keyword signals are English-oriented. Locale selection for scope classification does not localize stage classification. |
| Conversation synthesis and theme matching | Partial | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | The synthesizer matches explicit-request phrases, cross-session request phrases, and recurring emotional/value/conflict themes from Markdown knowledge. It accepts no locale and the checked-in signals are English-oriented. Host-supplied recurring-theme names do not make semantic matching locale-aware. |
| Dependency detection | Partial | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | The detector has no locale parameter and its semantic coverage is English-oriented. Vietnamese attribution handling in shared text utilities is not Vietnamese dependency detection. |
| Framework and emotional-intensity detectors | Partial | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | The selector invokes framework and intensity detector functions without forwarding the optional scope `language`. Their knowledge and tests are primarily English-oriented. A locale-aware scope classifier does not make grief, intensity, direction, framework, or other detector surfaces locale-aware. |
| Generated-response semantic safety validation | Partial | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | Structural response validation is language-neutral in intent, not semantic locale support. Content-level response safety patterns and banned-vocabulary checks are primarily English-oriented. The production LLM host/delivery adapter is outside this repository, so the repo cannot prove that an external host invokes all validators before every live response. |
| Generated-response structural validation | Partial | Partial | Partial | Partial | Partial | Partial | Partial | Checks such as response shape and bullet constraints are mostly language-independent mechanics, but punctuation handling is ASCII-only: question counting recognizes `?`, and sentence splitting recognizes `[.!?]`. Fullwidth Chinese punctuation such as `？` and `。` is not counted by these checks. Do not treat this row as semantic safety or localized response quality. |
| Shipped semantic knowledge, framework guidance, voice, and safety wording | Partial | Partial | Partial | Partial | Partial | Partial | Unsupported | English remains canonical. Phase 1 locale companions provide translated cross-cutting doctrine, voice, response structure, core safety wording, and register guidance for vi, es, fr, and Simplified Chinese. Phase 2 adds concise summaries for Grief, Existential, Inner Parts, and Life Direction in those four locales, always alongside full English sources. Other framework-specific guidance, specialist domains, question banks, detector semantics, and some safety knowledge remain English-only or incomplete. A companion is not end-to-end language support. |
| CLI, operator guidance, errors, and static user-facing copy | Partial | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | CLI/runtime explanations, errors, and repository operator guidance are primarily English. There is no complete localized CLI/static-copy surface or locale negotiation contract. Host-generated response language is outside this repository's direct control. |
| Public documentation and onboarding copy | Partial | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | Repository documentation and onboarding instructions are primarily English. A few language names or examples do not constitute translated documentation. `templates/` is internal-only and must not be mistaken for shipped localized content. |
| Packaging metadata and platform-specific install guidance | Partial | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | The package entry points and distribution/install guidance are English-oriented. The repo does not provide locale-specific package metadata or per-platform localized install instructions. The Python wheel/sdist is local tooling, not a localized end-user runtime. |

## Evidence by implementation surface

### Locale input and scope loading

- `docs/engineering/API.md` documents the optional `language` input on the framework selector and standalone safety-gate CLI.
- `src/soulmap/runtime/knowledge/scope_source.py` validates a BCP-47-style tag, reduces it to the primary subtag, and selects one authored Markdown section. It raises when that section is missing and scope loading is reached; the selector's Tier 1 crisis override returns before scope loading.
- `src/soulmap/runtime/routing/scope_classifier.py` passes the optional language to the scope source. When omitted, it loads all authored sections to preserve legacy safety coverage.
- `skills/safety/whitelist-blacklist-system.md` is the semantic source. On `main`, the Vietnamese section documents only limited prohibited-request coverage.
- `src/soulmap/runtime/knowledge/crisis_language_packs.py` exposes `CRISIS_PACK_LANGUAGE_CODES` in the stated `main` baseline. The name identifies crisis phrase-pack inventory only; it does not imply Skills localization, locale negotiation, or end-to-end language support. `tests/unit/runtime/detectors/test_multilingual_crisis_detector.py` asserts the exact five-tag set `en`, `vi`, `es`, `fr`, `zh`.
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

## Future localization work

Runtime locale expansion and translated deterministic phrase corpora are not an
active backlog. The product owner has chosen English-first knowledge authoring
and model-level response-language matching for those runtime surfaces. Do not
implement the historical proposals in ADR 0008 or generate translated phrase
corpora without a new, concrete product requirement.

This does not pause content localization. Staged translation of companion guides
under `skills/locales/` continues according to the [project roadmap](../ROADMAP.md).

The following remain documented engineering limitations rather than approved
runtime locale-expansion or phrase-corpus tasks:

1. The deterministic runtime has uneven language coverage across crisis,
   scope, dependency, framework, stage, synthesis, and response-safety surfaces.
2. Crisis phrase packs are pooled and do not identify the user's language or
   report which language produced a match.
3. The optional scope `language` field is not a global locale contract; it
   does not localize other detectors.
4. Structural response checks use punctuation rules that may not cover every
   writing system.
5. The external production host is outside this repository, so response
   language selection and validator invocation cannot be verified here.

If a future product requirement calls for localized static copy or a specific
runtime surface, scope that work independently. Do not infer that it requires
translating the entire knowledge base, and do not weaken crisis or safety
precedence to increase apparent coverage.

## Interpretation and constraints

1. Do not report end-to-end multilingual runtime support from one phrase pack or detector.
2. Do not infer runtime locale from IP, geolocation, or message language.
3. Do not silently claim cross-language or script fallback.
4. Do not claim Unicode normalization conformance; current normalization is lowercase, selected quote, and whitespace handling.
5. Do not bulk-translate semantic phrase corpora. Existing localized safety phrases are narrow deterministic signals, not product-wide language support.
6. Do not weaken independent crisis or safety precedence.
7. Do not claim localized crisis resources without current official-source verification.
8. Keep semantic knowledge in Markdown and executable configuration/enforcement in Python.

## Review boundary

This matrix inventories the checked-in repository behavior at the stated
baseline. It is not a language-quality review, a legal/medical resource audit,
or an end-to-end test of the external production host. Recheck the source
revision and CI whenever runtime behavior changes.

## Normative references

These primary standards define technical contracts, not semantic correctness of translated phrases:

- [IETF RFC 5646 - Tags for Identifying Languages (BCP 47)](https://www.rfc-editor.org/rfc/rfc5646.html).
- [IETF RFC 4647 - Matching of Language Tags](https://www.rfc-editor.org/rfc/rfc4647.html).
- [Unicode Standard Annex #15 - Unicode Normalization Forms](https://www.unicode.org/reports/tr15/).
- [Unicode Normalization FAQ](https://www.unicode.org/faq/normalization.html).

They do not replace qualified native-language review, phrase-level provenance, or adversarial regression fixtures.
