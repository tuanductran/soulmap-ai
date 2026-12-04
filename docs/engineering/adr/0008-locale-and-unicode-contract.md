---
status: Proposed
date: 2026-12-04
related:
  - Issue #1100
  - PR #1102
---

# ADR 0008: Locale Selection and Unicode Normalization Contract

## Status

Proposed. This ADR records a reviewable technical proposal. It does not
authorize runtime changes, locale expansion, phrase translation, or a claim
that any locale is supported. Accepting it requires maintainer review and the
normal repository approval process.

## Context

SoulMap's current locale behavior is distributed across several surfaces:

- `scope_source.py` accepts a BCP-47-shaped string using a local regular
  expression, reduces it to the primary subtag, and selects one authored
  Markdown language section. It raises when that section is absent. With
  `language=None`, it combines every authored section to preserve the
  legacy safety behavior for callers that omit locale.
- `crisis_language_packs.py` combines English, Vietnamese, Spanish, French,
  and Chinese phrase tuples into language-agnostic detector inputs. The
  detector does not select a language-specific pack or report which language
  matched.
- `normalize_message_text()` lowercases text, normalizes selected quote
  characters, and collapses whitespace. It does not currently apply a Unicode
  normalization form.
- The production host and delivery adapter are outside this repository.
  This repository cannot prove how an external host chooses a response
  language or handles an unsupported locale.

The product owner approved a provisional planning baseline in
[Issue #1100](https://github.com/tuanductran/soulmap-ai/issues/1100#issuecomment-7399867362):
`en` is the source baseline; `vi`, `es`, `fr`, and conditional
`zh-Hans` are first localization candidates; other languages remain
demand-led. This is prioritization, not evidence of implementation or
end-to-end support.

The current primary-subtag reduction is insufficient as a durable contract.
In particular, it can erase script distinctions, and a syntactically
well-formed tag is not necessarily a locale with reviewed content.

## Decision (proposed)

### Separate tag validity, canonicalization, and capability

Treat these as distinct checks:

1. **Syntax validity:** determine whether the caller-supplied identifier is a
   valid language tag under BCP 47 / RFC 5646.
2. **Canonical form:** compare tags case-insensitively and use conventional
   casing for display (lowercase language, title-case script, uppercase
   region). Apply registry-based preferred-value canonicalization only through
   a standards-compliant implementation.
3. **Product capability:** determine whether the canonical tag has an explicit
   supported mapping and reviewed content for the requested runtime surface.

A valid BCP 47 tag is not automatically supported. Do not treat a hand-written
shape regex as complete BCP 47 validation. Before runtime implementation,
choose and test either a maintained standards-compliant parser or a
repository-owned implementation with a documented registry/update strategy.
Do not add a dependency without reviewing its maintenance, license, package,
and offline-build implications.

### Parser research and implementation recommendation (2026-12-04)

A repository and public-package review was performed against the Python 3.11
baseline and the requirement for deterministic, offline validation.

| Candidate | Evidence observed | Trade-off for SoulMap |
| --- | --- | --- |
| `language-tags` | PyPI 1.3.2; MIT; Python >=3.10 and <3.16; PyPI reports five maintainers and Production/Stable. The package describes BCP 47 validation and lookup using bundled IANA registry data. | Strongest maturity/maintainer signal among the candidates reviewed. The 1.3.2 release has no PyPI provenance attestation. The package page says 1.3.0 migrated to latest data but does not expose the exact registry snapshot date in the reviewed release notes. Verify the bundled registry snapshot and extension/private-use behavior before adoption. |
| `iana-bcp47` | PyPI 0.2.1; MIT; Python >=3.11; local RFC 5646 validation against bundled IANA registry; documented weekly registry-check workflow; PyPI provenance attestation. | Best-documented offline registry refresh and artifact provenance. It is classified Beta and has one maintainer, so bus-factor and maturity are material risks. It validates tags but does not interpret extension-specific standards. |
| `langcodes` | PyPI 3.5.1; MIT; Python >=3.9; BCP 47/CLDR-oriented parsing and standardization. | Not the default candidate for this contract: `standardize_tag()` intentionally shortens tags, removes redundant script subtags, and applies preferred-value/macrolanguage substitutions. Those transformations are broader than the conservative, script-preserving capability mapping required here. |

**Proposed spike, not an accepted dependency decision:** evaluate
`language-tags` 1.3.2 first, with `iana-bcp47` 0.2.1 as the comparison
candidate. Before choosing either, add a small isolated compatibility test
matrix covering ordinary tags, grandfathered/redundant tags, extensions,
private-use tags, deprecated subtags, malformed ordering, unregistered
subtags, and case variants. Record the exact bundled IANA registry date,
package dependency tree, license, wheel contents, offline behavior, and
Python 3.11 result. Do not call a package's normalization/standardization
function as the capability resolver.

The selected parser must be used only to validate/parse the caller-supplied
tag and expose its subtags. SoulMap-owned code must separately perform
conservative casing and explicit allowlist matching. Preferred-value aliases,
macrolanguage mappings, script elision, region fallback, and support decisions
must not be inherited implicitly from a library. Pin the selected dependency
through `uv.lock`; upgrades that refresh registry data must be reviewed and
tested like code changes.

The Python standard library's `unicodedata.normalize` provides NFC without
an additional runtime dependency. It is the preferred implementation
mechanism for the proposed Unicode policy, subject to the consumer audit and
regression gates below.

Research sources:

- [IETF RFC 5646](https://www.rfc-editor.org/rfc/rfc5646.html) and
  [RFC 4647](https://www.rfc-editor.org/rfc/rfc4647.html): normative tag and
  matching behavior.
- [language-tags on PyPI](https://pypi.org/project/language-tags/): release,
  license, Python, maintainer, and registry-data claims.
- [iana-bcp47 on PyPI](https://pypi.org/project/iana-bcp47/): offline
  validation, registry refresh, license, Python, maturity, and provenance.
- [langcodes on PyPI](https://pypi.org/project/langcodes/): standardization
  behavior and dependency/license information.
- [Python 3.11 unicodedata documentation](https://docs.python.org/3.11/library/unicodedata.html):
  standard-library NFC implementation.
- [Unicode UAX #15](https://www.unicode.org/reports/tr15/): canonical versus
  compatibility equivalence and normalization forms.

### Shared-normalization consumer audit (main snapshot)

A repository code search for `normalize_message_text`, followed by inspection
of each Python runtime consumer, found these direct call sites:

| Consumer | Current behavior relevant to NFC |
| --- | --- |
| `scope_classifier.py` | Normalizes the message, then compares it with Markdown-authored scope phrases using cached literal regexes. Authored phrases are not normalized at comparison time. |
| `crisis_detector.py` | Normalizes the message, then compares it with pooled Markdown/Python-authored literal signals and separately compiled regex patterns. The authored signal tuples and regex literals are not normalized through the shared helper. |
| `dependency_detector.py` | Normalizes each user message before matching configured signal phrases and regex patterns. The source phrases/patterns are not normalized through the shared helper. |

The helper itself currently lowercases, converts selected apostrophe
characters, collapses whitespace, and optionally strips outer whitespace; it
does not apply NFC.

The direct `normalize_message_text()` callers are the three rows above. The
audit also followed the wrapper call graph: `mask_third_party_attribution()`
calls `normalize_message_text()`, and is used by these additional runtime
consumers:

- `src/soulmap/runtime/detectors/anger_detector.py`
- `src/soulmap/runtime/detectors/ancestral_detector.py`
- `src/soulmap/runtime/detectors/celebration_detector.py`
- `src/soulmap/runtime/detectors/creative_drought_detector.py`
- `src/soulmap/runtime/detectors/dark_night_detector.py`
- `src/soulmap/runtime/detectors/direction_detector.py`
- `src/soulmap/runtime/detectors/divine_guidance_detector.py`
- `src/soulmap/runtime/detectors/emotional_intensity_detector.py`
- `src/soulmap/runtime/detectors/empath_detector.py`
- `src/soulmap/runtime/detectors/existential_detector.py`
- `src/soulmap/runtime/detectors/grief_detector.py`
- `src/soulmap/runtime/detectors/inner_conflict_detector.py`
- `src/soulmap/runtime/detectors/insight_detector.py`
- `src/soulmap/runtime/detectors/pattern_detector.py`
- `src/soulmap/runtime/detectors/partnership_patterns_detector.py`
- `src/soulmap/runtime/detectors/perfectionism_paralysis_detector.py`
- `src/soulmap/runtime/detectors/sacred_polarity_detector.py`
- `src/soulmap/runtime/detectors/shadow_pattern_detector.py`
- `src/soulmap/runtime/detectors/somatic_detector.py`
- `src/soulmap/runtime/detectors/soul_nourishment_detector.py`
- `src/soulmap/runtime/detectors/soulmate_longing_detector.py`
- `src/soulmap/runtime/detectors/spiritual_bypass_detector.py`
- `src/soulmap/runtime/detectors/spiritual_purpose_detector.py`
- `src/soulmap/runtime/detectors/visibility_fear_detector.py`
- `src/soulmap/runtime/routing/stage_detector.py`

The repository search also returned the wrapper's unit tests and
maintainer-only detector-development guidance. Those are not additional
runtime consumers. This inventory distinguishes direct helper calls from
indirect consumers; it does not imply that all detectors compare authored
patterns in the same way.

**Implication:** adding NFC only inside `normalize_message_text()` would be
asymmetric across both direct and indirect consumers. Before enabling NFC,
normalize each compared authored literal through the same deterministic
boundary (or normalize once when loading and compiling the authored
configuration), and cover every affected detector path. Preserve regex syntax
and flags when normalizing regex source; do not run arbitrary regex source
through a generic literal transformation without tests. The crisis detector
is an independent safety surface, so its existing pooled signal behavior and
precedence require explicit regression coverage. Stage, emotional-intensity,
and framework detector behavior also need regression coverage because they
consume the attribution-masking wrapper.

This is a source-level audit of the current `main` snapshot at
`b9cd76879ddb61725e056a51bed40cbefb4bddfb`, based on repository code search
and inspection of the shared helper and wrapper call sites. It is not proof
of end-to-end host behavior. Re-run the repository-wide search if the shared
helper's call graph changes.

This research does not approve a dependency, change runtime behavior, or
satisfy the maintainer-approval gate. The compatibility spike and maintainer
decision remain required.

### Use an explicit, script-preserving locale mapping policy

The proposed canonical content identifiers are:

- `en`
- `vi`
- `es`
- `fr`
- `zh-Hans`, only after Simplified Chinese is confirmed as a product target
  and the existing generic `zh` content/registry contract is explicitly
  migrated and reviewed.

Use RFC 4647 Lookup semantics against an explicit allowlist, with a
script-preservation guard:

- Exact canonical matches take precedence.
- Apply Lookup truncation only while preserving any script subtag carried
  by the request. For example, `zh-Hant-TW` may match `zh-Hant`; if no
  script-preserving entry matches, stop and return the typed unsupported-locale
  outcome. Do not continue truncating to bare `zh` after removing `Hant`
  (or `Hans`), even if a generic `zh` entry exists.
- Never map a request carrying `Hant` to `Hans`, or vice versa.
- Never infer `zh-Hans` or `zh-Hant` from bare `zh`. Until a separate
  product and language-review decision resolves its meaning, bare `zh` must
  take the typed unsupported-locale path rather than selecting either script.
- Do not create region-specific contracts such as `es-MX` or `fr-CA`
  unless terminology, jurisdiction/resources, orthography, or delivery
  requires a distinct reviewed contract.
- Preserve the currently observed `en-GB` to `en` and `vi-VN` to `vi`
  behavior only as explicit, tested compatibility mappings. Do not generalize
  this into unconditional primary-subtag stripping for every language.

The mapping table is executable behavior and therefore belongs in Python
runtime configuration, not duplicated as authoritative configuration in
Skills Markdown. Authored phrases and qualitative language guidance remain
Markdown-owned.

### Define explicit unsupported-locale behavior

- The host may supply a single validated BCP 47 locale only where its API
  contract explicitly provides one.
- Do not infer locale from IP, physical location, message language, or model
  guesses.
- A syntactically valid but unconfigured locale must produce an explicit,
  typed unsupported-locale outcome. It must not silently borrow English,
  another language, or a different script.
- An invalid tag must produce a distinct invalid-locale outcome.
- Callers must not continue ordinary reflective routing as though locale-
  specific scope coverage had been established after an unsupported-locale
  outcome. The host-facing error/UX contract must be designed and tested
  before runtime adoption.
- A missing locale retains the existing legacy behavior: scope loading
  combines all authored sections. Do not silently change this compatibility
  path as part of locale negotiation work.
- Crisis detection remains independent of locale negotiation. Until a
  separately reviewed crisis-locale design is implemented, preserve the
  existing pooled crisis signals and independent safety checks. An unsupported
  locale must never disable, narrow, or bypass crisis detection or safety
  precedence.

### Adopt NFC for canonical text equivalence, without compatibility folding

The proposed shared text contract is Unicode Normalization Form C (NFC):

- Normalize detector input and the corresponding authored literal patterns to
  NFC before comparison, using the same normalization boundary.
- Preserve the existing quote, case, and whitespace behavior unless a separate
  reviewed change is needed.
- Do not use NFKC/NFKD as a general detector normalization policy.
- Do not strip combining marks, remove Vietnamese tone/diacritic marks,
  transliterate, or accent-fold text.
- Do not treat canonical normalization as proof that two phrases have the
  same intent. It only makes canonically equivalent Unicode sequences
  comparable.
- Keep normalization separate from language-specific tokenization,
  punctuation, stemming, transliteration, or semantic interpretation.

NFC is proposed because it unifies canonically equivalent sequences while
preserving compatibility distinctions. Any broader normalization policy
requires a separate evidence-backed decision and locale-specific tests.

### Require independent language and domain review before semantic expansion

No locale-specific safety phrase, scope phrase, detector pattern, or localized
safety guidance may be merged until all of the following are recorded:

- At least one qualified reviewer independent of the author, with native or
  equivalent professional proficiency in the target language and relevant
  domain familiarity for the surface under review.
- Review of naturalness, meaning, register, dialect, orthography/script,
  pragmatic context, and likely false-positive/false-negative behavior.
- Human-authored examples with expected outcomes and rationale for:
  positive intent, explicit negation, quoted/third-party speech,
  hypothetical language, mixed intent, and near misses, where applicable.
- Regression coverage proving that a new locale's phrases do not cause
  unintended cross-locale matches or change existing English behavior.
- Confirmation that the change preserves crisis precedence, independent
  safety enforcement, and the exactly-one-primary-framework contract.
- A review record containing locale/tag, surface, source/provenance, reviewer
  qualification summary, review date, dialect/script scope, accepted gaps,
  fixture references, and sign-off.

LLM-generated translations, automated back-translation, Codex, CodeRabbit,
and official policy pages are not substitutes for qualified human language
review. Automated tools may help find defects but cannot approve semantic
correctness.

A locale/surface may be marked Supported only when the capability-matrix
criteria are met for that surface. Review of one phrase pack does not confer
support on other runtime surfaces.

## Runtime implementation gates

Do not implement the proposed contract until maintainers approve this ADR and
the implementation plan covers all of the following:

1. Select and document the BCP 47 parser/canonicalization strategy and its
   dependency or registry-maintenance implications.
2. Define the explicit supported-tag and compatibility-alias table, including
   the final decision for `zh`, `zh-Hans`, and `zh-Hant`.
3. Specify the typed invalid-tag and unsupported-locale outcomes and the
   caller/host behavior; verify no unsupported request falls through to
   ordinary reflective routing.
4. Add table-driven locale tests for case variants, valid-but-unsupported
   tags, malformed tags, exact matches, approved aliases, region fallback,
   script preservation, and no silent cross-language fallback. Explicitly
   assert that script-bearing requests never fall back to bare `zh` or another
   script, and that bare `zh` remains unsupported until its target is resolved.
5. Add NFC/NFD equivalence tests, including Vietnamese tone-mark sequences,
   plus negative tests proving that diacritics remain significant and
   compatibility characters are not folded.
6. Normalize both input and compared authored patterns consistently; audit
   every consumer of `normalize_message_text()` before changing its contract.
7. Keep omitted-locale scope behavior and the current crisis detector's
   language-agnostic safety behavior covered by regression tests.
8. Complete independent language/domain review and adversarial fixtures for
   each surface before adding or changing semantic phrases.
9. Update the locale capability matrix, API documentation, known limitations,
   tests/evals, and release claims together.
10. Run the required full test suite and safety evals for any runtime safety-
    adjacent change, then review the exact PR head and CI.

## Rationale

The separation of syntax, canonicalization, and capability prevents a valid
language identifier from being mistaken for reviewed product coverage.
Script-preserving matching prevents a convenience fallback from collapsing
Traditional and Simplified Chinese. An explicit unsupported outcome makes
gaps observable instead of silently borrowing another language's phrases.

NFC addresses canonical Unicode equivalence without erasing language-significant
diacritics. Independent human review and adversarial fixtures address pragmatic
meaning and intent, which standards and automated checks cannot establish.

These boundaries preserve SoulMap's knowledge-first ownership model: Python
owns deterministic locale mapping and normalization behavior; Markdown owns
semantic phrases and qualitative language guidance.

## Alternatives Considered

### Continue reducing every tag to its primary subtag

Rejected. This erases distinctions such as script subtags and makes future
locale expansion unsafe or ambiguous.

### Treat every syntactically valid BCP 47 tag as supported

Rejected. Syntax validity does not establish authored content, runtime coverage,
or qualified language review.

### Silently fall back to English for unsupported locales

Rejected. This hides missing capability and can misclassify user intent in
safety-sensitive surfaces.

### Strip accents or use compatibility normalization for broader matching

Rejected. This can collapse distinctions that matter to languages such as
Vietnamese and other scripts. Any accent-insensitive matching must be a
separate, explicitly reviewed policy.

### Translate the existing English phrase corpus in bulk

Rejected. Translation volume does not establish naturalness, pragmatic intent,
or acceptable false-positive behavior.

## Consequences

If accepted:

- Runtime locale behavior becomes explicit and testable rather than relying
  on primary-subtag reduction.
- Existing omitted-locale behavior and crisis safety behavior remain
  compatibility constraints.
- Locale implementation will require an explicit parser/canonicalization
  decision and a maintained mapping table.
- Locale support claims become surface-specific and evidence-gated.
- Localization will progress more slowly than bulk phrase translation, but
  will avoid overstating safety coverage or silently borrowing another
  language's semantics.

If rejected or amended, update this ADR before implementing locale negotiation
or changing shared Unicode normalization behavior.

## References

- [IETF BCP 47 / RFC 5646](https://www.rfc-editor.org/rfc/rfc5646.html)
- [IETF RFC 4647: Matching of Language Tags](https://www.rfc-editor.org/rfc/rfc4647.html)
- [Unicode Standard Annex #15: Unicode Normalization Forms](https://www.unicode.org/reports/tr15/)
- [Issue #1100: Define evidence-led i18n capability and locale rollout gates](https://github.com/tuanductran/soulmap-ai/issues/1100)
- [Locale capability matrix PR #1102](https://github.com/tuanductran/soulmap-ai/pull/1102)
- [ADR 0002: Deterministic Response Safety Enforcement](0002-deterministic-response-safety-enforcement.md)
- [ADR 0007: Python-Owned Executable Signal Configuration](0007-python-owned-executable-signal-configuration.md)
