from __future__ import annotations

import re
from pathlib import Path

from soulmap.runtime.guards.response_safety_contract import _CATEGORY_PATTERNS

REPO_ROOT = Path(__file__).resolve().parents[3]
API_DOC = REPO_ROOT / "docs" / "engineering" / "API.md"
CATEGORY_LINE_PREFIX = "- The public category IDs are "


def test_api_docs_list_exactly_the_registered_response_safety_categories() -> None:
    api_text = API_DOC.read_text(encoding="utf-8")
    safety_section = api_text.split("## Response safety contract validator", 1)[1]
    safety_section = safety_section.split("\n## ", 1)[0]
    safety_lines = safety_section.splitlines()
    category_line_index = next(
        index
        for index, line in enumerate(safety_lines)
        if line.startswith(CATEGORY_LINE_PREFIX)
    )
    category_lines = [safety_lines[category_line_index]]
    for line in safety_lines[category_line_index + 1 :]:
        if not line.startswith("  "):
            break
        category_lines.append(line)

    documented_categories = re.findall(r"`([^`]+)`", "\n".join(category_lines))
    registered_categories = [category for category, _ in _CATEGORY_PATTERNS]

    assert len(documented_categories) == len(set(documented_categories))
    assert set(documented_categories) == set(registered_categories)


def test_api_docs_describe_tier1_risk_subject_context() -> None:
    api_text = API_DOC.read_text(encoding="utf-8")
    selector_section = api_text.split("## Framework selector", 1)[1].split(
        "\\n## ", 1
    )[0]

    assert "already-detected Tier 1 crisis" in selector_section
    assert "`risk_subject`" in selector_section
    for value in ("user", "third_party", "both", "unknown"):
        assert f"`{value}`" in selector_section
    assert "never weakens Tier 1 escalation" in selector_section
    assert "Do not assume this field is present for Tier 2 or non-crisis" in (
        selector_section
    )
