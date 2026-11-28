"""Build the versioned SoulMap AI Library distribution manifest."""

from __future__ import annotations

import argparse
import hashlib
import json
import mimetypes
import tomllib
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Any

from soulmap.devtools.checks.skills_boundary import audit_text
from soulmap.devtools.packaging.build_skill import build_skill, build_zip
from soulmap.devtools.support.repo import REPO_ROOT

MARKETPLACE_PATH = Path(".claude-plugin/marketplace.json")
PLUGIN_MANIFEST_PATH = Path(".claude-plugin/plugin.json")
MANIFEST_NAME = "soulmap-ai-library.json"


def _read_marketplace(repo_root: Path) -> dict[str, Any]:
    """Read the Claude Code marketplace catalog, not the Skill inventory."""
    path = repo_root / MARKETPLACE_PATH
    if not path.is_file():
        raise FileNotFoundError(f"Marketplace metadata is missing: {path}")
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError("Marketplace metadata must contain a JSON object")
    plugins = payload.get("plugins")
    if not isinstance(plugins, list) or not plugins:
        raise ValueError("Marketplace metadata must define at least one plugin")
    for plugin in plugins:
        if not isinstance(plugin, dict):
            raise ValueError("Marketplace plugins must be objects")
        name = plugin.get("name")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Marketplace plugin names must be non-empty strings")
        if plugin.get("source") != "./":
            raise ValueError("Marketplace plugin source must be repository root ('./')")
        if "skills" in plugin:
            raise ValueError(
                "Marketplace entries must not override Skill paths; declare them in "
                ".claude-plugin/plugin.json"
            )
    return payload


def _read_plugin_manifest(repo_root: Path) -> dict[str, Any]:
    """Read and validate the canonical Claude Code plugin Skill inventory."""
    path = repo_root / PLUGIN_MANIFEST_PATH
    if not path.is_file():
        raise FileNotFoundError(f"Plugin manifest is missing: {path}")
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError("Plugin manifest must contain a JSON object")
    name = payload.get("name")
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Plugin manifest name must be a non-empty string")
    skills = payload.get("skills")
    if not isinstance(skills, list) or len(skills) != 1:
        raise ValueError("Plugin manifest must define exactly one Skill path")
    for skill_path in skills:
        if not isinstance(skill_path, str) or not skill_path.startswith("./"):
            raise ValueError("Plugin Skill paths must be repository-relative")
        path_value = skill_path[2:]
        relative_path = PurePosixPath(path_value)
        windows_path = PureWindowsPath(path_value)
        if (
            "\\" in path_value
            or relative_path.is_absolute()
            or windows_path.drive
            or windows_path.root
            or ".." in relative_path.parts
        ):
            raise ValueError(
                f"Plugin Skill path must stay inside the repository: {skill_path}"
            )

        root = repo_root.resolve()
        target = (root / Path(*relative_path.parts)).resolve()
        if not target.is_relative_to(root):
            raise ValueError(
                f"Plugin Skill path escapes the repository: {skill_path}"
            )
        if relative_path.parts and relative_path.parts[0] != "skills":
            raise ValueError(
                "Plugin Skill paths must target the repository root or "
                f"skills/: {skill_path}"
            )
        if not target.is_dir():
            raise ValueError(
                f"Plugin Skill path is not a directory: {path_value or '.'}"
            )
        entrypoint = target / "SKILL.md"
        if entrypoint.is_symlink():
            raise ValueError(
                f"Plugin Skill entrypoint must not be a symlink: {skill_path}"
            )
        resolved_entrypoint = entrypoint.resolve()
        if (
            not resolved_entrypoint.is_relative_to(root)
            or not resolved_entrypoint.is_file()
        ):
            raise ValueError(
                "Plugin Skill path must contain an in-repository "
                f"SKILL.md: {path_value or '.'}"
            )
    return payload


def _project_version(repo_root: Path) -> str:
    """Read the project version from pyproject.toml."""
    pyproject_path = repo_root / "pyproject.toml"
    with pyproject_path.open("rb") as handle:
        payload = tomllib.load(handle)
    version = payload.get("project", {}).get("version")
    if not isinstance(version, str) or not version:
        raise ValueError("pyproject.toml must define project.version")
    return version


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _artifact_metadata(repo_root: Path, path: Path, *, skill: bool) -> dict[str, Any]:
    return {
        "filename": path.name,
        "path": path.relative_to(repo_root).as_posix(),
        "media_type": mimetypes.guess_type(path.name)[0] or "application/octet-stream",
        "size_bytes": path.stat().st_size,
        "sha256": _sha256(path),
        "includes_claude_plugin": skill,
    }


def _library_entries(
    marketplace: dict[str, Any], plugin_manifest: dict[str, Any]
) -> list[dict[str, Any]]:
    """Normalize the canonical plugin Skill paths into the Library inventory."""
    plugins = marketplace["plugins"]
    if len(plugins) != 1:
        raise ValueError("The SoulMap Library expects exactly one marketplace plugin")
    plugin = plugins[0]
    if plugin["name"] != plugin_manifest["name"]:
        raise ValueError("Marketplace plugin name must match plugin manifest name")
    skill_path = plugin_manifest["skills"][0][2:]
    return [
        {
            "id": Path(skill_path).name if skill_path else plugin_manifest["name"],
            "plugin_name": plugin["name"],
            "path": skill_path or ".",
            "kind": "knowledge-skill",
            "status": "stable",
        }
    ]


def build_library(repo_root: Path) -> Path:
    """Build distribution artifacts and write the versioned Library manifest."""
    marketplace = _read_marketplace(repo_root)
    plugin_manifest = _read_plugin_manifest(repo_root)
    version = _project_version(repo_root)
    plugins = marketplace["plugins"]
    if len(plugins) != 1:
        raise ValueError("The SoulMap Library expects exactly one marketplace plugin")
    if marketplace.get("name") != plugin_manifest["name"]:
        raise ValueError("Marketplace name must match plugin manifest name")
    if marketplace.get("version") != version:
        raise ValueError("Marketplace version must match project version")
    if plugin_manifest.get("version") != version:
        raise ValueError("Plugin manifest version must match project version")
    if plugins[0].get("version") != version:
        raise ValueError("Marketplace plugin version must match project version")
    zip_path = build_zip(repo_root)
    skill_path = build_skill(repo_root)

    manifest = {
        "schema_version": "1.0",
        "library_id": "soulmap-ai",
        "display_name": "SoulMap AI Library",
        "version": version,
        "repository": "https://github.com/tuanductran/soulmap-ai",
        "source_of_truth": {
            "behavioral_contract": "SOULMAP.md",
            "root_skill": "SKILL.md",
            "skill_inventory": ".claude-plugin/plugin.json",
            "marketplace_catalog": ".claude-plugin/marketplace.json",
        },
        "distribution": {
            "catalog_status": "derived-from-claude-plugin-metadata",
            "installation_mode": "manual-upload",
            "automatic_installation": False,
            "release_url_template": "https://github.com/tuanductran/soulmap-ai/releases/tag/v{version}",
        },
        "compatibility": {
            "root_manifest": "SKILL.md",
            "skills_root": "skills",
        },
        "entries": _library_entries(marketplace, plugin_manifest),
        "release_url": f"https://github.com/tuanductran/soulmap-ai/releases/tag/v{version}",
        "artifacts": [
            _artifact_metadata(repo_root, zip_path, skill=False),
            _artifact_metadata(repo_root, skill_path, skill=True),
        ],
    }

    output_path = repo_root / "dist" / MANIFEST_NAME
    content = json.dumps(manifest, indent=2, ensure_ascii=True) + "\n"
    findings = audit_text(MANIFEST_NAME, content)
    if findings:
        raise ValueError(
            "Library manifest content boundary failed; refusing to write manifest:\n"
            + "\n".join(findings)
        )
    output_path.write_text(content, encoding="utf-8")
    print(f"OK (library): {output_path}")
    return output_path


def main(argv: list[str] | None = None) -> int:
    """Build the versioned Library distribution manifest."""
    parser = argparse.ArgumentParser(
        description="Build the versioned dist/soulmap-ai-library.json manifest."
    )
    parser.parse_args(argv)
    build_library(REPO_ROOT)
    return 0
