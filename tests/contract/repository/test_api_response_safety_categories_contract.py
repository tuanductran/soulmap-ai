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
