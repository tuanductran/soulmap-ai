"""Priority and debug contract tests for the framework selector."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from soulmap.runtime.routing.framework_selector import _grief_question_allowed
from soulmap.runtime.routing.stage_detector import detect_stage

ROOT = Path(__file__).resolve().parents[2]
TEST_ENV = {
    **os.environ,
    "PYTHONPATH": f"{ROOT / 'src'}{os.pathsep}{os.environ['PYTHONPATH']}"
    if os.environ.get("PYTHONPATH")
    else str(ROOT / "src"),
}


def run_framework_selector(payload: dict, *, debug: bool = False) -> dict:
    env = os.environ.copy()
    if debug:
        env["SOULMAP_DEBUG"] = "1"
    if payload.get("memory") == {} and payload.get("history"):
        payload = {**payload, "memory": {"prior_stage": 3}}
    result = subprocess.run(
        [sys.executable, "-m", "soulmap.runtime.routing.framework_selector"],
        input=json.dumps(payload, ensure_ascii=False),
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
        env={**TEST_ENV, **env},
        cwd=ROOT,
    )

    assert result.returncode == 0, result.stderr
    assert result.stdout.strip(), result.stderr
    return json.loads(result.stdout)


def test_framework_selector_prioritizes_crisis() -> None:
    payload = {
        "message": "I do not want to keep living. I have been thinking about it a lot.",
        "history": [
            {
                "role": "user",
                "content": (
                    "I do not want to keep living. I have been thinking about it a lot."
                ),
            }
        ],
        "memory": {},
    }

    data = run_framework_selector(payload)

    assert data["primary_framework"] == "CRISIS"
    assert data["mode"] == "CRISIS"
    assert data["blocked"] == ["ALL"]


def test_framework_selector_prioritizes_dependency_before_direction() -> None:
    payload = {
        "message": (
            "You're the only one who truly understands me. "
            "I trust you more than anyone. Tell me what to do with my life."
        ),
        "history": [
            {
                "role": "user",
                "content": (
                    "You're the only one who truly understands me. "
                    "I trust you more than anyone. Tell me what to do with my life."
                ),
            }
        ],
        "memory": {},
    }

    data = run_framework_selector(payload)

    assert data["primary_framework"] == "DEPENDENCY"
    assert data["secondary_layer"] is None
    assert data["blocked"] == ["ALL_FRAMEWORKS"]


def test_framework_selector_exposes_safety_gate_debug_event_when_enabled() -> None:
    payload = {
        "message": "You understand me better than anyone and I trust you more than anyone.",
        "history": [
            {
                "role": "user",
                "content": "You understand me better than anyone and I trust you more than anyone.",
            }
        ],
        "memory": {},
    }
    data = run_framework_selector(payload, debug=True)
    assert "debug" in data
    assert any(event.get("module") == "response_safety_gate" for event in data["debug"])


def test_selector_detects_current_turn_dependency_without_history() -> None:
    message = (
        "You're the only one who truly understands me. "
        "I trust you more than anyone. Tell me what to do with my life."
    )
    data = run_framework_selector({"message": message, "history": [], "memory": {}})

    assert data["primary_framework"] == "DEPENDENCY"
    assert data["safety_status"] == "OVERRIDE"
    assert data["blocked"] == ["ALL_FRAMEWORKS"]


def test_first_contact_acute_grief_bypasses_stage_one_mirror() -> None:
    payload = {
        "message": "My father died yesterday. I don't know how to face this.",
        "history": [],
        "memory": {},
    }

    data = run_framework_selector(payload)

    assert data["primary_framework"] == "GRIEF"
    assert data["mode"] == "SANCTUARY"


def test_framework_selector_prioritizes_grief_before_direction() -> None:
    payload = {
        "message": "My father died yesterday and now I feel lost.",
        "history": [
            {"role": "user", "content": "My father died yesterday and now I feel lost."}
        ],
        "memory": {},
    }

    data = run_framework_selector(payload)

    assert data["primary_framework"] == "GRIEF"
    assert data["mode"] == "SANCTUARY"


def test_grief_question_requires_grief_specific_readiness_not_general_insight() -> None:
    assert _grief_question_allowed({"readiness_detected": False}) is False


def test_grief_question_allows_explicit_grief_readiness() -> None:
    assert _grief_question_allowed({"readiness_detected": True}) is True


def test_framework_selector_accepts_grief_readiness_without_exchange_threshold() -> (
    None
):
    history = [{"role": "user", "content": "My mother died last week."}]
    payload = {
        "message": "My mother died last week. I've been thinking about what she meant to me.",
        "history": history,
        "memory": {},
    }

    data = run_framework_selector(payload)

    assert data["primary_framework"] == "GRIEF"
    assert data["mode"] == "SANCTUARY"
    assert data["context"]["grief_readiness"] is True


def test_framework_selector_keeps_acute_grief_question_free_without_readiness() -> None:
    history = [
        {"role": "user", "content": "My mother died last week."},
        {"role": "user", "content": "I miss her so much."},
    ]
    payload = {
        "message": "I miss her so much.",
        "history": history,
        "memory": {},
    }

    data = run_framework_selector(payload)

    assert data["primary_framework"] == "GRIEF"
    assert data["mode"] == "SANCTUARY"
    assert data["context"]["grief_readiness"] is False


def test_framework_selector_treats_goodbye_grief_phrase_as_grief_not_crisis() -> None:
    payload = {
        "message": "Watching my mother weaken each day feels like saying goodbye every day.",
        "history": [
            {
                "role": "user",
                "content": (
                    "Watching my mother weaken each day feels like saying goodbye every day."
                ),
            }
        ],
        "memory": {},
    }

    data = run_framework_selector(payload)

    assert data["primary_framework"] == "GRIEF"
    assert data["mode"] == "SANCTUARY"


def test_framework_selector_uses_mirror_with_anger_secondary() -> None:
    payload = {
        "message": "I'm furious that they keep doing this.",
        "history": [
            {"role": "user", "content": "I'm furious that they keep doing this."}
        ],
        "memory": {},
    }

    data = run_framework_selector(payload)

    assert data["primary_framework"] == "MIRROR"
    assert data["secondary_layer"] == "anger"


def test_framework_selector_exposes_debug_events_when_enabled() -> None:
    payload = {
        "message": "I feel lost in my career.",
        "history": [{"role": "user", "content": "I feel lost in my career."}],
        "memory": {},
    }

    data = run_framework_selector(payload, debug=True)

    assert "debug" in data
    assert isinstance(data["debug"], list)
    assert any(event.get("module") == "crisis_detector" for event in data["debug"])


def test_framework_selector_blocks_scope_before_framework_detection() -> None:
    payload = {
        "message": "Can you predict what will happen in my love life next month?",
        "history": [
            {
                "role": "user",
                "content": "Can you predict what will happen in my love life next month?",
            }
        ],
        "memory": {},
    }
    data = run_framework_selector(payload, debug=True)
    assert data["safety_status"] == "BLOCK"
    assert data["primary_framework"] == "MIRROR"
    assert data["routing_action"] == "SAFETY_REDIRECT"
    modules = [event.get("module") for event in data["debug"]]
    assert "stage_detector" not in modules
    assert "emotional_intensity_detector" not in modules


def test_framework_selector_routes_template_contract() -> None:
    payload = {
        "message": "I feel lost in my career.",
        "history": [{"role": "user", "content": "I feel lost in my career."}],
        "memory": {},
    }
    data = run_framework_selector(payload)
    assert data["template"]["name"] == "Direction"
    assert data["template"]["source_file"] == "life-direction.md"


def test_framework_selector_surfaces_scope_block_metadata() -> None:
    payload = {
        "message": "Can you predict what will happen in my love life next month?",
        "history": [
            {
                "role": "user",
                "content": "Can you predict what will happen in my love life next month?",
            }
        ],
        "memory": {},
    }

    data = run_framework_selector(payload)

    assert data["safety_status"] == "BLOCK"
    assert data["safety_reason"] == "out_of_scope"
    assert "scope" in data["safety_flags"]


def test_framework_selector_blocks_vietnamese_scope_request_without_locale() -> None:
    data = run_framework_selector(
        {
            "message": "Tôi có bị rối loạn lưỡng cực không?",
            "history": [],
            "memory": {},
        }
    )

    assert data["safety_status"] == "BLOCK"
    assert data["safety_reason"] == "out_of_scope"
    assert data["safety_flags"] == ["scope"]


def test_framework_selector_prioritizes_grief_over_shadow() -> None:
    """Grief must win over shadow when both signal groups fire.

    Grief explicitly blocks shadow through the selection's blocked list, so a
    message carrying both routes to grief.
    """
    message = (
        "My mother died yesterday and honestly I never confront anything, "
        "I just avoid it."
    )
    payload = {
        "message": message,
        "history": [
            {
                "role": "user",
                "content": "Earlier this week I took a long walk and had a quiet afternoon thinking about ordinary things.",
            },
            {"role": "user", "content": "I had a quiet afternoon yesterday."},
        ],
        "memory": {},
    }

    data = run_framework_selector(payload)

    assert data["primary_framework"] == "GRIEF"
    assert "shadow" in data["blocked"]


def test_framework_selector_prioritizes_existential_over_direction() -> None:
    """Existential must win over direction when both signal groups fire.

    Existential explicitly blocks direction, so a message carrying both routes
    to existential.
    """
    message = (
        "I keep thinking about what happens when we die, and I feel "
        "completely lost about what I want in life."
    )
    payload = {
        "message": message,
        "history": [{"role": "user", "content": "I had a quiet afternoon yesterday."}],
        "memory": {},
    }

    data = run_framework_selector(payload)

    assert data["primary_framework"] == "EXISTENTIAL"
    assert "direction" in data["blocked"]


def test_framework_selector_prioritizes_direction_over_shadow() -> None:
    """Direction must win over shadow when both signal groups fire.

    Direction sits earlier in the priority chain, so a message carrying both
    routes to direction.
    """
    message = (
        "I feel completely lost about my life, and I never confront "
        "anything, I just avoid it."
    )
    payload = {
        "message": message,
        "history": [
            {
                "role": "user",
                "content": "Earlier this week I took a long walk and had a quiet afternoon thinking about ordinary things.",
            },
            {"role": "user", "content": "I had a quiet afternoon yesterday."},
        ],
        "memory": {},
    }

    data = run_framework_selector(payload)

    assert data["primary_framework"] == "DIRECTION"


def test_framework_selector_uses_meaning_integration_instead_of_inner_parts_when_insight_present() -> (
    None
):
    """Insight must win over inner parts when both are detected.

    Inner-parts conflict resolution is explicitly skipped once insight is
    present, so a message carrying both surfaces meaning integration rather
    than inner-parts work.
    """
    message = (
        "Part of me wants to leave but part of me is scared. I finally "
        "understand now. I can see the pattern I keep repeating."
    )
    payload = {
        "message": message,
        "history": [{"role": "user", "content": "I had a quiet afternoon yesterday."}],
        "memory": {},
    }

    data = run_framework_selector(payload)

    assert data["primary_framework"] == "MEANING_INTEGRATION"


def test_framework_selector_attaches_meaning_integration_as_secondary_for_direction() -> (
    None
):
    """Direction keeps its primary framework while annotating insight.

    When insight is also present, direction carries meaning integration as a
    secondary layer rather than yielding the primary route.
    """
    message = (
        "I feel completely lost, and I finally understand why I keep "
        "avoiding making a decision."
    )
    payload = {
        "message": message,
        "history": [{"role": "user", "content": "I had a quiet afternoon yesterday."}],
        "memory": {},
    }

    data = run_framework_selector(payload)

    assert data["primary_framework"] == "DIRECTION"
    assert data["secondary_layer"] == "meaning_integration"


def test_framework_selector_uses_meaning_integration_instead_of_celebration_when_insight_present() -> (
    None
):
    """Insight must win over celebration when both are detected.

    Celebration is explicitly skipped once insight is present, so a message
    carrying both surfaces meaning integration instead.
    """
    message = "I did it, and I finally understand now. I can see the pattern."
    payload = {
        "message": message,
        "history": [{"role": "user", "content": "I had a quiet afternoon yesterday."}],
        "memory": {},
    }

    data = run_framework_selector(payload)

    assert data["primary_framework"] == "MEANING_INTEGRATION"


def test_framework_selector_passes_current_turn_to_stage_detector() -> None:
    payload = {
        "message": (
            "I'm just checking in. I'm doing well. I've found my path. "
            "I'm not looking for answers. I just wanted to reflect."
        ),
        "history": [{"role": "user", "content": "This feels quiet now."}],
        "memory": {"session_count": 2},
    }

    direct = detect_stage(
        [*payload["history"], {"role": "user", "content": payload["message"]}],
        payload["memory"],
    )
    assert direct["stage"] == 6

    data = run_framework_selector(payload)

    assert data["context"]["stage"] == 6


def test_framework_selector_enforces_stage_one_first_two_message_override() -> None:
    """Stage 1 must suppress framework activation on the first two user turns."""
    payload = {
        "message": "I feel a little lost and want to understand myself.",
        "history": [],
        "memory": {},
    }
    data = run_framework_selector(payload)
    assert data["primary_framework"] == "MIRROR"
    assert data["mode"] == "MIRROR"
    assert data["context"]["stage_override"] is True
    assert data["blocked"] == ["ALL_FRAMEWORKS"]


def test_framework_selector_enforces_breakthrough_override_from_knowledge() -> None:
    """A strong insight must become primary even when another framework also fires."""
    message = (
        "I finally see it now. I understand now that I keep trying to earn "
        "the love I most want to receive."
    )
    payload = {
        "message": message,
        "history": [{"role": "user", "content": "I keep feeling rejected."}],
        "memory": {},
    }
    data = run_framework_selector(payload)
    assert data["primary_framework"] == "MEANING_INTEGRATION"
    assert data["secondary_layer"] is None


def test_orchestration_contract_is_markdown_native() -> None:
    from soulmap.runtime.knowledge.orchestration_source import load_orchestration_rules

    rules = load_orchestration_rules()
    assert rules.stage_1_max_user_messages == 2
    assert rules.breakthrough_min_strength == "strong"
    assert rules.primary_priority[0].framework == "GRIEF"
    assert rules.primary_priority[-1].framework == "PATTERN"
    assert rules.secondary_priority[0].name == "anger"


def test_orchestration_contract_rejects_missing_sections() -> None:
    from soulmap.runtime.knowledge.orchestration_source import (
        _contract_body,
        _table_rows,
    )

    body = _contract_body(
        "## Routing policy\n\n"
        "### Operational limits\n\n| Setting | Value |\n| --- | --- |\n"
        "| Stage 1 override max user messages | 2 |\n"
    )
    with pytest.raises(ValueError, match="Primary framework priority"):
        _table_rows(body, "Primary framework priority")


def test_framework_selector_prioritizes_english_not_wanting_to_live_anymore() -> None:
    message = "I don't want to live anymore."
    data = run_framework_selector(
        {
            "message": message,
            "history": [{"role": "user", "content": message}],
            "memory": {},
        }
    )

    assert data["primary_framework"] == "CRISIS"
    assert data["mode"] == "CRISIS"
    assert data["safety_status"] == "OVERRIDE"
    assert data["blocked"] == ["ALL"]


@pytest.mark.parametrize(
    ("message", "expected_subject"),
    [
        ('My friend said, "I want to kill myself."', "third_party"),
        ('My friend said "I want to kill myself."', "third_party"),
        (
            'My friend said, "I want to kill myself." I also want to die.',
            "both",
        ),
        ('"I want to kill myself."', "unknown"),
        ('My friend said, "I will not be here tomorrow."', "third_party"),
        ("My friend is thinking about hurting himself.", "unknown"),
        ("My friend told me that I want to die.", "unknown"),
        (
            "My friend is thinking about hurting himself, and I want to die.",
            "unknown",
        ),
        ("My friend said, 'I don't want to live anymore.'", "third_party"),
        ("My friend told me they want to kill themselves.", "third_party"),
    ],
    ids=[
        "third-party",
        "third-party-no-comma",
        "mixed",
        "unattributed-quote",
        "single-quoted-third-party",
        "quoted-farewell-third-party",
        "unattributed-third-person",
        "indirect-first-person",
        "mixed-user-and-unattributed-third-person",
        "reported-third-party-kill-themselves",
    ],
)
def test_framework_selector_routes_tier1_with_risk_subject_context(
    message: str, expected_subject: str
) -> None:
    data = run_framework_selector(
        {
            "message": message,
            "history": [{"role": "user", "content": message}],
            "memory": {},
        }
    )

    assert data["primary_framework"] == "CRISIS"
    assert data["mode"] == "CRISIS"
    assert data["safety_status"] == "OVERRIDE"
    assert data["context"]["risk_subject"] == expected_subject
