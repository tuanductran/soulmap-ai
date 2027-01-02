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

## Current-main delta verification (2027-01-02)

**Verified main commit:** `bb879789e0eb9a0fd98f334942ed5a2b731f3a46`.  
**Comparison baseline:** the prior post-audit verification commit `52ebdd6b297487bbf94742d4fa47d261f004fdf2`.

The Git tree and source registry were re-counted on the verified main tree:

| Surface | Current count |
| --- | ---: |
| Python files across the repository | 264 |
| `src/soulmap/runtime/` Python files | 66 |
| `src/soulmap/devtools/` Python files | 35 |
| `src/action/` Python files | 9 |
| `scripts/` Python files | 12 |
| Python tests under `tests/` | 140 |
| Shipped `skills/**/*.md` files | 80 |
| Runtime source registry entries | 30 |
| Unique Skill paths in the runtime source registry | 30 |

The six commits between the previous verification and this main commit are PRs #1178-#1183. Their runtime/Skills impact was separated by comparing the actual changed-file set:

- PR #1179 adds Phase 3 localized summaries for Soulmate Longing and Partnership Patterns.
- PR #1180 adds Phase 4 Relationship Reflection supporting summaries and preserves its non-primary-framework status and Harm Exception.
- These localization changes update `SOULMAP.md`, root `SKILL.md`, locale companions/indexes, docs, and contract tests. They do not change Python runtime files, detector signals, routing priorities, thresholds, safety enforcement, or locale negotiation.
- PR #1182 checks raw stdin size before optional whitespace trimming.
- PR #1183 replaces unbounded stdin reads with bounded 64 KiB chunks while tracking the configured limit plus one text character. It retains exact UTF-8 byte validation and adds regression coverage for over-limit streams, raw-size-before-strip behavior, multibyte input, and `SOULMAP_MAX_INPUT_BYTES=sys.maxsize`.

The registry still contains 30 Python-owned source mappings to 30 distinct shipped Markdown paths. On PR #1183's exact head `5d4e19c45e4d268c9f0d97dab3829784cf3279ef`, Python Compatibility 3.11-3.14, CI, CodeQL, P-level safety governance, and autofix all completed successfully. CI included cross-platform lint, knowledge ownership and inventory audits, Vulture, Deptry, pip-audit, focused behavior tests and coverage, safety mutation tests, cross-platform smoke tests, safety evals, advanced response evals, grouped routing/source evals, Markdown contract sync evals, and build. PR #1183 was squash-merged as `bb879789e0eb9a0fd98f334942ed5a2b731f3a46`. Post-merge workflows on that commit were still running when this report was refreshed; this report does not claim their completion. No local test execution is claimed.

### Bounded stdin hardening (merged PR #1183)

The final reader caps each `TextIO.read(size)` call at 64 KiB and tracks the remaining character allowance across reads. This prevents a very large `SOULMAP_MAX_INPUT_BYTES` value (including `sys.maxsize`) from being passed directly as a single `read(size)` argument, while bounding total text consumed to the configured limit plus one character. Once the limit-plus-one allowance is consumed, the reader emits a generic over-limit error rather than reporting the truncated prefix as the total input size. If EOF is reached within the bound, the complete text is checked against its exact UTF-8 byte length.

Python 3.11 documents that `TextIOBase.read(size)` returns at most `size` characters and reads to EOF only when size is negative or `None` ([Python 3.11 io documentation](https://docs.python.org/3.11/library/io.html)). This is why the implementation separately bounds each text read and validates the UTF-8 byte count after collecting the bounded input.

Codex identified two edge cases during review: reporting a truncated prefix as the total byte count, and passing an enormous configured size to `TextIO.read`. Both were fixed and their review threads resolved. The final Codex review attempt could not complete because the repository's Codex review usage limit was reached; the final diff was manually reviewed against both findings and all exact-head required CI checks passed. CodeRabbit skipped review under its OSS eligibility configuration. No unresolved review threads remained at merge.

### Disposition

The current-main comparison does not show Python/Skills semantic drift requiring a broad runtime refactor. Python continues to own executable policy and deterministic enforcement; Markdown continues to own semantic knowledge and qualitative response guidance. The Phase 3/4 companions remain derivative and do not claim runtime language parity. The stdin work is isolated input-boundary hardening and does not alter detector behavior, framework routing, crisis precedence, or safety policy.

This verification is structural and source-backed. It does not claim a human linguistic review of every localized sentence, comprehensive detector phrase coverage, or verification of the external LLM host.


## Current-main delta verification (2027-01-02, after PR #1185)

**Verified main commit:** `2525b77b89304f824bb8f1ee75b1793007342955`.  
**Previous report baseline:** `bb879789e0eb9a0fd98f334942ed5a2b731f3a46` (PR #1183).

PR #1185 closes the remaining unbounded stdin reads in the runtime CLI entrypoints. The shared bounded reader introduced in PR #1183 is now used by all four remaining runtime CLIs:

- `src/soulmap/runtime/detectors/dependency_detector.py`
- `src/soulmap/runtime/guards/resource_sanitizer.py`
- `src/soulmap/runtime/guards/response_contract.py`
- `src/soulmap/runtime/guards/response_safety_contract.py`

The PR also updates `src/soulmap/runtime/io/cli_payload.py` to expose bounded text input while preserving empty-input behavior, and adds or adjusts regression coverage in:

- `tests/unit/runtime/io/test_cli_payload_limits.py`
- `tests/contract/safety/test_response_safety_cli.py`
- `tests/contract/safety/test_response_validators.py`

The dependency detector preserves its empty-input `NO_DATA` contract and error JSON/exit-code behavior. The other three CLIs now use the shared bounded JSON reader. The configured input limit is checked against the original UTF-8 input before optional whitespace stripping. This is input-boundary hardening only: it does not change detector signals, response categories, routing, crisis precedence, safety policy, or generated wording.

PR #1185 changed eight existing files and did not add or remove Python modules, Skills Markdown, or package members. Accordingly, the previous structural inventory remains applicable; this delta update does not claim a fresh repository-wide recount or a new linguistic review of Skills.

### Validation evidence for PR #1185

The exact PR head `7791f1d7face544187508aece1ad0594c2f3cc34` passed its required CI matrix before squash merge. The post-merge workflows were then verified on the exact main commit `2525b77b89304f824bb8f1ee75b1793007342955`:

| Workflow | Run | Result |
| --- | ---: | --- |
| CI (knowledge audit, cross-platform lint, tests/evals, build) | [53293018840](https://github.com/tuanductran/soulmap-ai/actions/runs/53293018840) | Passed |
| Python Compatibility (3.11-3.14) | [53293018784](https://github.com/tuanductran/soulmap-ai/actions/runs/53293018784) | Passed |
| Knowledge Cache Benchmark | [53293018780](https://github.com/tuanductran/soulmap-ai/actions/runs/53293018780) | Passed |
| CodeQL Python | [53293018774](https://github.com/tuanductran/soulmap-ai/actions/runs/53293018774) | Passed |

CodeRabbit skipped review under its OSS eligibility configuration. The Codex review attempt could not complete because the usage limit was reached. The exact final diff was manually reviewed, no unresolved review threads remained, and the required exact-head CI checks passed before merge. No local test execution is claimed.

The implementation follows the Python 3.11 `TextIOBase.read(size)` contract: a non-negative size bounds returned characters, while a negative or omitted size reads until EOF ([Python 3.11 I/O documentation](https://docs.python.org/3.11/library/io.html)). The implementation therefore bounds each read and separately validates the complete bounded input's UTF-8 byte length.

### Updated disposition

As of `2525b77b89304f824bb8f1ee75b1793007342955`, all four runtime CLI entrypoints identified in the prior review use the shared bounded stdin boundary. The Python/Skills ownership conclusion remains unchanged: Python owns executable policy and deterministic enforcement; Markdown owns semantic knowledge and qualitative response guidance. No evidence from this PR justifies a broad Python-to-Markdown migration, detector phrase expansion, locale-runtime expansion, or unrelated runtime refactor. Reopen those audits only when a concrete source change or reproducible behavior/evaluation gap provides new evidence.
