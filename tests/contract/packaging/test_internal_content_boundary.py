from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
SKILLS_ROOT = REPO_ROOT / "skills"
TEMPLATES_ROOT = REPO_ROOT / "templates"

MOVED_INTERNAL_RESOURCES = (
    ("skills/brand/content-pillars.md", "templates/content-pillars.md"),
    ("skills/brand/visual-identity.md", "templates/visual-identity.md"),
    ("skills/spiritual/founder-numerology.md", "templates/founder-numerology.md"),
    ("skills/spiritual/numerology-profile.md", "templates/numerology-profile.md"),
)


def test_internal_resources_are_not_part_of_shipped_skills() -> None:
    for shipped_path, internal_path in MOVED_INTERNAL_RESOURCES:
        assert not (REPO_ROOT / shipped_path).exists(), shipped_path
        assert (REPO_ROOT / internal_path).is_file(), internal_path


def test_somatic_runtime_knowledge_stays_in_place_without_product_roadmap() -> None:
    source = (SKILLS_ROOT / "frameworks" / "somatic-wellbeing.md").read_text(
        encoding="utf-8"
    )
    roadmap = (TEMPLATES_ROOT / "somatic-integration-roadmap.md").read_text(
        encoding="utf-8"
    )

    for heading in ("## Detection signals", "## Detection policy", "## Guidance"):
        assert heading in source
    assert "## Integration Roadmap" not in source
    assert "## Integration Roadmap" in roadmap
    assert "not current SoulMap capabilities" in roadmap


def test_shipped_knowledge_does_not_link_to_moved_internal_resources() -> None:
    moved_names = {Path(shipped).name for shipped, _ in MOVED_INTERNAL_RESOURCES}
    moved_names.add("somatic-integration-roadmap.md")

    for path in SKILLS_ROOT.rglob("*.md"):
        content = path.read_text(encoding="utf-8")
        for name in moved_names:
            assert name not in content, (
                f"{path.relative_to(REPO_ROOT)} references {name}"
            )
