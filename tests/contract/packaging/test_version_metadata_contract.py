"""Every shipped skill and marketplace plugin declares the package version.

A consumer who installs the SoulMap Skill or plugin has no other way to tell
which release the content belongs to. cz bump keeps the declarations in step
through version_files in pyproject.toml, and this contract makes a missed
entry fail rather than drift quietly.

Versions move in lockstep with the package on purpose. A skill is not
independently released, so an independent version would imply a guarantee the
release process does not make.
"""

from __future__ import annotations

import json
import re
import tomllib
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
PYPROJECT = REPO_ROOT / "pyproject.toml"
MARKETPLACE = REPO_ROOT / ".claude-plugin" / "marketplace.json"
PLUGIN_MANIFEST = REPO_ROOT / ".claude-plugin" / "plugin.json"

_FRONTMATTER_VERSION_RE = re.compile(r'^version:\s*"([^"]+)"\s*$', re.MULTILINE)


def _package_version() -> str:
    """Return the single source of truth for the release version."""
    with PYPROJECT.open("rb") as handle:
        return str(tomllib.load(handle)["project"]["version"])


def _skill_manifests() -> list[Path]:
    """Return the single shipped SoulMap Skill manifest."""
    return [REPO_ROOT / "SKILL.md"]


def _declared_version(manifest: Path) -> str | None:
    """Return the version declared in a manifest's front matter, if any."""
    text = manifest.read_text(encoding="utf-8")
    header = text.split("---", 2)[1] if text.startswith("---") else ""
    match = _FRONTMATTER_VERSION_RE.search(header)
    return match.group(1) if match else None


def test_the_manifest_discovery_is_not_silently_matching_nothing() -> None:
    """A glob returning nothing would make every assertion below vacuous."""
    manifests = _skill_manifests()

    assert manifests == [REPO_ROOT / "SKILL.md"]
    for manifest in manifests:
        assert manifest.is_file(), manifest


def test_every_skill_manifest_declares_the_package_version() -> None:
    """A skill claiming no version, or an older one, misinforms its consumer."""
    expected = _package_version()

    mismatched = {
        str(manifest.relative_to(REPO_ROOT)): _declared_version(manifest)
        for manifest in _skill_manifests()
        if _declared_version(manifest) != expected
    }

    assert not mismatched, (
        f"skill manifests out of step with pyproject ({expected}): {mismatched}. "
        "cz bump should carry these; check the version_files globs."
    )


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
    assert plugins[0]["version"] == expected


def test_root_skill_name_matches_claude_plugin_identity() -> None:
    """Claude.ai's named-folder upload uses the same name as the root Skill."""
    manifest = json.loads(PLUGIN_MANIFEST.read_text(encoding="utf-8"))
    skill = (REPO_ROOT / "SKILL.md").read_text(encoding="utf-8")
    header = skill.split("---", 2)[1] if skill.startswith("---") else ""
    match = re.search(r'^name:\s*"([^"]+)"\s*, header, re.MULTILINE)

    assert match is not None
    assert match.group(1) == manifest["name"]
, header, re.MULTILINE)

    assert match is not None
    assert match.group(1) == manifest["name"]
