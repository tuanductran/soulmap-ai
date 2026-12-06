from __future__ import annotations

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
LOCALE_ROOT = REPO_ROOT / "skills" / "locales"
FRAMEWORK_LOCALE_ROOT = LOCALE_ROOT / "frameworks"
LOCALE_CODES = ("vi", "es", "fr", "zh")
LOCALIZED_FRAMEWORKS = (
    "grief-companion.md",
    "existential-companion.md",
    "inner-parts.md",
    "life-direction.md",
)
PRIMARY_FRAMEWORK_TERMS = {
    "vi": "một framework chính",
    "es": "exactamente un marco principal",
    "fr": "un seul cadre principal",
    "zh": "唯一主要框架",
}
FRAMEWORK_SELECTION_SCOPE_TERMS = {
    "vi": "đi đến bước chọn framework chính",
    "es": "llega a la selección del marco principal",
    "fr": "atteignent la sélection du cadre principal",
    "zh": "进入主要框架选择阶段",
}
HIGH_DEPENDENCY_SCOPE_TERMS = {
    "vi": "nguy cơ lệ thuộc ở mức cao",
    "es": "riesgo alto de dependencia",
    "fr": "risque élevé de dépendance",
    "zh": "高依赖风险",
}


def test_localized_skill_companion_set_is_explicit_and_complete() -> None:
    actual = {
        path.stem for path in LOCALE_ROOT.glob("*.md") if path.name != "README.md"
    }

    assert actual == set(LOCALE_CODES)


def test_each_companion_declares_partial_derivative_coverage() -> None:
    for code in LOCALE_CODES:
        source = (LOCALE_ROOT / f"{code}.md").read_text(encoding="utf-8")
        marker = re.compile(
            rf"<!-- soulmap-locale: {code}; .*coverage: partial; canonical-source: en -->"
        )

        assert marker.search(source), code
        assert "../../SOULMAP.md" in source
        assert "../meta/orchestration.md" in source
        assert PRIMARY_FRAMEWORK_TERMS[code] in source
        assert FRAMEWORK_SELECTION_SCOPE_TERMS[code] in source
        assert HIGH_DEPENDENCY_SCOPE_TERMS[code] in source


def test_locale_index_links_each_companion() -> None:
    index = (LOCALE_ROOT / "README.md").read_text(encoding="utf-8")

    for code in LOCALE_CODES:
        assert f"]({code}.md)" in index


def test_phase_two_framework_companion_set_is_explicit_and_complete() -> None:
    actual = {
        path.stem
        for path in FRAMEWORK_LOCALE_ROOT.glob("*.md")
        if path.name != "README.md"
    }

    assert actual == set(LOCALE_CODES)


def test_each_framework_companion_links_the_four_canonical_sources() -> None:
    for code in LOCALE_CODES:
        source = (FRAMEWORK_LOCALE_ROOT / f"{code}.md").read_text(encoding="utf-8")
        marker = re.compile(
            rf"<!-- soulmap-locale: {code}; phase: 2; coverage: partial; canonical-source: en -->"
        )

        assert marker.search(source), code
        for framework in LOCALIZED_FRAMEWORKS:
            assert f"../../frameworks/{framework}" in source, (code, framework)
        assert FRAMEWORK_SELECTION_SCOPE_TERMS[code] in source
        assert HIGH_DEPENDENCY_SCOPE_TERMS[code] in source


def test_framework_locale_index_links_each_companion() -> None:
    index = (FRAMEWORK_LOCALE_ROOT / "README.md").read_text(encoding="utf-8")
    assert "requests that reach primary-framework selection" in index
    assert "skip primary-framework selection" in index

    for code in LOCALE_CODES:
        assert f"]({code}.md)" in index


def test_localized_companion_links_resolve_inside_shipped_knowledge() -> None:
    link_pattern = re.compile(r"\[[^\]]+\]\(([^)]+\.md)(?:#[^)]+)?\)")
    paths = [LOCALE_ROOT / "README.md", FRAMEWORK_LOCALE_ROOT / "README.md"]
    paths.extend(LOCALE_ROOT / f"{code}.md" for code in LOCALE_CODES)
    paths.extend(FRAMEWORK_LOCALE_ROOT / f"{code}.md" for code in LOCALE_CODES)

    for path in paths:
        source = path.read_text(encoding="utf-8")
        for target in link_pattern.findall(source):
            if target.startswith(("http://", "https://")):
                continue
            assert (path.parent / target).resolve().is_file(), (path, target)
