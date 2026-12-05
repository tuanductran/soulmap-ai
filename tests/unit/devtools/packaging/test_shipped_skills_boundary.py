from pathlib import Path

import pytest

from soulmap.devtools.packaging import build_skill as build_tool
from soulmap.devtools.packaging.members import source_members


def _write(root: Path, relative_path: str, content: str = "content\n") -> Path:
    path = root / relative_path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


def _create_minimal_package(root: Path) -> None:
    _write(root, "LICENSE")
    _write(root, "SOULMAP.md", "# SoulMap doctrine\n")
    _write(root, "SKILL.md", "# SoulMap Skill\n")
    _write(root, "skills/public.md", "# Public knowledge\n")


@pytest.mark.parametrize(
    ("relative_path", "expected_message"),
    (
        ("skills/extra.txt", "Only Markdown files"),
        ("skills/config.json", "Only Markdown files"),
        ("skills/.internal/notes.md", "Hidden paths"),
    ),
)
def test_shipped_skill_members_must_be_visible_markdown(
    tmp_path: Path,
    relative_path: str,
    expected_message: str,
) -> None:
    _create_minimal_package(tmp_path)
    _write(tmp_path, relative_path)

    with pytest.raises(ValueError, match=expected_message):
        source_members(tmp_path, include_plugin=False)


def test_build_rejects_a_skill_that_declares_itself_internal(
    tmp_path: Path,
) -> None:
    _create_minimal_package(tmp_path)
    _write(
        tmp_path,
        "skills/internal-planning.md",
        "# Planning notes\n\nThis is an internal planning document.\n",
    )

    with pytest.raises(ValueError, match="Shipped content boundary failed") as error:
        build_tool.build_zip(tmp_path)

    assert "internal-only self-declaration" in str(error.value)
