from __future__ import annotations

from typing import is_typeddict

from soulmap.runtime.detectors.crisis_detector import CrisisDetection, detect_crisis
from soulmap.runtime.detectors.dependency_detector import (
    DependencyResult,
    analyze_dependency,
)
from soulmap.runtime.routing.scope_classifier import (
    ScopeClassification,
    classify_message,
)
from soulmap.runtime.routing.stage_detector import StageDetection, detect_stage


def test_detector_and_classifier_result_types_are_typed_dictionaries() -> None:
    assert is_typeddict(CrisisDetection)
    assert is_typeddict(DependencyResult)
    assert is_typeddict(ScopeClassification)
    assert is_typeddict(StageDetection)


def test_crisis_result_contract_matches_detector_output() -> None:
    result = detect_crisis("A neutral sentence.")

    assert set(result) == {
        "level",
        "tier",
        "action",
        "signals",
        "response_guidance",
    }
    assert result["tier"] == 0


def test_dependency_result_contract_matches_detector_output() -> None:
    result = analyze_dependency([])

    assert set(result) == {"level", "score", "signals", "recommendation"}
    assert result["level"] == "NO_DATA"


def test_scope_result_contract_matches_classifier_output() -> None:
    result = classify_message("A neutral sentence.")

    assert set(result) == {
        "tier",
        "category",
        "action",
        "explanation",
        "matched_keyword",
    }
    assert result["matched_keyword"] is None


def test_stage_result_contract_matches_classifier_output() -> None:
    result = detect_stage([])

    assert set(result) == {
        "stage",
        "name",
        "confidence",
        "soulmap_role",
        "signals",
        "score",
        "recommendation",
    }
    assert result["confidence"] == "DEFAULT"
