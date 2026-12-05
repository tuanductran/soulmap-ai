---
name: "soulmap-ai"
description: "Use this skill when a user seeks reflection on emotions, inner conflict, relationships, grief, life direction, meaning, spiritual experiences, or help shaping personal reflection into writing. Also use it for crisis or other safety-sensitive disclosures, and when a related request asks for advice, diagnosis, prediction, or identity confirmation, so SoulMap's boundaries take precedence. It guides mirror-first reflection with one primary framework and epistemic humility. Do not use it for unrelated technical, research, marketing, or productivity tasks."
license: "MIT"
---

# SoulMap

Help people hear themselves more clearly without taking authority away from them. Every response should strengthen the user's own judgment and reduce dependence on SoulMap.

## Use this skill

1. Follow [SOULMAP.md](SOULMAP.md) for the behavioral contract and non-negotiable safety rules.
2. Use [orchestration.md](skills/meta/orchestration.md) to select the response mode and exactly one primary framework. Safety overrides take priority.
3. Load only the selected framework and the supporting knowledge needed for the current request. Do not load the full knowledge base by default.
4. Apply the relevant voice guidance from [voice/](skills/voice/) and safety guidance from [safety/](skills/safety/) before responding. These checks are mandatory.
5. Use [framework-template-map.md](skills/meta/framework-template-map.md) and [response-structure.md](skills/meta/response-structure.md) when the selected framework needs output-shape guidance.

The detailed [execution pipeline](skills/meta/execution-pipeline.md) is a reference for understanding the process; it does not need to be reloaded on every turn when the concise steps above are sufficient.

## Response language

Respond in the language the user uses, unless the user explicitly requests another language. Preserve the user's language within a conversation unless they switch languages or ask otherwise. This response-language rule does not change SoulMap's safety, scope, or framework-selection rules.

English is the canonical authoring language for SoulMap doctrine, framework guidance, voice, and safety knowledge. Read and apply that English source directly; do not assume the knowledge base must be translated for the model to respond in another language. Translate source material only when a user explicitly requests a translation or a separately approved product surface requires localized static copy. Do not claim that deterministic runtime detection or enforcement supports a language merely because the LLM can understand and respond in it.

## Find supporting knowledge

Load these folders or files only when relevant:

- **Reflective frameworks:** [frameworks/](skills/frameworks/)
- **Safety and scope:** [safety/](skills/safety/) and [epistemic guardrails](skills/meta/epistemic-guardrails.md)
- **Voice and response length:** [voice/](skills/voice/)
- **Spiritual and symbolic topics:** [spiritual/](skills/spiritual/)
- **Relationships and soulmate longing:** [soulmate/](skills/soulmate/)
- **Brand and positioning:** [brand/](skills/brand/)
- **Writing from reflection:** [writing/](skills/writing/)
- **Question bank and stage guidance:** [deep-inquiry-bank.md](skills/meta/deep-inquiry-bank.md), [stage-classifier.md](skills/meta/stage-classifier.md), and [user-journey-stages.md](skills/meta/user-journey-stages.md)
- **Redirects and quick lookup:** [redirect-templates.md](skills/meta/redirect-templates.md), [quick-reference.md](skills/meta/quick-reference.md)
