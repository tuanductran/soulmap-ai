"""Canonical shipped-member contract shared by all artifact tooling."""

from __future__ import annotations

import fnmatch
from pathlib import Path, PurePosixPath, PureWindowsPath

CORE_FILES = ("LICENSE", "SOULMAP.md", "SKILL.md")
PLUGIN_PREFIX = ".claude-plugin/"

# Agent/developer entrypoints belong to the working repository, never to the
# portable knowledge package. Match case-insensitively wherever they appear.
EXCLUDED_ENTRYPOINT_NAMES = frozenset(
    {
        "agents.md",
        "claude.md",
        "gemini.md",
        "codex.md",
        "copilot.md",
        "copilot-instructions.md",
        "copilot_instructions.md",
        "cursor.md",
        ".cursorrules",
        "cursorrules",
        "aider.md",
        "qwen.md",
        "warp.md",
        "cody.md",
        "opencode.md",
    }
)
EXCLUDED_DIRECTORY_NAMES = frozenset(
    {
        ".git",
        ".claude",
        ".cursor",
        ".github",
        ".vscode",
        ".idea",
        ".venv",
        "__pycache__",
    }
)
EXCLUDED_ENTRYPOINT_PREFIXES = frozenset(
    {
        "agents",
        "claude",
        "gemini",
        "codex",
        "copilot",
        "cursor",
        "aider",
        "qwen",
        "warp",
        "cody",
        "opencode",
    }
)


def is_excluded_entrypoint_name(name: str) -> bool:
    """Return whether a filename is reserved for repository agent instructions."""
    normalized = name.casefold()
    return normalized in EXCLUDED_ENTRYPOINT_NAMES or (
        normalized.endswith(".md")
        and normalized.split(".", maxsplit=1)[0] in EXCLUDED_ENTRYPOINT_PREFIXES
    )


def load_distignore(repo_root: Path) -> list[str]:
    """Load repository packaging exclusion patterns."""
    path = repo_root / ".distignore"
    if not path.is_file():
        return []
    return [
        line
        for raw in path.read_text(encoding="utf-8").splitlines()
        if (line := raw.strip()) and not line.startswith("#")
    ]


def is_ignored(relative: str, patterns: list[str]) -> bool:
    """Return whether a repository-relative path matches an exclusion pattern."""
    return any(fnmatch.fnmatchcase(relative, pattern) for pattern in patterns)


def is_excluded_source(path: Path, repo_root: Path) -> bool:
    """Return whether a source file is an agent entrypoint or local config."""
    relative = path.relative_to(repo_root)
    if is_excluded_entrypoint_name(relative.name):
        return True
    return any(
        part.casefold() in EXCLUDED_DIRECTORY_NAMES for part in relative.parts[:-1]
    )


def _source_tree_files(root: Path, repo_root: Path) -> list[Path]:
    """Collect regular files from a shipped tree without following symlinks."""
    if root.is_symlink():
        raise ValueError(f"Symlinked package source root is not allowed: {root}")
    if not root.is_dir():
        return []

    paths: list[Path] = []
    for path in root.rglob("*"):
        if path.is_symlink():
            relative = path.relative_to(repo_root).as_posix()
            raise ValueError(f"Symlinked package source is not allowed: {relative}")
        if path.is_file() and not is_excluded_source(path, repo_root):
            paths.append(path)
    return paths


def is_safe_member_path(name: str) -> bool:
    """Return whether an archive member is safe on both POSIX and Windows."""
    if not name or "\\" in name:
        return False
    posix_path = PurePosixPath(name)
    windows_path = PureWindowsPath(name)
    return (
        not posix_path.is_absolute()
        and not windows_path.is_absolute()
        and not windows_path.drive
        and ".." not in posix_path.parts
        and all(part == part.rstrip(" .") for part in windows_path.parts)
    )


def source_paths(repo_root: Path, *, include_plugin: bool) -> list[Path]:
    """Return exactly the files the package builder is allowed to ship."""
    paths: list[Path] = []
    for name in CORE_FILES:
        candidate = repo_root / name
        if candidate.is_symlink():
            raise ValueError(f"Symlinked package source is not allowed: {name}")
        if candidate.is_file():
            paths.append(candidate)

    paths.extend(_source_tree_files(repo_root / "skills", repo_root))

    if include_plugin:
        paths.extend(_source_tree_files(repo_root / ".claude-plugin", repo_root))

    return sorted(set(paths))


def _validate_skill_member(relative: str) -> None:
    """Require shipped knowledge members to be visible Markdown content only."""
    parts = PurePosixPath(relative).parts
    hidden_parts = tuple(part for part in parts[1:] if part.startswith("."))
    if hidden_parts:
        raise ValueError(f"Hidden paths are not allowed in shipped skills: {relative}")
    if PurePosixPath(relative).suffix.casefold() != ".md":
        raise ValueError(f"Only Markdown files may ship from skills/: {relative}")


def source_members(repo_root: Path, *, include_plugin: bool) -> set[str]:
    """Return the canonical set of members allowed in a shipped artifact."""
    patterns = load_distignore(repo_root)
    members: set[str] = set()
    paths = source_paths(repo_root, include_plugin=include_plugin)
    skill_source_count = sum(
        path.relative_to(repo_root).as_posix().startswith("skills/") for path in paths
    )
    for path in paths:
        relative = path.relative_to(repo_root).as_posix()
        if is_ignored(relative, patterns):
            continue
        if relative.startswith("skills/"):
            _validate_skill_member(relative)
        if not is_safe_member_path(relative):
            raise ValueError(f"Unsafe package source path: {relative}")
        members.add(relative)

    shipped_skill_count = sum(name.startswith("skills/") for name in members)
    if skill_source_count and not shipped_skill_count:
        raise ValueError(".distignore excludes every source file under skills/")
    return members
