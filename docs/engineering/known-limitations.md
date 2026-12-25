# Known Architecture Limitations

This document is the canonical reference for SoulMap AI's intentional
architectural limitations and boundaries.

Every entry here describes a deliberate design decision, not a defect.
Each limitation exists because relaxing it would create a specific risk
that outweighs any gain.

This document does not duplicate content that already lives authoritatively
elsewhere. Where a limitation is already described in full in another
document, this file summarizes the boundary and links to the authoritative
source.

**Audience:** contributors, reviewers, AI agents, and anyone evaluating
whether a proposed change is consistent with the project's design.

**Related documents:**

- [`SOULMAP.md`](../../SOULMAP.md) - baseline doctrine, safety law, and
  shipped package contract
- [`docs/engineering/repo-contract.md`](repo-contract.md) - structural
  source of truth for every top-level repository surface
- [`docs/engineering/safety-architecture.md`](safety-architecture.md) -
  end-to-end request pipeline and layer ownership
- [`docs/engineering/knowledge-architecture.md`](knowledge-architecture.md)
  - how the runtime loads knowledge from Markdown and which modules are
  protected

---

## Summary table

| Limitation | Category | Section |
| --- | --- | --- |
| Python does not generate AI responses | Intentional design | [AI response generation](#ai-response-generation) |
| Markdown owns semantic knowledge and qualitative guidance | Intentional design | [Markdown knowledge ownership](#markdown-knowledge-ownership) |
| Python owns executable configuration and enforcement | Intentional design | [Python runtime responsibilities](#python-runtime-responsibilities) |
| Safety enforcement is deterministic only | Intentional design | [Safety enforcement boundaries](#safety-enforcement-boundaries) |
| Exactly one primary framework per request | Intentional design | [Routing boundaries](#routing-boundaries) |
| Two shipping archive formats plus a generated Library manifest | Implementation boundary | [Packaging boundaries](#packaging-boundaries) |
| `SOULMAP.md` is the only doctrine source | Intentional design | [Documentation ownership](#documentation-ownership) |
| Architecture decisions are recorded in ADRs | Intentional design | [Architecture ownership](#architecture-ownership) |
| Safety coverage is detector-specific and uneven across languages | Current limitation | [Language limitations](#language-limitations) |
| Response-quality evals are advisory and do not score live host output | Intentional design | [Evaluation limitations](#evaluation-limitations) |
| Content changes belong in Markdown | Contributor expectation | [Contributor expectations](#contributor-expectations) |

---

## AI response generation

### What it is

SoulMap's Python runtime does not generate AI responses. It routes, validates,
packages, and enforces safety. The underlying language model produces response
text. The Python layer never writes, rewrites, or synthesizes what the model
returns.

### Why it exists

SoulMap follows a knowledge-first architecture. The underlying language model
generates response text. Markdown under `skills/` and `SOULMAP.md` owns the
semantic knowledge, qualitative response guidance, voice, and doctrine that
shape that text. Python owns executable configuration and enforcement, including
scoring weights, thresholds, routing priorities, policy switches, and deterministic
response constraints. Python executes, normalizes, routes, validates, and enforces
the knowledge; it does not generate the response itself.

### Why it is intentional

The boundary is explicit: Markdown defines semantic knowledge and human-readable
guidance; Python owns executable configuration and enforcement. Qualitative
response guidance is reviewable in Markdown, while deterministic constraints
and their enforcement remain inspectable in Python and its tests.

### Benefits

- Content changes do not require Python expertise or a Python deployment.
- Safety properties can be reviewed in Markdown before they are wired into
  enforcement code.
- The runtime can be independently tested against Markdown contracts without
  an LLM.

### Implementation boundary

```mermaid
flowchart LR
    A[Framework selector\n+ safety gate\ndecide routing] ==> B[LLM generates\nresponse text\nfollowing the instruction]
    B ==> C[response_contract.py\nstructure validation]
    B ==> D[resource_sanitizer.py\nbanned vocabulary]
    B ==> E[response_safety_contract.py\ncontent safety]
    C ==> F{All PASS?}
    D ==> F
    E ==> F
    F -- no ==> G[Rewrite required]
    F -- yes ==> H[Response delivered]
```

The diagram shows the required integration sequence; it is not evidence that a
production host or delivery adapter is included in this repository.

The three response validators in `src/soulmap/runtime/guards/` check generated
text; they never produce it. This repository does not include the production
LLM host or delivery adapter, so the package cannot prove that an external host
runs all three validators before delivering every live response. The local
`eval-responses` harness invokes the validators against its own composed
reference responses; that is not an end-to-end test of a deployed host. Any
production integration must call all three validators and block delivery when
a validator requires a rewrite.

### Related documentation

- [`docs/engineering/safety-architecture.md`](safety-architecture.md), Layer 4 section
- [`docs/engineering/API.md`](API.md) for the selector's output contract

### Related implementation

- `src/soulmap/runtime/guards/response_contract.py`
- `src/soulmap/runtime/guards/resource_sanitizer.py`
- `src/soulmap/runtime/guards/response_safety_contract.py`

---

## Markdown knowledge ownership

### What it is

Semantic detection phrases, domain concepts, framework guidance, voice rules,
safety doctrine, and brand guidance live in `skills/` or `SOULMAP.md` as
Markdown. Python parses and applies those semantic inputs. Executable runtime
configuration - including scoring weights, thresholds, routing priorities,
policy switches, and deterministic response constraints - is Python-owned and
must not be duplicated in Markdown as an authoritative configuration source.

### Why it exists

The core architectural principle is one authoritative source for each kind of
knowledge or executable value. Change semantic phrases and qualitative guidance
in Markdown; change weights, thresholds, routing priorities, policy switches,
and deterministic constraints in Python. Duplicating either value across both
surfaces creates silent drift between documentation and runtime behavior.

### Why it is intentional

`uv run soulmap audit-knowledge` checks phrase/configuration drift; it is not a complete
ownership or packaging audit. `uv run soulmap audit-knowledge-ownership` checks source
registry usage and direct-path bypasses. Read the current parser and consumer when
classifying a Markdown section, and use packaging/artifact verification for claims
about what ships. Each semantic phrase and executable value should still have one
authoritative source.

### Benefits

- Semantic phrase and qualitative guidance changes belong in Markdown.
- Executable weights, thresholds, priorities, switches, and deterministic constraints belong in Python.
- Contributors can review behavioral knowledge in Markdown without needing to own runtime implementation.
- The audit commands and tests detect specific classes of drift; they do not replace reading the relevant parser, consumer, and packaging contract.

### Implementation boundary

```mermaid
flowchart LR
    A["skills/ and SOULMAP.md\nsemantic knowledge + guidance"] --> B["Python knowledge loaders\nparse + normalize"]
    C["Python-owned runtime configuration\nweights, thresholds, priorities"] --> D["Detectors + routing + guards\nexecute + validate + enforce"]
    B --> D
    D -- instruction contract --> E[LLM]
```

The one intentional exception is crisis detection, which uses hardcoded
Python constants rather than Markdown-loaded phrase lists. That exception is
documented fully in the protected-modules section of
[`knowledge-architecture.md`](knowledge-architecture.md#protected-modules)
and summarized in the [Language limitations](#language-limitations) section
below.

### Related documentation

- [`docs/engineering/knowledge-architecture.md`](knowledge-architecture.md)
  - authoritative description of how the runtime loads Markdown, which
  modules are the protected exception, and the guidelines for changing the
  knowledge layer
- [`SOULMAP.md`](../../SOULMAP.md), "Knowledge file usage" section

### Related implementation

- `src/soulmap/runtime/knowledge/keyword_lists.py`
- `src/soulmap/runtime/knowledge/pattern_source.py`
- `src/soulmap/runtime/knowledge/runtime_config.py` - Python-owned executable configuration
- shipped knowledge under `skills/` - runtime integration contracts are internal and not distributed

---

## Python runtime responsibilities

### What it is

The Python runtime in `src/soulmap/runtime/` is responsible for orchestration, routing,
knowledge loading, validation, and safety enforcement. Maintainer packaging belongs to
`src/soulmap/devtools/`, not the runtime layer.
It is not responsible for generating responses, defining brand voice, writing
framework content, or making content decisions.

### Why it exists

Keeping Python's scope narrow is what makes the system testable in isolation.
Routing, validation, and safety enforcement can be unit-tested and evaluated
without invoking an LLM. If Python also generated content, those same tests
would need to mock or call an LLM, making the test suite brittle and
environment-dependent.

### Why it is intentional

The split also enforces a contribution discipline: if a contributor finds
themselves editing Python to change semantic phrases, qualitative framework
guidance, voice, or doctrine, that is a signal the change belongs in Markdown.
Changes to executable weights, thresholds, priorities, policy switches, and
deterministic constraints belong in Python. `SOULMAP.md` names the broader
knowledge-first boundary under "Knowledge file usage."

### Benefits

- The runtime is independently testable.
- Safety enforcement can be verified without an LLM.
- Contributors know exactly where content changes go.

### Implementation boundary

| Python layer | Responsible for | Not responsible for |
| --- | --- | --- |
| `src/soulmap/runtime/detectors/` | Signal detection from message text | Deciding what a signal means for routing |
| `src/soulmap/runtime/routing/` | Framework selection and priority | Generating the response for the selected framework |
| `src/soulmap/runtime/guards/` | Response structure and content safety validation | Rewriting or generating response text |
| `src/soulmap/runtime/knowledge/` | Parsing and normalizing semantic Markdown knowledge | Authoring semantic knowledge or owning executable policy values |
| `src/soulmap/runtime/knowledge/runtime_config.py` | Python-owned executable configuration for runtime policy and deterministic behavior | Duplicating authoritative runtime values in Markdown |
| `src/soulmap/devtools/` | CLI tooling: format, lint, eval, build | Product behavior |

### Related documentation

- [`docs/engineering/repo-contract.md`](repo-contract.md), Top-Level Contract table
- [`docs/engineering/safety-architecture.md`](safety-architecture.md)

### Related implementation

- `src/soulmap/runtime/` - full runtime source
- `src/soulmap/devtools/` - full tooling source

---

## Safety enforcement boundaries

### What it is

SoulMap's runtime safety enforcement uses deterministic, pattern-based
detection: regex and substring matching only. It does not perform semantic
understanding, intent classification, or probabilistic scoring of whether a
response is safe.

### Why it exists

Deterministic enforcement produces results that can be audited without
running an LLM. A regex match either fires or it does not. This makes
enforcement behavior testable with unit tests rather than requiring expensive
LLM-in-the-loop evaluation.

The safety gate and response validators check specific, enumerable categories:

- crisis tier (exact phrase list)
- dependency reinforcement (specific banned patterns)
- diagnosis claims (word-list match)
- prediction presented as fact (phrase-level detection)
- guru positioning (pattern match)
- excessive certainty (phrase-level detection)
- structural rules: question count, semicolons, bullet points

### Why it is intentional

Semantic safety classification at inference time would introduce failure modes
that are difficult to test and harder to reason about. A deterministic system
can be exhaustively enumerated; a semantic one cannot.

The trade-off is acknowledged: deterministic detection can miss novel phrasings
of prohibited content. That limitation is addressed through defense-in-depth
(three separate validator layers, plus pre-response routing checks) rather than
by replacing deterministic enforcement with probabilistic classification.

### Benefits

- The deterministic checks implemented in this package are testable without an LLM.
- A matched safety violation has a clear, inspectable cause.
- The safety evaluation suite (`tests/eval_regression/test_safety_evals.py`)
  can run in CI without LLM dependencies.

### Implementation boundary

The three response validators provide the package's post-generation checks.
They are callable components; they do not automatically intercept an external
host's response or delivery path. When an integration invokes them, they inspect
LLM-generated text and report violations; they do not rewrite responses.

This repository does not include the production LLM host or delivery adapter, so
it cannot establish that the validators run before every live response reaches a
user. A production integration must call all three validators, handle their
results, and block delivery until any required rewrite has been completed.

Pre-generation routing (the framework selector and safety gate) uses the same
deterministic detection approach for routing decisions.

### Related documentation

- [`docs/engineering/safety-architecture.md`](safety-architecture.md),
  "Layer 4" and "Why safety is layered instead of centralized" sections
- [`docs/engineering/safety-enforcement-matrix.md`](safety-enforcement-matrix.md)
  - the rule-by-rule mapping of `SOULMAP.md` safety rules to code, tests,
  and evals with current enforcement status
- [`docs/engineering/API.md`](API.md#response-safety-contract-validator)

### Related implementation

- `src/soulmap/runtime/guards/response_safety_contract.py`
- `src/soulmap/runtime/guards/response_contract.py`
- `src/soulmap/runtime/guards/resource_sanitizer.py`
- `src/soulmap/runtime/guards/response_safety_gate.py`
- `tests/eval_regression/test_safety_evals.py`

---

## Routing boundaries

### What it is

The framework selector produces exactly one primary framework per request.
Framework combination is not a runtime concept. The `secondary_layer` field
in selector output is an annotation only; it is never used to activate a
second primary framework simultaneously.

### Why it exists

`SOULMAP.md`'s framework-selection rules require exactly one primary framework
at a time: "apply exactly one primary framework at a time" and "never combine
two primary frameworks in one response." Implementing combination at the
routing layer would violate the core doctrine.

The priority ordering (crisis > dependency > sanctuary > grief > ... > mirror)
exists so that when multiple signals are present, there is always an
unambiguous winner. Combination logic would create ambiguity about how to
merge two frameworks' response structures and would be impossible to test
exhaustively.

### Why it is intentional

Single-framework routing is both a doctrine requirement and an engineering
simplification. Every branch in `framework_selector.py` terminates in a
single `primary_framework` value. The safety gate can re-derive crisis and
dependency from the raw message and compare against the selector's output
precisely because there is one selection to compare against.

### Benefits

- Selection is deterministic and fully testable.
- The safety gate's override logic is unambiguous.
- `SOULMAP.md` priority rules map directly to framework-selector code.

### Implementation boundary

```mermaid
flowchart TD
    A[Request] ==> B[Detectors run in priority order]
    B ==> C{First matching condition}
    C ==> D[primary_framework: exactly one value]
    D ==> E[safety gate]
    E ==> F[Output: primary_framework, mode, safety_status, instruction]
```

The selector returns `primary_framework` as a single string. There is no
array variant, no combined-framework variant, and no mechanism for routing
to fall through to multiple frameworks simultaneously.

### Related documentation

- [`docs/engineering/safety-architecture.md`](safety-architecture.md),
  "Layer 2, framework selector" and "Priority order and override behavior" sections
- [`SOULMAP.md`](../../SOULMAP.md), "Framework selection" section
- [`skills/meta/orchestration.md`](../../skills/meta/orchestration.md)
  - doctrine-level decision tree that mirrors the Python selector's ordering
- [`docs/engineering/API.md`](API.md#framework-selector)
  - selector JSON contract

### Related implementation

- `src/soulmap/runtime/routing/framework_selector.py`

---

## Packaging boundaries

### What it is

The SoulMap build system produces exactly two distribution archives:
`dist/soulmap-ai.zip` and `dist/soulmap-ai.skill`. The Library workflow also
generates `dist/soulmap-ai-library.json`, a metadata manifest rather than a
third archive. The content of each archive and the manifest contract are fixed
by [`docs/engineering/repo-contract.md`](repo-contract.md) and
[`docs/operations/LIBRARY.md`](../operations/LIBRARY.md).

`templates/` is excluded from both archives. It is internal-only. The
`.claude/` local workflow layer is excluded from both archives.
`.claude-plugin/` is included only in `dist/soulmap-ai.skill`, not in
`dist/soulmap-ai.zip`.

### Why it exists

Packaging scope is fixed so that what ships can be verified by extraction
checks in CI and in the release workflow. If the artifact contents were
unbounded, the verification step would have no expected state to compare
against.

### Why it is intentional

The two-archive model separates standard knowledge extraction (zip) from
skill-package tooling (skill). The generated Library manifest records the
inventory and integrity metadata for those archives; it is not an installable
archive. A consumer using document-style AI tooling does not receive the
`.claude-plugin/` metadata, which is relevant only to skill-oriented
environments.

### Benefits

- Packaging is verifiable in CI.
- Internal-only content (`templates/`, `.claude/`) cannot accidentally ship.
- Skill-package consumers receive the `.claude-plugin/` metadata they need;
  standard consumers do not receive noise.

### Implementation boundary

| Artifact | Includes | Excludes |
| --- | --- | --- |
| `dist/soulmap-ai.zip` | `skills/`, `SKILL.md`, `SOULMAP.md`, `LICENSE` | `templates/`, `.claude/`, `.claude-plugin/` |
| `dist/soulmap-ai.skill` | zip contents plus `.claude-plugin/` | `templates/`, `.claude/` |
| `dist/soulmap-ai-library.json` | Derived skill inventory, project version, compatibility metadata, release URL, archive sizes, and SHA-256 digests | No archive payloads; metadata only |

### Related documentation

- [`docs/engineering/repo-contract.md`](repo-contract.md), Top-Level Contract table
- [`docs/operations/UPLOAD.md`](../operations/UPLOAD.md)

### Related implementation

- `src/soulmap/devtools/` - build CLI entry points
- `.distignore` - exclusion list for build packaging
- `.github/workflows/release.yml` - release packaging steps

---

## Documentation ownership

### What it is

SoulMap has exactly one source of truth for each documentation concern:

- `SOULMAP.md` owns baseline doctrine, safety rules, framework hierarchy,
  response behavior, and shipped package guidance.
- `AGENTS.md` owns the baseline contract for AI coding agents working in this
  repository: project shape, build and test commands, and workflow rules. It
  is not shipped and does not restate SoulMap doctrine.
- `docs/engineering/repo-contract.md` owns the structural source of truth
  for every repository surface.
- `docs/` owns explanatory and operational documentation for contributors,
  testers, and operators.
- `skills/` owns shipped knowledge content: framework text, voice rules,
  brand doctrine, safety knowledge.
- `templates/` owns internal-only product and brand copy that does not ship.

No documentation concern is split across multiple authoritative sources.
Cross-references are acceptable; duplication of authoritative content is not.

### Why it exists

Duplicated documentation creates drift. If `SOULMAP.md` and a `docs/` file
both claim to define the framework priority hierarchy, they will eventually
disagree. The `repo-contract.md` drift rules enforce that each important repo
surface is documented once as the primary source of truth.

### Why it is intentional

Single-source documentation is the same principle applied to documentation
that Markdown knowledge ownership applies to content. One place to change a
rule means one place to get it wrong, but also one place to audit.

### Benefits

- A contributor updating a rule knows where the canonical version lives.
- Documentation reviews have a clear locus.
- CI Markdown contract checks can validate that documented structures match
  actual repository state.

### Implementation boundary

When this document or any `docs/` file mentions a rule that is already
authoritative in `SOULMAP.md` or `repo-contract.md`, it links to that source
rather than restating the rule. `SOULMAP.md` is never overridden by `docs/`.

### Related documentation

- [`docs/engineering/repo-contract.md`](repo-contract.md), "Drift rules" section
- [`SOULMAP.md`](../../SOULMAP.md), "Working rules for AI agents" section

---

## Architecture ownership

### What it is

Binding architectural decisions are recorded as Architecture Decision Records
(ADRs) in `docs/engineering/adr/`. ADRs are permanent and immutable once
accepted. They document the decision itself, the context that drove it, the
alternatives considered, and the rationale for the choice made.

### Why it exists

Architectural decisions that are not recorded get re-litigated. If the
reasons for a decision are not captured, future contributors may reverse it
without understanding the tradeoffs. ADRs make the "why not the alternative"
argument durable.

The crisis detection duplication ADR
([`docs/engineering/adr/0001-layered-crisis-detection.md`](adr/0001-layered-crisis-detection.md))
is the canonical example: it permanently records why the crisis detector runs
twice per request and what class of selector bug that duplication protects
against. Without it, the duplication would appear as dead code to be cleaned
up.

### Why it is intentional

Architecture ownership through ADRs creates a review surface. A proposed
change that conflicts with an existing ADR requires explicitly revisiting the
ADR before the change can proceed. That process is visible in code review.

### Benefits

- Architectural decisions cannot be accidentally reversed.
- Reviewers have a canonical reference for the "why" behind structural choices.
- New contributors can reconstruct the reasoning history.

### Implementation boundary

ADRs live in `docs/engineering/adr/`. They are documentation artifacts only;
no executable code lives in that directory. An ADR is considered binding until
it is superseded by a newer ADR that explicitly replaces it.

### Related documentation

- [`docs/engineering/adr/0001-layered-crisis-detection.md`](adr/0001-layered-crisis-detection.md)
  - the permanent decision record for dual crisis detection call sites
- [`docs/engineering/crisis-detection-layering-review.md`](crisis-detection-layering-review.md)
  - the full defense-in-depth argument that the ADR codifies

---

## Language limitations

### English-first response policy

English is the canonical authoring language for SoulMap doctrine and shipped
knowledge. The root Skill instructs the LLM to respond in the user's language
unless the user requests another language. This model instruction does not
make deterministic Python detectors multilingual and cannot establish how an
external production host selects response language.

The runtime retains selected crisis phrase packs for English, Vietnamese,
Spanish, French, and Chinese, plus limited Vietnamese scope phrases. These
are narrow safety-oriented signals, not comprehensive language support.
Dependency detection, stage/framework detection, and response-content safety
patterns remain predominantly English-oriented. Structural validation is
language-neutral only where its implementation permits; punctuation-specific
checks may not cover every writing system.

Do not infer runtime locale from message language or location. Do not bulk
translate the knowledge base or expand locale negotiation without a separate
product requirement and engineering decision.

### What it is

Crisis detection has curated phrase packs for five languages: English (`en`),
Vietnamese (`vi`), Spanish (`es`), French (`fr`), and Chinese (`zh`). Each
language is a static, hardcoded Python module with three manually authored
phrase tuples: `CRISIS_TIER1`, `CRISIS_TIER2`, and `GRANDIOSITY_SIGNALS`.
These are selected signal phrases, not complete language coverage.

Adding a language requires adding a new `safety_<code>.py` module and
importing it from `crisis_language_packs.py`. No other part of the detection
pipeline changes.

### Why it exists

Crisis detection is the one deliberate exception to the Markdown knowledge
ownership rule. The full rationale is in
[`knowledge-architecture.md`](knowledge-architecture.md#protected-modules):
a parsing error or incomplete Markdown loading path could miss a genuine
crisis signal. Static Python eliminates that failure mode. Crisis phrase lists
are authored by humans for safety and must be explicit and reviewable.

### Why it is intentional

The five-language phrase-pack inventory is current state, not a permanent
ceiling. Each language requires careful human authorship of crisis phrases.
The bar for adding a language is not technical difficulty but the availability
of a qualified author who can verify the phrase list is clinically appropriate.

Any proposal to migrate crisis detection to Markdown loading requires a full
pass of the safety and crisis evaluation suites before and after the change,
independent verification that every signal variant is preserved, and explicit
sign-off that the Markdown parsing path is reliable enough for safety use. The
default answer to that migration is no.

### Benefits

- Static phrase lists are reviewable without runtime knowledge.
- Crisis detection cannot break due to a Markdown parsing error.
- Each supported language's phrase list is explicit and auditable.

### Current language scope

`SOULMAP.md` is the authoritative safety policy, and its rules apply regardless
of the user's language. That normative scope is not a claim that every runtime
detector supports every language. The concrete code and test evidence remains
in the [safety enforcement matrix](safety-enforcement-matrix.md).

| Language | Module | Curated crisis phrase scope |
| --- | --- | --- |
| English | `config/safety_en.py` | Crisis tier 1, tier 2, grandiosity signals |
| Vietnamese | `config/safety_vi.py` | Crisis tier 1, tier 2, grandiosity signals |
| Spanish | `config/safety_es.py` | Crisis tier 1, tier 2, grandiosity signals |
| French | `config/safety_fr.py` | Crisis tier 1, tier 2, grandiosity signals |
| Chinese | `config/safety_zh.py` | Crisis tier 1, tier 2, grandiosity signals |

The five packs are concatenated and matched as a shared phrase pool. The runtime
does not identify the user's language, select a language-specific detector, or
provide a language-specific fallback. An unmatched message therefore produces
no signal from these phrase checks; that does not establish that the message is
safe.

Outside crisis detection, language coverage is narrower and uneven. The Markdown
scope source now separates phrase packs under `### English` and `### Vietnamese`,
and the selector plus independent safety gate accept an explicit language tag to
load only that section. Omitting the tag combines all authored scope sections
(currently English and Vietnamese) to preserve safety coverage for legacy
callers; providing a tag whose section is absent raises an error rather than
falling back to another language. Vietnamese scope coverage remains partial: only prohibited-request
categories for jailbreak, diagnosis, prediction, identity confirmation, harmful
spirituality, and system extraction have authored phrases. No Vietnamese whitelist or Layer 1 out-of-scope phrase pack is
present, and this does not establish general Vietnamese scope coverage or support
for other languages.

The locale field is not general language detection or end-to-end localization.
Framework detection and much of the remaining routing remain English-oriented.
`dependency-detection.md` and its consumer do not yet select per-language
phrase sections, so their checks are not language-isolated. Crisis phrases
remain a pooled multi-language Python pack without locale identification.
Response-content safety patterns are English phrase/regex checks, not
multilingual semantic validation. These separate surfaces must not be treated as
having Vietnamese parity just because the scope classifier supports an explicit
Vietnamese subset.

Response validation also has different limits by check type. Structural checks
inspect form, such as question count and punctuation, rather than whether
translated content preserves safety meaning. The content-level safety patterns
are deterministic English phrase/regex checks, not multilingual semantic
validation. Repository tests cover these validators and fixtures; they do not
prove every deployed host invokes them before delivery.

### Implementation boundary

The five language packs are combined by `crisis_language_packs.py`. That
module is a direct Python import, not a Markdown loader. `crisis_detector.py`
checks the combined pack and does not identify or return which language matched.

### Related documentation

- [`docs/engineering/knowledge-architecture.md`](knowledge-architecture.md#protected-modules)
  - the authoritative rationale for the protected-module exception
- [`SOULMAP.md`](../../SOULMAP.md), "Non-negotiable safety rules", Rule 1

### Related implementation

- `src/soulmap/runtime/config/safety_en.py`
- `src/soulmap/runtime/config/safety_vi.py`
- `src/soulmap/runtime/config/safety_es.py`
- `src/soulmap/runtime/config/safety_fr.py`
- `src/soulmap/runtime/config/safety_zh.py`
- `src/soulmap/runtime/knowledge/crisis_language_packs.py`
- `src/soulmap/runtime/detectors/crisis_detector.py`
- `src/soulmap/runtime/routing/scope_classifier.py`
- `src/soulmap/runtime/guards/response_safety_contract.py`
- `src/soulmap/runtime/guards/response_contract.py`

---

## Evaluation limitations

### What it is

The SoulMap evaluation tooling has separate deterministic suites for routing,
response contracts, Markdown synchronization, safety regressions, and advisory
response quality. The response-quality evaluator (`uv run soulmap eval-response-quality`)
grades generated/reference text against a deterministic rubric; it does not use
LLM inference or claim to measure the full emotional appropriateness of live
host-generated responses.

### Why it exists

The routing, framework selector, response validators, and response-quality
rubric are evaluated locally without an LLM dependency. The quality rubric
checks explicit, inspectable dimensions such as framework alignment,
advice-pattern avoidance, user ownership, response shape, tone, epistemic framing,
and independence language.

### Why it is intentional

Routing and safety correctness remain deterministic regression concerns.
Response quality is more subjective and the current pattern-based rubric is
necessarily incomplete, so its result is advisory rather than release-blocking.
The quality report is kept separate from deterministic safety enforcement:
a quality pass cannot override a safety failure, and a quality failure alone
is not a safety incident.

The evaluation tooling is a regression aid, not a benchmark of live model
quality. It does not establish that every host-generated answer is emotionally
appropriate or that the fixture set represents every user situation.

### Benefits

- Core routing and safety regressions remain deterministic and independently enforced.
- The advisory quality rubric provides repeatable checks without adding an LLM
  dependency to CI.
- Separate reports make routing, safety, and quality failures easier to diagnose.

### Current eval scope

| Command | Tests | Does not test |
| --- | --- | --- |
| `uv run soulmap eval-responses` | Reference response structure, validator behavior, and wording fixtures | Live host-generated response quality |
| `uv run soulmap eval-response-quality` | Advisory rubric checks over generated/reference fixtures and explicit quality/safety near misses | Full semantic or emotional appropriateness of live responses |
| `uv run soulmap eval-groups` | Framework grouping and routing correctness | Routing edge cases outside defined group fixtures |
| `uv run soulmap eval-markdown-contracts` | Markdown contract sync with runtime | Detection phrase completeness |
| `tests/eval_regression/test_safety_evals.py` | Safety-critical routing scenarios | General response quality |

### Related documentation

- [`docs/engineering/TESTER.md`](TESTER.md) - full testing and evaluation workflow
- [`docs/engineering/safety-enforcement-matrix.md`](safety-enforcement-matrix.md)
  - current enforcement status per `SOULMAP.md` rule

### Related implementation

- `evals/` - eval fixtures and grouping definitions
- `src/soulmap/devtools/` - eval CLI entry points
- `tests/eval_regression/test_safety_evals.py`

---

## Contributor expectations

### What it is

The design of this repository creates specific expectations for contributors
that follow directly from the limitations above. These are not preferences;
they are the operational expression of the architectural boundaries.

### Content changes belong in Markdown

If a change modifies semantic phrases, framework knowledge, qualitative response
guidance, voice, or doctrine, it belongs in `skills/` or `SOULMAP.md`.

If a change modifies executable scoring weights, thresholds, routing priorities,
policy switches, or deterministic response constraints, it belongs in Python.
Do not duplicate those runtime values in Markdown. The language model generates
response text; Python executes, normalizes, routes, validates, and enforces the
knowledge contract.

### Audit before changing the knowledge layer

Before modifying a semantic phrase list or Markdown section consumed by a
detector, run `uv run soulmap audit-knowledge` and inspect the actual parser and consumer.
After source-registry changes, also run `uv run soulmap audit-knowledge-ownership`.
Neither command verifies the complete shipped artifact; use the packaging and
artifact-verification checks for that boundary.

### Crisis detection changes require explicit sign-off

Any change to the crisis language packs (`safety_en.py` and equivalents)
requires a full pass of the safety and crisis evaluation suites before and
after the change, independent verification that every signal variant is
preserved, and explicit sign-off that the change does not reduce coverage.

Any proposal to migrate crisis detection from Python constants to Markdown
loading requires the additional conditions documented in
[`knowledge-architecture.md`](knowledge-architecture.md#protected-modules).
The default answer to that migration is no.

### Routing changes require re-verification of priority order

Any change to `framework_selector.py` must preserve the priority ordering
documented in `SOULMAP.md`'s "Framework selection" table and in
`skills/meta/orchestration.md`. After a routing change, verify that the
"every branch reaches the safety gate" property holds: there must be no
branch that returns without calling `apply_safety_gate`.

### ADRs cannot be reversed without a replacement ADR

A change that conflicts with an existing ADR requires a new ADR that
explicitly supersedes the existing one. The replacement ADR must document the
new context, the alternatives considered, and the reason the previous decision
no longer applies.

### Documentation changes must preserve single-source ownership

When adding to `docs/`, cross-reference authoritative sources rather than
restating their content. If a rule lives in `SOULMAP.md`, link to it. Do not
copy it into a `docs/` file. Duplication creates drift.

### Related documentation

- [`CONTRIBUTING.md`](../../CONTRIBUTING.md)
- [`SOULMAP.md`](../../SOULMAP.md), "Working rules for AI agents" section
- [`docs/engineering/knowledge-architecture.md`](knowledge-architecture.md#knowledge-layer-guidelines)

---

## Non-goals

The following are explicitly outside SoulMap's current scope. They are not
planned for the current release train. Future work may revisit some of them,
but no implementation plan exists for any of them at this time.

| Non-goal | Why it is not a goal |
| --- | --- |
| Semantic safety classification | Adds LLM dependency to safety enforcement; deterministic detection is sufficient for the current scope |
| LLM response quality evaluation in CI | Requires LLM inference and non-deterministic scoring; outside the regression gate purpose of the eval suite |
| Framework combination (two active primary frameworks) | Violates `SOULMAP.md` doctrine; makes routing and testing ambiguous |
| Dynamic language expansion without static phrase review | Crisis detection requires human authorship; automated translation is not a substitute |
| Python-generated response content | Violates the knowledge-first architecture; the language model generates responses, Markdown provides semantic knowledge and guidance, and Python enforces executable contracts |
| Per-language framework routing | Framework selection is language-unaware by design; safety checks have only detector-specific, curated language coverage, not a general multilingual layer |
| Markdown-loaded crisis detection | Protected-module policy; default answer is no pending safety evaluation evidence |

---

## Relationship to existing engineering documentation

This document is the entry point for understanding SoulMap's intentional
boundaries. It is not the authoritative source for any individual boundary's
full implementation detail. For full detail, follow the links in each section:

- For the request pipeline end to end, see
  [`safety-architecture.md`](safety-architecture.md).
- For the knowledge loading layer and protected modules, see
  [`knowledge-architecture.md`](knowledge-architecture.md).
- For the rule-by-rule safety enforcement map, see
  [`safety-enforcement-matrix.md`](safety-enforcement-matrix.md).
- For the repository surface contract, see
  [`repo-contract.md`](repo-contract.md).
- For the crisis detection duplication decision, see
  [`adr/0001-layered-crisis-detection.md`](adr/0001-layered-crisis-detection.md).
- For the CLI and JSON contracts, see [`API.md`](API.md).
- For the baseline doctrine and safety rules, see
  [`SOULMAP.md`](../../SOULMAP.md).
