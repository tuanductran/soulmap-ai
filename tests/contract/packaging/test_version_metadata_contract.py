"""Release versions live in package and plugin metadata, not the root Skill."""

from __future__ import annotations

import json
import re
import tomllib
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
PYPROJECT = REPO_ROOT / "pyproject.toml"
MARKETPLACE = REPO_ROOT / ".claude-plugin" / "marketplace.json"
PLUGIN_MANIFEST = REPO_ROOT / ".claude-plugin" / "plugin.json"


def _package_version() -> str:
    """Return the single source of truth for the release version."""
    with PYPROJECT.open("rb") as handle:
        return str(tomllib.load(handle)["project"]["version"])


def test_root_skill_does_not_declare_a_release_version() -> None:
    """The root Skill carries identity metadata; package metadata owns releases."""
    skill = (REPO_ROOT / "SKILL.md").read_text(encoding="utf-8")
    header = skill.split("---", 2)[1] if skill.startswith("---") else ""

    assert not re.search(r"^version\s*:", header, re.MULTILINE)

    with PYPROJECT.open("rb") as handle:
        version_files = tomllib.load(handle)["tool"]["commitizen"]["version_files"]
    assert "SKILL.md:version" not in version_files


def test_the_marketplace_and_every_plugin_declare_the_package_version() -> None:
    """The marketplace and its plugins are versioned by the same release."""
    expected = _package_version()
    data = json.loads(MARKETPLACE.read_text(encoding="utf-8"))

    assert data.get("version") == expected, (
        f"marketplace version {data.get('version')!r} != pyproject {expected!r}"
    )

    plugins = data["plugins"]
    assert len(plugins) == 1

    mismatched = {
        plugin.get("name", "<unnamed>"): plugin.get("version")
        for plugin in plugins
        if plugin.get("version") != expected
    }
    assert not mismatched, (
        f"plugins out of step with pyproject ({expected}): {mismatched}"
    )


def test_supporting_knowledge_directories_do_not_define_skill_manifests() -> None:
    """Supporting knowledge namespaces must not become independent Skills."""
    directories = sorted(
        path for path in (REPO_ROOT / "skills").iterdir() if path.is_dir()
    )

    assert directories, "no supporting knowledge directories found"
    manifests = [
        directory / "SKILL.md"
        for directory in directories
        if (directory / "SKILL.md").is_file()
    ]
    assert not manifests, (
        f"supporting directories contain Skill entrypoints: {manifests}"
    )


def test_claude_plugin_manifest_matches_marketplace_identity_and_root_skill() -> None:
    """The plugin manifest, marketplace entry, and root Skill share one identity."""
    expected = _package_version()
    manifest = json.loads(PLUGIN_MANIFEST.read_text(encoding="utf-8"))
    marketplace = json.loads(MARKETPLACE.read_text(encoding="utf-8"))
    plugins = marketplace["plugins"]

    assert manifest["$schema"] == (
        "https://json.schemastore.org/claude-code-plugin-manifest.json"
    )
    assert manifest["name"] == "soulmap-ai"
    assert manifest["displayName"] == "SoulMap AI"
    assert manifest["version"] == expected
    assert manifest["skills"] == ["./"]
    assert marketplace["name"] == manifest["name"]
    assert len(plugins) == 1
    assert plugins[0]["name"] == manifest["name"]
    assert plugins[0]["source"] == "./"
    assert "skills" not in plugins[0]
    assert plugins[0]["version"] == expected


def test_root_skill_name_matches_claude_plugin_identity() -> None:
    """Claude.ai's named-folder upload uses the same name as the root Skill."""
    manifest = json.loads(PLUGIN_MANIFEST.read_text(encoding="utf-8"))
    skill = (REPO_ROOT / "SKILL.md").read_text(encoding="utf-8")
    header = skill.split("---", 2)[1] if skill.startswith("---") else ""
    match = re.search(r'^name:\s*"([^"]+)"\s*$', header, re.MULTILINE)

    assert match is not None
    assert match.group(1) == manifest["name"]

def test_supporting_knowledge_files_do_not_use_yaml_front_matter() -> None:
    """Supporting Markdown knowledge must not carry YAML front matter."""
    skill_files = sorted((REPO_ROOT / "skills").rglob("*.md"))

    assert skill_files, "no supporting knowledge Markdown files found"
    offenders = [
        str(path.relative_to(REPO_ROOT))
        for path in skill_files
        if path.read_text(encoding="utf-8").startswith("---\n")
    ]
    assert not offenders, "YAML front matter remains in skills/: " + ", ".join(offenders)



def test_root_skill_declares_the_repository_license() -> None:
    """The root Agent Skill declares the SPDX identifier for its bundled terms."""
    skill = (REPO_ROOT / "SKILL.md").read_text(encoding="utf-8")
    header = skill.split("---", 2)[1] if skill.startswith("---") else ""
    match = re.search("^license:\\s*[\\\"']?([^\\\"']+)[\\\"']?\\s*$", header, re.MULTILINE)

    assert match is not None
    assert match.group(1) == "MIT"
    assert (REPO_ROOT / "LICENSE").is_file()
