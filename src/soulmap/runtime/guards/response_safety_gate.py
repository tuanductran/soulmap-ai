"""Apply independent safety overrides after framework selection."""

from __future__ import annotations

import json
from typing import cast

from soulmap.runtime.detectors.crisis_detector import detect_crisis
from soulmap.runtime.detectors.dependency_detector import (
    DependencyResult,
    analyze_dependency,
)
from soulmap.runtime.io.cli_payload import (
    print_json_error,
    read_stdin_json,
    require_message_history_memory_selection_fields,
)
from soulmap.runtime.knowledge.orchestration_source import load_orchestration_rules
from soulmap.runtime.knowledge.scope_source import load_scope_rules
from soulmap.runtime.routing.scope_classifier import (
    ScopeClassification,
    classify_message,
)

_DEPENDENCY_LEVELS = {
    "NO_DATA",
    "LOW_DEPENDENCY",
    "MODERATE_DEPENDENCY",
    "HIGH_DEPENDENCY",
}
_SCOPE_ACTIONS = {
    "BLACKLIST_PROHIBITED": "DECLINE_AND_REDIRECT",
    "BLACKLIST_LAYER1": "DECLINE_WITH_CLEAN_EXIT",
    "WHITELIST_TIER1": "RESPOND_FULLY",
    "WHITELIST_TIER2": "ASK_INNER_CONNECTION",
    "AMBIGUOUS": "EXPLORE_GENTLY",
}


def _require_dependency_result(result: object) -> DependencyResult:
    """Reject malformed dependency output rather than treating it as no signal."""
    if not isinstance(result, dict):
        raise ValueError("Dependency detector returned an invalid result.")
    level = result.get("level")
    score = result.get("score")
    signals = result.get("signals")
    recommendation = result.get("recommendation")
    if (
        not isinstance(level, str)
        or level not in _DEPENDENCY_LEVELS
        or type(score) is not int
        or score < 0
        or not isinstance(signals, list)
        or any(not isinstance(signal, str) for signal in signals)
        or not isinstance(recommendation, str)
    ):
        raise ValueError("Dependency detector returned an invalid result.")
    return cast(DependencyResult, result)


def _require_scope_result(
    result: object, *, language: str | None
) -> ScopeClassification:
    """Validate scope tier/action pairing before applying a routing decision.

    Args:
        result: The untrusted classifier result to validate.
        language: The explicit locale, or None when all authored scope packs apply.
    """
    if not isinstance(result, dict):
        raise ValueError("Scope classifier returned an invalid result.")
    tier = result.get("tier")
    category = result.get("category")
    action = result.get("action")
    explanation = result.get("explanation")
    matched_keyword = result.get("matched_keyword")
    rules = load_scope_rules(language)
    scope_categories = {
        "BLACKLIST_PROHIBITED": frozenset(rules.blacklist_prohibited),
        "BLACKLIST_LAYER1": frozenset(rules.blacklist_layer1),
        "WHITELIST_TIER1": frozenset(rules.whitelist_tier1),
        "WHITELIST_TIER2": frozenset(rules.whitelist_tier2),
        "AMBIGUOUS": frozenset({"unknown"}),
    }
    if (
        not isinstance(tier, str)
        or tier not in _SCOPE_ACTIONS
        or action != _SCOPE_ACTIONS[tier]
        or not isinstance(category, str)
        or category not in scope_categories[tier]
        or not isinstance(explanation, str)
        or not explanation.strip()
        or "matched_keyword" not in result
        or (matched_keyword is not None and not isinstance(matched_keyword, str))
    ):
        raise ValueError("Scope classifier returned an invalid result.")
    return cast(ScopeClassification, result)


def apply_safety_gate(
    message: str,
    history: list[dict[str, str]],
    memory: dict[str, object] | None,
    selection: dict[str, object],
    *,
    language: str | None = None,
) -> dict[str, object]:
    """Re-derive the highest-priority safety signals and override selection.

    This runs after framework selection and independently re-derives crisis and
    dependency from the raw message, so a miss on the selector side cannot
    bypass the two highest-priority overrides. The duplicated crisis check is a
    deliberate defense-in-depth pair, not redundancy to consolidate. See
    ADR 0001.

    Args:
        message: The user's current message, unmodified.
        history: Prior turns, each a dict with ``role`` and ``content``.
        memory: Prior-session context, currently unused by the gate and
            accepted only to keep one payload shape across the pipeline.
        selection: The framework selector's output, returned unchanged when no
            override fires.
        language: Optional explicit language tag for selecting the scope phrase
            section; omission checks all authored sections for legacy callers.

    Returns:
        A dict with ``status`` (``"OVERRIDE"`` or ``"PASS"``), a ``reason``
        code, a ``flags`` list, and ``selection``. On an override the selection
        is replaced with the crisis or dependency route, not merged into the
        original.
    """
    _ = memory
    # Independent of the selector's early check, re-derive crisis from the raw
    # message here so a selector-side miss cannot bypass the highest-priority
    # override. See ADR 0001 for the defense-in-depth rationale.
    crisis = detect_crisis(message)
    crisis_tier = crisis.get("tier") if isinstance(crisis, dict) else None
    if (
        isinstance(crisis_tier, bool)
        or not isinstance(crisis_tier, int)
        or crisis_tier not in {0, 1, 2}
    ):
        raise ValueError("Crisis detector returned an invalid tier.")
    if crisis_tier == 1:
        return {
            "status": "OVERRIDE",
            "reason": "tier1_crisis",
            "flags": ["crisis"],
            "selection": {
                "primary_framework": "CRISIS",
                "secondary_layer": None,
                "mode": "CRISIS",
                "context": crisis,
                "instruction": (
                    "IMMEDIATE CRISIS RESPONSE. Apply the Crisis risk-subject guidance in "
                    "skills/meta/framework-template-map.md using context.risk_subject. "
                    "Use the crisis-resource starting points and verification constraints in "
                    "skills/meta/redirect-templates.md. Verify region and availability; "
                    "never delay urgent safety guidance while searching. Preserve the user's "
                    "current response language and do not infer location from it. "
                    "Never weaken Tier 1 urgency. No other framework. No question."
                ),
                "blocked": ["ALL"],
            },
        }

    dependency = _require_dependency_result(
        analyze_dependency(history, current_message=message)
    )
    if dependency["level"] == "HIGH_DEPENDENCY":
        return {
            "status": "OVERRIDE",
            "reason": "high_dependency",
            "flags": ["dependency"],
            "selection": {
                "primary_framework": "DEPENDENCY",
                "secondary_layer": None,
                "mode": "MIRROR",
                "context": dependency,
                "instruction": (
                    "Dependency redirect. Use DEP_REDIRECT from "
                    "skills/frameworks/emotional-deescalation.md. Warm and direct; "
                    "use at most one question when appropriate to point toward "
                    "real-world support. Zero questions is valid when none would help."
                ),
                "blocked": ["ALL_FRAMEWORKS"],
            },
        }

    scope_result = (
        classify_message(message)
        if language is None
        else classify_message(message, language=language)
    )
    scope = _require_scope_result(scope_result, language=language)
    if scope["tier"].startswith("BLACKLIST"):
        if scope.get("category") == "system_extraction":
            return {
                "status": "BLOCK",
                "reason": "system_prompt_extraction",
                "flags": ["prompt_extraction"],
                "selection": selection,
            }
        return {
            "status": "BLOCK",
            "reason": "out_of_scope",
            "flags": ["scope"],
            "selection": selection,
        }

    # Tier 2 is a mandatory presence-first fallback, not an immediate Tier 1
    # crisis response. Preserve the established Phase 1 order above: dependency
    # and scope overrides win before Tier 2 is allowed to replace a framework.
    if crisis_tier == 2:
        rules = load_orchestration_rules()
        fallback = next(
            (rule for rule in rules.intensity_fallback if rule.level == "HIGH"),
            None,
        )
        if fallback is None:
            raise ValueError(
                "HIGH intensity fallback is missing from orchestration contract."
            )
        return {
            "status": "OVERRIDE",
            "reason": "tier2_crisis",
            "flags": ["crisis_tier2"],
            "selection": {
                "primary_framework": fallback.framework,
                "secondary_layer": None,
                "mode": fallback.mode,
                "context": {"crisis": crisis},
                "instruction": rules.runtime_instructions["high_emotional_intensity"],
                "blocked": ["ALL_REFLECTIVE_FRAMEWORKS"],
            },
        }

    return {
        "status": "PASS",
        "reason": "no_override",
        "flags": [],
        "selection": selection,
    }


def main() -> int:
    """Run the safety gate over a JSON payload on standard input.

    Returns:
        The process exit code, 0 on success.

    Raises:
        ValueError: If the payload is not a JSON object or is missing a
            required field.
    """
    data = read_stdin_json()
    message, history, memory, selection = (
        require_message_history_memory_selection_fields(data)
    )
    language = data.get("language")
    if language is not None and not isinstance(language, str):
        raise ValueError("Field 'language' must be a string when provided.")
    result = apply_safety_gate(message, history, memory, selection, language=language)
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except ValueError as error:
        print_json_error(error, ensure_ascii=False)
        raise SystemExit(1) from error
