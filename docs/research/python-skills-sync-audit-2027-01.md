# Python-Skills synchronization audit (2027-01-01)

**Repository:** `tuanductran/soulmap-ai`  
**Audited main commit:** `672b0ac8144012ec9ac14e9cae365b4dcbe82703`  
**Evidence:** post-merge CI run [#53136156343](https://github.com/tuanductran/soulmap-ai/actions/runs/53136156343), knowledge inventory artifact `18399832557`.

## Purpose and limits

This is a repository-wide structural and static ownership audit of the Python runtime and shipped Skills surface. It checks the current source registry, Python/Markdown overlap inventory, detector/Markdown overlap inventory, configuration usage, implementation references, package/resource inventory, and Python reachability report.

It is **not** a human linguistic review of every sentence in all 80 Skills files, a claim of language parity, or proof of behavior in an external LLM host. Semantic content review and locale-specific translation quality remain separate work.

## Repository inventory

| Surface | Count |
| --- | ---: |
| Python files across the repository | 261 |
| `src/soulmap/runtime/` Python files | 66 |
| `src/soulmap/devtools/` Python files | 35 |
| Python tests under `tests/` | 137 |
| Shipped `skills/**/*.md` files | 80 |
| Runtime source registry entries | 30 |
| Unique Markdown source paths in the registry | 30 |

All 30 registered source paths exist in the audited tree. The registry is intentionally a runtime-consumption map, not an inventory of every shipped Skill. The remaining Skills provide qualitative, specialist, voice, brand, writing, or localized knowledge to the LLM and are not expected to have Python runtime consumers.

## Ownership contract verified

- `skills/` owns semantic phrase groups, domain knowledge, qualitative response guidance, and derivative localized Markdown companions.
- Python owns executable configuration: weights, thresholds, routing priorities, policy switches, compiled expressions, deterministic mappings, normalization, loading, selection, validation, and enforcement.
- The crisis detector is a documented exception: its five human-authored language packs remain static Python constants. The independent selector and safety-gate checks continue to call the same detector under ADR 0001.
- Localized Skills do not imply matching deterministic runtime coverage. English remains canonical under ADR 0009.
- Tier 1 `risk_subject` is bounded context only and never changes crisis escalation under ADR 0010.

## Static audit results

The post-merge CI inventory reports:

| Check | Result |
| --- | ---: |
| Python/Markdown overlaps | 11 |
| Overlaps classified as `safety_protected_overlap` | 11 |
| Other `knowledge_duplicate` overlaps | 0 |
| Exact detector-code/Markdown overlaps | 0 |
| Active per-language crisis-pack constants | 15 |
| Orphaned per-language crisis-pack constants | 0 |
| Markdown implementation-reference findings | 0 |
| Runtime source-ownership audit | Passed |

The 11 protected overlaps are English Tier 1/Tier 2 crisis-related phrases also present as explanatory detection examples in Skills. The crisis detector does not load those Markdown sections; it consumes the static Python language packs. The audit explicitly classifies these overlaps as protected rather than ordinary duplicate runtime knowledge. They must not be deleted or migrated as a cleanup exercise.

The Python reachability report analyzed 112 production modules and marked 111 reachable. Its only review candidate was `src/soulmap/runtime/config/safety.py`. That file is an empty legacy stub, is not imported, and is documented as such in `docs/engineering/knowledge-architecture.md`. Reachability is review-only evidence, not deletion authorization; the stub is retained.

The resource inventory reports 83 shipped-knowledge entries because it includes the 80 Skills Markdown files plus the three root package files `LICENSE`, `SKILL.md`, and `SOULMAP.md`. It separately inventories internal templates and maintainer-only resources; these remain outside the shipped Skills boundary.

## Corrective action

The CI command previously allowed up to 519 unprotected `knowledge_duplicate` overlaps. The current audited inventory has zero such overlaps; the 11 crisis-related entries are separately classified as protected and are not counted against that limit.

The CI budget is therefore tightened to **zero unprotected knowledge duplicates**. Regression tests verify that an ordinary duplicate fails this budget while a classified safety-protected overlap remains permitted. This changes only the audit threshold and its tests; it does not alter runtime behavior, phrase packs, routing, thresholds, or Skills content.

## Detector-to-Skills crosswalk follow-up

**Follow-up baseline:** main commit `46fb912e17375daadc9209932e5ed5553aa3f01e`.

The crosswalk reconfirmed 66 runtime Python files, 80 shipped Skills Markdown files, and 30 registry entries mapping to 30 unique Markdown paths. These counts are not expected to match: the registry describes Python-consumed sources, while the remaining Skills are intentionally LLM-facing semantic, specialist, voice, brand, writing, or localized knowledge.

The runtime source identifiers are centralized, but section names passed to Markdown loaders are still literal arguments in consumer modules. `runtime_section()` is currently an exposed registry helper, not the section-name provider used by those consumers. This is a maintenance boundary, not evidence that current detectors read the wrong sections. A source can intentionally consume multiple sections (for example, primary activation signals plus readiness, absence, or context sections), so replacing every loader argument with the registry's single primary `signals` field would be an incomplete refactor.

The follow-up adds a contract test that statically resolves runtime source IDs (including local path aliases) and checks that literal headings passed to the generic Markdown loaders exist in their registered Skill files, ignoring fenced-code examples. Custom parsers for pattern mapping, stage classification, scope classification, and conversation synthesis remain governed by their dedicated parser/contract tests and the registry's contract-heading validation.

This test checks source/section wiring, not the semantic quality of every phrase, the LLM's interpretation, or locale parity. Those remain separate evaluation and content-review concerns. No runtime behavior, detector policy, Skills text, or package boundary is changed.

## Typed runtime result-contract follow-up

**Follow-up baseline:** main commit `a7dda307f2bc685282e4910ad1f3fe2e20ac080f`.

The first typed-contract slice formalizes four stable leaf result shapes at their owning modules: crisis detection, dependency analysis, scope classification, and stage detection. The safety gate's dependency and scope boundary validators now return those precise contracts after their existing runtime checks. Scope validation also checks the nullable `matched_keyword` field, which was part of every classifier result but was not previously checked by the gate validator.

This is intentionally not a wholesale conversion of routing dictionaries to dataclasses or a new shared contracts package. The framework selector composes heterogeneous detector context, safety metadata, optional template data, and debug events; its public result remains a separate audit target. CLI JSON payloads also remain untrusted runtime data: `TypedDict` is static documentation for a dictionary shape, not runtime validation. The stage-detector CLI's current cast-based input boundary and other CLI payload extraction paths need a dedicated compatibility review before changing their normalization behavior.

The new result annotations do not migrate semantic phrases, guidance, stage names, weights, thresholds, or locale content out of Skills/Python ownership as defined by ADR 0007. They only describe the executable interfaces that already exist. No detector matching, score, tier, priority, routing, crisis escalation, or user-facing response behavior is intended to change.

## Package evidence after the audit snapshot

After the audited snapshot, main advanced to `ad1d8c966c4d0d917f97974a1e284721c22c8e2f` and raised the direct runtime dependency floor to `markdown-it-py>=4.4.0`, locked at 4.4.0. This is relevant because `src/soulmap/runtime/io/markdown.py` instantiates the `commonmark` preset. The upstream [4.4.0 changelog](https://github.com/executablebooks/markdown-it-py/blob/master/CHANGELOG.md#440---2026-12-16) documents security fixes for exponential-time HTML-tag matching with non-ASCII whitespace, quadratic HTML-comment scanning, linkify rules, and smart-quote processing. The post-update CI, Python Compatibility, and CodeQL workflows on that main commit all passed. This audit proposes no additional package change.

## Post-audit runtime/Skills delta verification

**Verified main commit:** `52ebdd6b297487bbf94742d4fa47d261f004fdf2` (2027-01-02).  
**Comparison baseline:** the original audit commit `672b0ac8144012ec9ac14e9cae365b4dcbe82703`.

The repository tree comparison confirms the following current inventory:

| Surface | Original audit | Current main |
| --- | ---: | ---: |
| Python files across the repository | 261 | 264 |
| `src/soulmap/runtime/` Python files | 66 | 66 |
| `src/soulmap/devtools/` Python files | 35 | 35 |
| Python tests under `tests/` | 137 | 140 |
| Shipped `skills/**/*.md` files | 80 | 80 |
| Runtime source registry entries | 30 | 30 |
| Unique Markdown source paths in the registry | 30 | 30 |

The three additional Python files are contract tests for detector result types, framework-selection results, and canonical crisis Skill references. The runtime source registry still has 30 unique identifiers mapped to 30 unique Skill paths.

A content-hash comparison of the full `skills/` tree found **no added, deleted, or modified Skill Markdown files** between the original audit commit and this verification commit. The runtime tree retained all 66 files, with no runtime file additions or deletions; nine existing modules changed:

- `detectors/crisis_detector.py`
- `detectors/dependency_detector.py`
- `detectors/pattern_detector.py`
- `guards/response_contract.py`
- `guards/response_safety_gate.py`
- `io/cli_payload.py`
- `routing/framework_selector.py`
- `routing/scope_classifier.py`
- `routing/stage_detector.py`

The **runtime/Skills-specific** changes in PRs #1170-#1175 are bounded to typed result contracts, validation of malformed safety-gate/CLI payloads, read-only `Mapping` interfaces, and correction of Tier 1 runtime instructions to reference the canonical Crisis guidance in `skills/meta/framework-template-map.md` and `skills/meta/redirect-templates.md`. The stage detector's returned signal list is now explicitly selected for the chosen stage. These runtime/Skills changes do not add or remove detector phrases, change scoring weights or thresholds, alter framework priorities, change crisis matching or `risk_subject` classification, or change locale selection. The CLI now rejects malformed payload shapes rather than silently accepting some invalid inputs; supported top-level message arrays and the dependency detector's empty-input `NO_DATA` contract remain covered by smoke tests.

**Separate devtools evaluation behavior:** PR #1173 also changed evaluation failure semantics. A category/group filter that selects no groups now fails closed, and an empty response-evaluation dataset returns a failed result (exit code 1), rather than being treated as a successful empty run. This is a maintainer evaluation-contract change, not a runtime detector or Skills-content change.

PR #1177 changes packaging membership and artifact-boundary validation only. It does not modify runtime source mapping or Skill content.

The current-main CI knowledge-audit job completed successfully, including the zero-unprotected-duplicate audit and resource inventory. The Ubuntu-latest knowledge-ownership audit step also passed. Python Compatibility passed on Python 3.11-3.14, and CodeQL passed on this merge commit. The full post-merge CI workflow subsequently completed successfully on this exact main commit, including the Ubuntu-latest safety, advanced-response, grouped-routing, and Markdown-contract eval steps, cross-platform lint, build, and knowledge audit.

### Locale and safety matrix disposition

The locale capability matrix's semantic baseline remains valid for the surfaces checked here. The changes since its recorded runtime baseline are typed-contract and CLI-boundary hardening plus a correction to Tier 1 instruction references; they do not change crisis language-pack membership, scope-language selection, locale normalization, or the language coverage of dependency/framework/stage detectors. The localized companion files are unchanged. Therefore this audit does **not** claim new locale capability and does not update the matrix merely to replace its SHA with a newer commit that contains no locale-behavior change.

The existing 11 Python/Markdown overlaps remain classified as safety-protected crisis examples. The zero budget for unprotected knowledge duplicates remains in force. The empty `src/soulmap/runtime/config/safety.py` reachability candidate remains retained; no file is deleted based on reachability output.

## Updated follow-up disposition

The earlier next-audit items have since been addressed by merged PRs #1170-#1175 and #1177:

1. Typed detector results, framework-selection result contracts, and bounded CLI payload validation are implemented with regression/contract coverage.
2. Tier 1 instruction references are synchronized with canonical Skills; the locale matrix continues to distinguish localized semantic guidance from deterministic runtime coverage.
3. The packaging member contract and shipped-link audit now use the same canonical source-member boundary, with both artifacts verified on the PR head.
4. Toolchain and dependency maintenance remain governed by the existing locked-toolchain, Ruff, Pyright, Deptry, pip-audit, and compatibility CI checks.

No additional broad Python-to-Markdown migration, detector phrase expansion, locale-runtime expansion, or runtime refactor is justified by this delta comparison. Reopen the audit when a concrete Skill change, runtime source/consumer change, locale behavior change, or reproducible safety/evaluation gap creates new evidence. Continue derivative localized Skill work only within ADR 0009: English remains canonical, localized companions remain derivative, and they do not imply runtime locale parity.

## Validation evidence

On the audited main commit, CI, Python Compatibility, and CodeQL completed successfully. The CI matrix passed lint on Ubuntu 24.04, Ubuntu latest, macOS, and Windows; the build and knowledge-audit jobs passed. The Ubuntu-latest job reported `PASS knowledge ownership boundaries` and `No known vulnerabilities found` from `pip-audit`. No local test execution is claimed by this report.
