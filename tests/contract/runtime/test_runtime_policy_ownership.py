"""Protect the boundary between semantic Markdown and Python runtime policy."""

import re
from pathlib import Path

import soulmap.runtime.knowledge.runtime_config as runtime_config

REPO_ROOT = Path(__file__).resolve().parents[3]


def _read_skill(relative_path: str) -> str:
    return (REPO_ROOT / relative_path).read_text(encoding="utf-8")


def test_detector_markdown_does_not_duplicate_numeric_policy_tables() -> None:
    """Keep executable detector weights and thresholds in Python configuration."""
    detector_sources = (
        "skills/frameworks/anger-companion.md",
        "skills/frameworks/ancestral-patterns.md",
        "skills/frameworks/creative-drought.md",
        "skills/frameworks/dark-night-of-soul.md",
        "skills/frameworks/divine-guidance.md",
        "skills/frameworks/emotional-deescalation.md",
        "skills/frameworks/empath-boundary.md",
        "skills/frameworks/existential-companion.md",
        "skills/frameworks/fear-of-visibility.md",
        "skills/frameworks/grief-companion.md",
        "skills/frameworks/inner-parts.md",
        "skills/frameworks/meaning-integration.md",
        "skills/frameworks/perfectionism-paralysis.md",
        "skills/soulmate/partnership-patterns.md",
        "skills/frameworks/pattern-mapper.md",
        "skills/frameworks/sacred-feminine-masculine.md",
        "skills/frameworks/shadow-patterns.md",
        "skills/frameworks/somatic-wellbeing.md",
        "skills/soulmate/soulmate-longing.md",
        "skills/frameworks/soul-nourishment.md",
        "skills/spiritual/spiritual-discernment.md",
        "skills/frameworks/spiritual-purpose.md",
        "skills/frameworks/life-direction.md",
        "skills/frameworks/conversation-synthesis.md",
        "skills/safety/dependency-detection.md",
        "skills/frameworks/integration-celebration.md",
    )
    numeric_policy_row = re.compile(r"^\|\s*[^|]+\s*\|\s*\d+\s*\|\s*$", re.MULTILINE)

    for relative_path in detector_sources:
        content = _read_skill(relative_path)
        assert numeric_policy_row.search(content) is None, (
            f"{relative_path} duplicates a Python-owned numeric policy table"
        )


def test_acute_grief_question_timing_is_python_owned_and_readiness_gated() -> None:
    """Keep the acute-grief timing policy executable and qualitative in Markdown."""
    rule = next(
        row
        for row in runtime_config.FRAMEWORK_TEMPLATE_ROWS
        if row[0] == "Grief (acute)"
    )
    assert "initial acute-grief period" in rule[3].lower()
    assert "readiness" in rule[3].lower()

    documentation = (
        "skills/frameworks/grief-companion.md",
        "skills/voice/response-calibrator.md",
        "skills/meta/deep-inquiry-bank.md",
        "skills/meta/framework-template-map.md",
    )
    for relative_path in documentation:
        content = _read_skill(relative_path).lower()
        assert "first 2-3 exchanges" not in content, (
            f"{relative_path} duplicates a fixed exchange-count window"
        )
        assert "initial acute-grief period" in content
        assert "readiness" in content


def test_stage_and_orchestration_markdown_do_not_duplicate_numeric_thresholds() -> None:
    """Keep stage and routing thresholds in Python, not portable guidance."""
    checks = {
        "skills/meta/stage-classifier.md": (
            r"most recent\s+\d+\s+user messages",
            r"within\s+\d+\s+points",
            r"session count.{0,40}\d+",
            r"first session.{0,100}(?:default|maximum|higher than)\s+stage\s+\d+",
        ),
        "skills/meta/orchestration.md": (
            r"default to stage\s+1",
            r"dependency score\s*>=\s*\d+",
            r"repeat signals across\s+\d+\+\s+stories",
            r"stage\s+\d+ or above",
        ),
    }
    for relative_path, patterns in checks.items():
        content = _read_skill(relative_path)
        for pattern in patterns:
            assert re.search(pattern, content, re.IGNORECASE) is None, (
                f"{relative_path} duplicates Python-owned runtime policy: {pattern}"
            )


def test_python_runtime_configuration_identifiers_stay_out_of_skills() -> None:
    """Keep machine-facing configuration names on the Python side of the boundary."""
    forbidden_by_source = {
        "skills/meta/stage-classifier.md": tuple(
            runtime_config.STAGE_CLASSIFIER_CONFIG
        ),
        "skills/meta/orchestration.md": (
            "ORCHESTRATION_CONFIG",
            *runtime_config.ORCHESTRATION_CONFIG,
        ),
        "skills/frameworks/life-direction.md": ("DIRECTION_LENS_SIGNAL_GROUPS",),
        "skills/safety/dependency-detection.md": (
            "DEPENDENCY_SCORING",
            "DEPENDENCY_CONTEXT_POLICY",
            "DEPENDENCY_CLAUSE_BOUNDARIES",
            "DEPENDENCY_REGEX_PATTERNS",
        ),
        "skills/frameworks/integration-celebration.md": ("CELEBRATION_SCORING",),
        "skills/meta/framework-template-map.md": ("FRAMEWORK_TEMPLATE_ROWS",),
    }

    for relative_path, identifiers in forbidden_by_source.items():
        content = _read_skill(relative_path)
        for identifier in identifiers:
            assert identifier not in content, (
                f"{relative_path} exposes Python-owned identifier {identifier!r}"
            )


def test_dependency_regex_and_direction_lens_mappings_stay_in_python() -> None:
    """Keep executable regexes and lens routing tables out of Skills Markdown."""
    dependency = _read_skill("skills/safety/dependency-detection.md")
    for _, pattern in runtime_config.DEPENDENCY_REGEX_PATTERNS:
        assert pattern not in dependency
    assert "| Label | Regular expression |" not in dependency

    direction = _read_skill("skills/frameworks/life-direction.md")
    assert "### Lens signals" not in direction
    assert "| Lens | Signal groups |" not in direction


def test_template_word_ranges_remain_python_owned() -> None:
    """Keep deterministic numeric word ranges out of qualitative template guidance."""
    content = _read_skill("skills/meta/framework-template-map.md")
    for row in runtime_config.FRAMEWORK_TEMPLATE_ROWS:
        assert row[2] not in content, (
            "framework-template-map.md duplicates Python-owned word range "
            f"{row[2]!r} for {row[0]!r}"
        )


def test_maintainer_and_research_docs_follow_executable_signal_ownership() -> None:
    """Keep maintainer guidance and ownership records aligned with ADR 0007."""
    detector_skill = _read_skill(".claude/skills/detector-engineer/SKILL.md")
    assert "DEPENDENCY_REGEX_PATTERNS" in detector_skill
    assert "compiled expressions that directly configure deterministic matching" in (
        detector_skill
    )
    assert "Strong dependency expressions" not in detector_skill
    assert "regex expressions in the detector's registered Markdown" not in (
        detector_skill
    )

    detector_rules = _read_skill(".claude/rules/detector-development.md")
    assert "compiled and executed as a" in detector_rules
    assert "Python-owned runtime configuration" in detector_rules
    assert "Keep domain signal labels and regex expressions together" not in (
        detector_rules
    )

    ownership_report = _read_skill(
        "docs/research/skills-runtime-ownership-followup-2026-11.md"
    )
    dependency_row = next(
        line
        for line in ownership_report.splitlines()
        if line.startswith("| Dependency detection |")
    )
    assert "regex expressions" not in dependency_row.split("|")[2].lower()
    assert "DEPENDENCY_REGEX_PATTERNS" in dependency_row
    direction_row = next(
        line
        for line in ownership_report.splitlines()
        if line.startswith("| Life direction |")
    )
    assert "DIRECTION_LENS_SIGNAL_GROUPS" in direction_row

    superseded_adr_path = (
        "docs/engineering/adr/"
        "0006-dependency-detection-semantic-runtime-policy-ownership.md"
    )
    superseded_adr = _read_skill(superseded_adr_path)
    assert "Superseded by [ADR 0007]" in superseded_adr
    assert "ADR 0006 is the current ownership reference" not in superseded_adr
