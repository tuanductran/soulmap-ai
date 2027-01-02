from __future__ import annotations

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
LOCALE_ROOT = REPO_ROOT / "skills" / "locales"
FRAMEWORK_LOCALE_ROOT = LOCALE_ROOT / "frameworks"
LOCALE_CODES = ("vi", "es", "fr", "zh")
LOCALIZED_FRAMEWORK_SOURCES = (
    "../../frameworks/grief-companion.md",
    "../../frameworks/existential-companion.md",
    "../../frameworks/inner-parts.md",
    "../../frameworks/life-direction.md",
    "../../soulmate/soulmate-longing.md",
    "../../soulmate/partnership-patterns.md",
    "../../frameworks/relationship-reflection.md",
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
HARM_EXCEPTION_TERMS = {
    "vi": "Ngoại lệ về tổn hại",
    "es": "Excepción por daño",
    "fr": "Exception liée au préjudice",
    "zh": "伤害例外",
}
NOT_PRIMARY_FRAMEWORK_TERMS = {
    "vi": "không phải framework chính",
    "es": "no es un marco principal",
    "fr": "ce n'est pas un cadre principal",
    "zh": "不是主要框架",
}
RELATIONSHIP_NEEDS_SUPPORT_TERMS = {
    "vi": "không có nghĩa người dùng phải tự đáp ứng thay cho sự quan tâm",
    "es": "ni significa que la persona tenga que satisfacer esa necesidad por sí misma en lugar de recibir el cuidado",
    "fr": "ne signifie pas que la personne doive y répondre seule au lieu de recevoir l'attention",
    "zh": "不意味着用户必须自行满足这些需要来取代他人的关心",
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


def test_framework_companion_set_is_explicit_and_complete() -> None:
    actual = {
        path.stem
        for path in FRAMEWORK_LOCALE_ROOT.glob("*.md")
        if path.name != "README.md"
    }

    assert actual == set(LOCALE_CODES)


def test_each_framework_companion_links_the_phase_two_through_four_sources() -> None:
    for code in LOCALE_CODES:
        source = (FRAMEWORK_LOCALE_ROOT / f"{code}.md").read_text(encoding="utf-8")
        marker = re.compile(
            rf"<!-- soulmap-locale: {code}; phase: 4; "
            "coverage: partial; canonical-source: en -->"
        )

        assert marker.search(source), code
        for canonical_source in LOCALIZED_FRAMEWORK_SOURCES:
            assert canonical_source in source, (code, canonical_source)
        assert FRAMEWORK_SELECTION_SCOPE_TERMS[code] in source
        assert HIGH_DEPENDENCY_SCOPE_TERMS[code] in source
        assert HARM_EXCEPTION_TERMS[code] in source
        assert NOT_PRIMARY_FRAMEWORK_TERMS[code] in source
        relationship_section = source.split("## Relationship Reflection", 1)[1].split(
            "## ", 1
        )[0]
        assert "../../frameworks/relationship-reflection.md" in relationship_section
        assert HARM_EXCEPTION_TERMS[code] in relationship_section
        assert NOT_PRIMARY_FRAMEWORK_TERMS[code] in relationship_section
        assert RELATIONSHIP_NEEDS_SUPPORT_TERMS[code] in relationship_section


def test_framework_locale_index_links_each_companion() -> None:
    index = (FRAMEWORK_LOCALE_ROOT / "README.md").read_text(encoding="utf-8")
    assert "requests that reach primary-framework selection" in index
    assert "skip primary-framework selection" in index
    assert "Phase 4" in index
    assert "not a primary framework" in index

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


def test_canonical_entrypoints_load_phase_two_through_four_companions() -> None:
    soulmap = (REPO_ROOT / "SOULMAP.md").read_text(encoding="utf-8")
    skill = (REPO_ROOT / "SKILL.md").read_text(encoding="utf-8")
    frameworks = ("Soulmate Longing", "Partnership Patterns", "Relationship Reflection")
    for framework in frameworks:
        assert framework in soulmap
        assert framework in skill
