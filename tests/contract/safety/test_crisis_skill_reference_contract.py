from __future__ import annotations

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]


def test_tier1_runtime_instructions_reference_canonical_crisis_skills() -> None:
    runtime_sources = (
        REPO_ROOT / "src/soulmap/runtime/routing/framework_selector.py",
        REPO_ROOT / "src/soulmap/runtime/guards/response_safety_gate.py",
    )
    for path in runtime_sources:
        instruction_source = path.read_text(encoding="utf-8")
        assert "CRISIS_RESPONSE[lang]" not in instruction_source
        assert "skills/meta/framework-template-map.md" in instruction_source
        assert "skills/meta/redirect-templates.md" in instruction_source
        assert "context.risk_subject" in instruction_source
        assert "Never weaken Tier 1 urgency." in instruction_source
        assert "No question." in instruction_source


def test_referenced_crisis_skills_define_the_required_guidance() -> None:
    framework_map = (REPO_ROOT / "skills/meta/framework-template-map.md").read_text(
        encoding="utf-8"
    )
    redirects = (REPO_ROOT / "skills/meta/redirect-templates.md").read_text(
        encoding="utf-8"
    )

    assert "### Crisis" in framework_map
    assert "**Risk-subject handling:**" in framework_map
    assert "context.risk_subject" in framework_map
    assert "User in crisis / expressing suicidal ideation" in redirects
    assert "Potential crisis-support starting points" in redirects
    assert "verify contact details and operating hours" in redirects
