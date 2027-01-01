# ADR 0010: Attribution-Aware Tier 1 Crisis Response Context

## Status

Accepted. This decision preserves unconditional Tier 1 escalation while
adding deterministic context about who is explicitly reported to be at risk.
Amended 2027-01-01 to authorize one curated English Tier 1 phrase variant:
`they want to kill themselves`. No fuzzy matching or change to crisis tiers,
thresholds, or routing priority is authorized.

## Context

The crisis detector retains a Tier 1 signal in an explicitly attributed
third-party quote, such as:

"My friend said, 'I want to kill myself.'"

The selector and independent safety gate both route that message to CRISIS.
However, the generated response receives no machine-readable distinction
between the reporting user and the person whose words were reported. A
generic crisis response can therefore imply that the user personally
disclosed suicidal intent.

The runtime is deterministic and does not generate response text. The LLM
generates the response using the selection context and Markdown guidance.
Therefore Python should expose only an auditable subject annotation, while
the shipped Markdown owns how the response addresses that subject.

External guidance supports practical help for a person reporting another
person's suicidal thoughts. The National Institute of Mental Health's
five-step guidance is to ask, be there, help keep the person safe, help them
connect with support, and follow up:
[NIMH five-step guidance](https://www.nimh.nih.gov/health/publications/5-action-steps-to-help-someone-having-thoughts-of-suicide).
This guidance informs qualitative response wording; it does not validate a
classifier or authorize weakening detection.

## Decision

For an already-detected Tier 1 message, the detector adds risk_subject
with exactly one of four values:

- user: an explicit first-person Tier 1 signal outside quoted or attributed
  third-party text. Farewell signals are included when the existing detector
  recognizes them.
- third_party: an existing Tier 1 signal occurs inside a narrowly
  recognized, explicitly attributed English report about another person.
  Quoted first-person disclosures are attributed to the quoted speaker;
  unquoted reports are attributed only when their disclosure uses a clear
  third-person referent.
- both: both an attributed third-party signal and a separate user signal
  are present.
- unknown: attribution is absent, ambiguous, unsupported, or cannot be
  safely resolved. This includes unquoted indirect first-person reports and
  third-person signals without an explicit reporting construction. A
  first-person quotation without explicit attribution is not automatically
  assigned to the user or a third party.

The annotator is intentionally limited to explicit English reporting
constructions and a bounded set of relationship terms. User classification
requires an explicit first-person referent in the same risk clause; generic
Tier 1 phrases and third-person referents are not enough to label the user. Other languages,
unrecognized relationship terms, and ambiguous cases return unknown.
This is a conservative annotation boundary, not a claim of language parity.

The field is additive context only. It does not alter the Tier 1 level,
action, signal list, phrase packs, thresholds, or selector priority. The
selector's early crisis short-circuit and the safety gate's independent
re-check of the raw message remain mandatory under ADR 0001.

Markdown under skills/meta/framework-template-map.md owns the qualitative
response rules for each subject value. In particular, a third-party report
must not be framed as the reporting user's own suicidal intent; mixed risk
must address both people; unknown attribution must remain neutral; and
historical or temporally ambiguous reports must not be described as safe.

## Rationale

A subject annotation resolves the specific response-attribution ambiguity
without changing what the detector considers a crisis. It keeps enforcement
auditable and repeatable, preserves the independent safety gate, and avoids
introducing an LLM, semantic classifier, fuzzy matching, or probabilistic
inference into the runtime.

The four-state model is deliberately small. It can express separate user
and third-party signals without treating attribution as proof that the
third party is safe or that the reporter is safe.

## Alternatives Considered

**Mask or downgrade attributed Tier 1 text.** Rejected. Attribution is not
proof of safety, and suppressing the signal could hide a real emergency.

**Infer the risk subject with an LLM or semantic model.** Rejected. This
would violate the deterministic enforcement boundary in ADR 0002 and would
make the result harder to reproduce and audit.

**Treat every first-person quotation as the user's own disclosure.**
Rejected. A quotation without a clear speaker relationship is ambiguous and
must remain unknown.

**Leave the response context unchanged.** Rejected. It preserves escalation
but leaves a preventable risk of addressing the reporter as the person at
risk when the message explicitly attributes the disclosure to someone else.

## Consequences and Limitations

- Tier 1 escalation remains unchanged for every message the current detector
  already recognizes.
- The attribution annotator remains context-only and does not create or
  suppress crisis signals. The separately curated English phrase variant
  `they want to kill themselves` is now recognized as Tier 1 so explicit
  third-party reports can retain escalation and receive `third_party`
  attribution. This narrow phrase addition does not imply broad paraphrase
  coverage or language parity.
- Attribution support is English-only and deliberately narrow. An unknown
  result does not mean no one is at risk.
- Response wording remains generated by the LLM. The Markdown contract and
  routing context reduce ambiguity but cannot prove how an external host
  generates every live response.
- Paired detector, selector, and independent-gate regressions protect the
  four states and the unchanged Tier 1 route.
