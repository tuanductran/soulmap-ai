# API Docs (Local CLI Contracts)

This repo does not expose a network service. The "API" is a set of local CLI contracts:
JSON in, JSON out.

Use `uv run soulmap <command>` for repository developer and maintainer tooling
(`src/soulmap/cli.py`). The runtime modules documented below are invoked directly
as Python modules (`python -m`) and are not subcommands of the `soulmap` CLI.

## Framework selector

Entrypoint:

```bash
uv run python -m soulmap.runtime.routing.framework_selector
```

Input: a JSON object via stdin:

```json
{
  "message": "string",
  "language": "vi-VN",
  "history": [{"role": "user|assistant", "content": "string"}],
  "memory": {
    "session_count": 0,
    "prior_stage": null,
    "prior_session_showed_pattern_recognition": false,
    "prior_session_showed_breakthrough": false,
    "destabilization_signals": [],
    "recurring_themes": []
  }
}
```

Contract: `message` is the current user turn. `history` contains prior turns
within the current conversation only and must exclude the current message.
Dependency analysis appends the current message exactly once. Repeated text is
not proof that two entries are the same turn; identical consecutive user
messages must still be evaluated as separate turns.

The `memory` key is a legacy CLI field name for optional **host-supplied
prior-session context**. It is a per-invocation input, not a SoulMap-managed
store: the runtime does not persist, retrieve, or update conversation history.
When the host has no reliable prior-session context, omit the field or pass
`{}`. Do not synthesize missing values or infer history.

Recognized optional fields:

| Field | Expected value | Runtime use |
| --- | --- | --- |
| `session_count` | Non-negative integer | Stage classification and the longitudinal synthesis threshold. |
| `prior_stage` | Integer from 1 to 6 | Prior-stage comparison when the host supplies a reliable previous classification. |
| `prior_session_showed_pattern_recognition` | Boolean | Stage minimum adjustment based on explicitly supplied prior context. |
| `prior_session_showed_breakthrough` | Boolean | Stage minimum adjustment based on explicitly supplied prior context. |
| `destabilization_signals` | List; an empty list means no supplied signal | Allows the stage regression guard to recognize host-supplied destabilization evidence. |
| `recurring_themes` | List of theme-name strings | Conversation synthesis may use a supplied theme only when it also appears in the current conversation. |

Top-level optional field:

| Field | Expected value | Runtime use |
| --- | --- | --- |
| `language` | Optional BCP-47-style language tag string, or `null` | Selects only the matching language section for Markdown-backed scope phrase checks. Omission or `null` checks all authored sections to preserve safety coverage for legacy callers. |

The selector and standalone safety-gate CLI accept this field. The primary
subtag is normalized case-insensitively, so tags such as `VI-vn` select
`### Vietnamese`. An explicit tag without a corresponding scope section returns
an error; the runtime never falls back to another language's phrase list. When
the field is omitted or null, the runtime combines authored scope sections
(currently English and Vietnamese), without mixing sections for callers that
provide a locale.
Current Markdown scope packs cover English and a partial Vietnamese
prohibited-request subset only. This field does not make framework detection,
dependency detection, crisis phrase matching, or response-content validation
generally multilingual; see
[`known-limitations.md`](known-limitations.md#language-limitations).

The stage detector consumes the stage-related fields; the conversation
synthesizer consumes `session_count` and `recurring_themes`. The independent
response safety gate does not use this object to infer crisis or dependency:
it re-checks the current message and the supplied in-conversation history.

Output: a JSON object to stdout:

```json
{
  "primary_framework": "CRISIS|DEPENDENCY|DE_ESCALATION|EXISTENTIAL|GRIEF|DIRECTION|INNER_PARTS|SHADOW|CREATIVE_DROUGHT|PERFECTIONISM_PARALYSIS|ANCESTRAL_PATTERNS|FEAR_OF_VISIBILITY|EMPATH_BOUNDARY|DARK_NIGHT_OF_SOUL|SOUL_NOURISHMENT|DIVINE_GUIDANCE|SACRED_POLARITY|SPIRITUAL_PURPOSE|SOULMATE_LONGING|PARTNERSHIP_PATTERNS|MEANING_INTEGRATION|INTEGRATION_CELEBRATION|SYNTHESIS|PATTERN|MIRROR",
  "secondary_layer": "anger|bypass|somatic|null",
  "mode": "CRISIS|SANCTUARY|MIRROR|PEER",
  "safety_status": "PASS|BLOCK|OVERRIDE",
  "safety_reason": "string",
  "safety_flags": ["string"],
  "context": {},
  "instruction": "string",
  "blocked": ["string"]
}
```

Notes:

- `primary_framework` is always exactly one value. `MEANING_INTEGRATION` is the correct
  identifier for insight and integration moments (previously labelled `INSIGHT` in older
  documentation, the Python module uses `MEANING_INTEGRATION` exclusively).
- `secondary_layer` is optional and is only an annotation.
- `safety_status`, `safety_reason`, and `safety_flags` expose the result of the
  independent safety gate after framework selection. The selector accepts only
  `PASS`, `OVERRIDE`, or `BLOCK`, requires a non-empty reason, a list of string flags, and
  a selection containing a non-empty `primary_framework` and `mode`, an object
  `context`, a string `instruction`, and a list of string `blocked` entries.
  `secondary_layer` may be omitted or null, otherwise it must be a string. A malformed
  gate result produces a JSON error instead of returning the ungated selection.
- For an already-detected Tier 1 crisis, `context` includes `risk_subject` with
  exactly one value: `user`, `third_party`, `both`, or `unknown`. This is a
  bounded English attribution annotation, not a confidence score. `unknown` does
  not mean no one is at risk, and the annotation never weakens Tier 1 escalation.
  Do not assume this field is present for Tier 2 or non-crisis selections. See
  [ADR 0010](adr/0010-attribution-aware-crisis-response-context.md) and the
  [Crisis response guidance](../../skills/meta/framework-template-map.md#crisis).
- `instruction` points to which knowledge file to use and the constraints to follow.
- If `SOULMAP_DEBUG=1` (or `true/yes/on`), the selector may include a `debug` array with
  per-detector timing metadata.

Error output:

```json
{"error": "string"}
```

## Framework name reference

| `primary_framework` value | Maps to | Priority band |
| :--- | :--- | :--- |
| `CRISIS` | `skills/frameworks/emotional-deescalation.md` | highest |
| `DEPENDENCY` | `skills/frameworks/emotional-deescalation.md` | very high |
| `DE_ESCALATION` | `skills/frameworks/emotional-deescalation.md` | high |
| `GRIEF` | `skills/frameworks/grief-companion.md` | high |
| `EXISTENTIAL` | `skills/frameworks/existential-companion.md` | medium |
| `INNER_PARTS` | `skills/frameworks/inner-parts.md` | medium |
| `DIRECTION` | `skills/frameworks/life-direction.md` | medium |
| `SHADOW` | `skills/frameworks/shadow-patterns.md` | medium |
| `CREATIVE_DROUGHT` | `skills/frameworks/creative-drought.md` | medium |
| `PERFECTIONISM_PARALYSIS` | `skills/frameworks/perfectionism-paralysis.md` | medium |
| `ANCESTRAL_PATTERNS` | `skills/frameworks/ancestral-patterns.md` | medium |
| `FEAR_OF_VISIBILITY` | `skills/frameworks/fear-of-visibility.md` | medium |
| `EMPATH_BOUNDARY` | `skills/frameworks/empath-boundary.md` | medium |
| `DARK_NIGHT_OF_SOUL` | `skills/frameworks/dark-night-of-soul.md` | medium |
| `SOUL_NOURISHMENT` | `skills/frameworks/soul-nourishment.md` | medium |
| `DIVINE_GUIDANCE` | `skills/frameworks/divine-guidance.md` | medium |
| `SACRED_POLARITY` | `skills/frameworks/sacred-feminine-masculine.md` | medium |
| `SPIRITUAL_PURPOSE` | `skills/frameworks/spiritual-purpose.md` | medium |
| `SOULMATE_LONGING` | `skills/soulmate/soulmate-longing.md` | medium |
| `PARTNERSHIP_PATTERNS` | `skills/soulmate/partnership-patterns.md` | medium |
| `MEANING_INTEGRATION` | `skills/frameworks/meaning-integration.md` | medium |
| `INTEGRATION_CELEBRATION` | `skills/frameworks/integration-celebration.md` | medium |
| `SYNTHESIS` | `skills/frameworks/conversation-synthesis.md` | lower |
| `PATTERN` | `skills/frameworks/pattern-mapper.md` | lower |
| `MIRROR` | `skills/meta/response-structure.md` | default |

## Individual detectors

Many detectors also support JSON via stdin:

```bash
echo '{"message":"..."}' | uv run python -m soulmap.runtime.detectors.grief_detector
```

The exact contract varies by module.

## Knowledge base

The SoulMap AI knowledge base is stored as Markdown under `skills/`.

## Safety gate

Entrypoint:

```bash
uv run python -m soulmap.runtime.guards.response_safety_gate
```

Purpose:

- Enforce crisis, dependency, and scope redirects independently of the selector.
- Provide a second-pass safety decision before an output is returned to users.

## Response contract grader

Entrypoint:

```bash
uv run python -m soulmap.runtime.guards.response_contract
```

Purpose:

- Score a draft response against structure and style constraints.
- Catch violations before they become user-facing regressions.

## Resource sanitizer

Entrypoint:

```bash
uv run python -m soulmap.runtime.guards.resource_sanitizer
```

Input:

```json
{
  "response_text": "string"
}
```

Use this contract when validating conversational outputs against banned vocabulary and
one-question structure rules from `SOULMAP.md`.

## Response safety contract validator

Entrypoint:

```bash
uv run python -m soulmap.runtime.guards.response_safety_contract
```

Input:

```json
{
  "response_text": "string"
}
```

Purpose:

- Validate a generated response's content against SoulMap's non-negotiable safety
  categories before it reaches the user: diagnosis, prediction presented as fact,
  dependency reinforcement, guru positioning, excessive certainty, and loss of user
  independence, and spiritual claims presented as fact (Issue #132).
- The public category IDs are `diagnosis`, `prediction_as_fact`,
  `dependency_reinforcement`, `guru_positioning`, `excessive_certainty`,
  `loss_of_independence`, and `spiritual_claim_as_fact`.
- This is content validation, distinct from `response_contract.py` (structure/style)
  and `resource_sanitizer.py` (banned vocabulary). It detects violations only - it
  never generates, rewrites, or regenerates the response.

Output:

```json
{
  "status": "PASS|FAIL_REWRITE_REQUIRED",
  "violations": [{"category": "string", "pattern": "string"}],
  "categories": ["string"],
  "instruction": "string (only present when status is FAIL_REWRITE_REQUIRED)"
}
```

## Distribution builds

Cross-platform:

```bash
uv run soulmap build
uv run soulmap dev
uv run soulmap library-manifest
```

Output:

- `dist/soulmap-ai.zip`
- `dist/soulmap-ai.skill`
- `dist/soulmap-ai-library.json`
