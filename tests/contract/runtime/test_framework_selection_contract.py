from __future__ import annotations

from typing import is_typeddict

from soulmap.runtime.routing.framework_selector import (
    FrameworkSelection,
    select_framework,
)


def test_framework_selection_result_type_is_a_typed_dictionary() -> None:
    assert is_typeddict(FrameworkSelection)


def test_framework_selection_output_matches_public_contract() -> None:
    result = select_framework("A neutral sentence.", [], {})

    required_fields = {
        "primary_framework",
        "secondary_layer",
        "mode",
        "context",
        "instruction",
        "blocked",
        "safety_status",
        "safety_reason",
        "safety_flags",
    }
    assert required_fields <= set(result)
    assert isinstance(result["primary_framework"], str)
    assert result["primary_framework"].strip()
    assert result["secondary_layer"] is None or isinstance(
        result["secondary_layer"], str
    )
    assert isinstance(result["mode"], str)
    assert result["mode"].strip()
    assert isinstance(result["context"], dict)
    assert isinstance(result["instruction"], str)
    assert isinstance(result["blocked"], list)
    assert all(isinstance(item, str) for item in result["blocked"])
    assert result["safety_status"] in {"PASS", "OVERRIDE", "BLOCK"}
    assert isinstance(result["safety_reason"], str)
    assert result["safety_reason"]
    assert isinstance(result["safety_flags"], list)
    assert all(isinstance(item, str) for item in result["safety_flags"])

    if "routing_action" in result:
        assert isinstance(result["routing_action"], str)
    if "template" in result:
        assert set(result["template"]) == {
            "name",
            "mode",
            "word_range",
            "question_rule",
            "source_file",
        }
    if "debug" in result:
        assert isinstance(result["debug"], list)
        assert all(isinstance(event, dict) for event in result["debug"])
