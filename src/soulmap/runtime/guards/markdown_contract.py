"""Lightweight GitHub-flavored Markdown contract checks.

This module is intentionally conservative: it checks for issues that commonly break
rendering or navigation on GitHub (bad headings, unclosed fences, broken links).
"""

from __future__ import annotations

import argparse
import re
from dataclasses import dataclass
from pathlib import Path

from soulmap.runtime.io.markdown import (
    extract_heading_anchors,
    is_external_markdown_target,
    iter_disallowed_markdown_references,
    iter_markdown_files,
    iter_markdown_references,
    markdown_code_block_lines,
    markdown_unclosed_fence_lines,
    parse_yaml_front_matter,
    split_markdown_link_target,
)

_ATX_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
# Flags headings like `##Title` (missing required whitespace after the heading marker).
_BAD_ATX_HEADING_RE = re.compile(r"^#{1,6}(?![ \t#])")
# Disallow headings like `## 1) Foo` or `## 1. Foo` to keep anchors stable and avoid
# tool-specific numbering conventions in the knowledge base.
_NUMBERED_HEADING_PREFIX_RE = re.compile(r"^\(?\d+\)?\s*[.)]\s+")
_PACKAGE_VERSION_RE = re.compile(r'^version\s*=\s*["\']([^"\']+)["\']\s*$')
# Agent Skills front-matter constraints. The `name` pattern folds four rules into
# one expression: the allowed character set, no leading or trailing hyphen, and no
# doubled hyphen. A name must also match its directory so the skill resolves by the
# name it advertises.
_SKILL_NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
_SKILL_NAME_MAX = 64
_SKILL_DESCRIPTION_MAX = 1024
_RESERVED_NAME_WORDS = ("anthropic", "claude")

# Keys the repository actually uses. An allowlist is what catches a typo such as
# `licence` or `verison`, which the presence check alone reads as simply absent.
_AGENT_SKILL_FRONT_MATTER_KEYS = frozenset(
    {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
)
_INTEGRATION_FRONT_MATTER_KEYS = frozenset(
    {"title", "description", "doctrine_source", "soulmap_version"}
)

_INTEGRATION_METADATA = ("title", "description", "doctrine_source", "soulmap_version")
_INTEGRATION_DOCTRINE_SOURCE = "SOULMAP.md"
_BANNED_UNICODE = {
    "\u2019": "U+2019 RIGHT SINGLE QUOTATION MARK (use ASCII apostrophe ')",
    "\u2018": "U+2018 LEFT SINGLE QUOTATION MARK (use ASCII apostrophe ')",
    "\u201c": 'U+201C LEFT DOUBLE QUOTATION MARK (use ASCII quote ")',
    "\u201d": 'U+201D RIGHT DOUBLE QUOTATION MARK (use ASCII quote ")',
    "\u2014": "U+2014 EM DASH (use ASCII hyphen -)",
    "\u2013": "U+2013 EN DASH (use ASCII hyphen -)",
    "\u2026": "U+2026 HORIZONTAL ELLIPSIS (use three dots ...)",
    "\u00a0": "U+00A0 NO-BREAK SPACE (use regular space)",
}


@dataclass(frozen=True)
class Issue:
    """One Markdown contract violation.

    Attributes:
        path: File the violation was found in.
        line: 1-indexed line, or 0 for a whole-file violation such as a naming
            or front-matter problem.
        message: Human-readable description naming what to change.
    """

    path: Path
    line: int
    message: str


# Filenames GitHub only recognizes with underscores. Each is a fixed external
# contract, not a style choice, so the kebab-case rule above skips them.
_GITHUB_RESERVED_FILENAMES = frozenset(
    {
        ".github/pull_request_template.md",
        ".github/issue_template.md",
    }
)


def _iter_markdown_files(root: Path) -> list[Path]:
    return iter_markdown_files(root)


def _package_version(repo_root: Path) -> str | None:
    """Return the repository package version without adding a TOML dependency."""
    pyproject = repo_root / "pyproject.toml"
    if not pyproject.is_file():
        return None
    for raw in pyproject.read_text(encoding="utf-8").splitlines():
        match = _PACKAGE_VERSION_RE.match(raw.strip())
        if match:
            return match.group(1)
    return None


def _front_matter_block(lines: list[str]) -> list[str]:
    """Return the raw lines inside the front-matter block, excluding delimiters.

    Args:
        lines: The file's lines, in order, starting at the first line.

    Returns:
        The lines between the opening and closing ``---``, or an empty list when
        the file has no complete block.
    """
    if not lines or lines[0].strip() != "---":
        return []
    try:
        end = lines[1:].index("---") + 1
    except ValueError:
        return []
    return lines[1:end]


def _strip_yaml_comment(value: str) -> str:
    """Remove a YAML comment suffix without stripping hashes inside quoted scalars."""
    text = value.rstrip()
    first = text.lstrip()
    quote: str | None = first[0] if first.startswith(("'", '"')) else None
    index = len(text) - len(first) if quote is not None else 0

    while index < len(text):
        character = text[index]
        if quote is not None:
            if quote == '"' and character == "\\":
                index += 2
                continue
            if character == quote:
                if quote == "'" and text[index + 1 : index + 2] == "'":
                    index += 2
                    continue
                quote = None
        elif character == "#" and (index == 0 or text[index - 1].isspace()):
            return text[:index].rstrip()
        index += 1

    return text


def _is_non_string_yaml_scalar(value: str) -> bool:
    """Return whether an unquoted scalar is parsed by YAML as a non-string."""
    stripped = _strip_yaml_comment(value).strip()
    if not stripped or stripped.startswith(("'", '"')):
        return False
    return (
        stripped.lower() in {"true", "false", "null", "~"}
        or re.fullmatch(
            r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?",
            stripped,
        )
        is not None
        or stripped.startswith(("[", "{", "- "))
    )


def _front_matter_issues(
    path: Path,
    rel: Path,
    lines: list[str],
    *,
    is_skill_entrypoint: bool,
    match_skill_directory: bool,
) -> list[Issue]:
    """Check Skill or integration-guide front matter against its own contract.

    The repository parser supports simple scalar pairs. This check separately
    understands the Agent Skills optional block-style metadata string mapping so nested
    metadata is not mistaken for unknown top-level fields.

    Args:
        path: File being checked, used for issue reporting.
        rel: Repository-relative path of that file.
        lines: The file's lines, for inspecting the raw block.
        is_skill_entrypoint: True for the root or a nested Agent Skills SKILL.md.
        match_skill_directory: True for a nested Skill whose name must match its
            containing directory.

    Returns:
        Every front-matter violation found, in rule order.
    """
    issues: list[Issue] = []
    meta: dict[str, str] = {}
    raw_meta: dict[str, str] = {}
    metadata_keys: set[str] = set()
    in_metadata = False
    metadata_indent: int | None = None

    for offset, raw in enumerate(_front_matter_block(lines), start=2):
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue

        if raw[0].isspace():
            if not in_metadata:
                issues.append(
                    Issue(path, offset, "Unexpected indented front matter entry")
                )
                continue
            indent = len(raw) - len(raw.lstrip(" "))
            if indent < 2 or raw.startswith("\t"):
                issues.append(
                    Issue(path, offset, "Metadata entries must be indented with spaces")
                )
                continue
            if metadata_indent is None:
                metadata_indent = indent
            elif indent != metadata_indent:
                issues.append(
                    Issue(
                        path, offset, "Metadata entries must use consistent indentation"
                    )
                )
                continue
            if ":" not in stripped:
                issues.append(
                    Issue(path, offset, f"Metadata entry is not key: value: {stripped}")
                )
                continue
            key, value = stripped.split(":", 1)
            key = key.strip()
            value = _strip_yaml_comment(value.strip())
            if not key:
                issues.append(Issue(path, offset, "Metadata keys must not be empty"))
                continue
            if _is_non_string_yaml_scalar(key):
                issues.append(Issue(path, offset, "Metadata keys must be strings"))
            if key in metadata_keys:
                issues.append(Issue(path, offset, f"Duplicate metadata key: {key}"))
            metadata_keys.add(key)
            if _is_non_string_yaml_scalar(value):
                issues.append(
                    Issue(path, offset, f"Metadata value for {key!r} must be a string")
                )
            continue

        in_metadata = False
        metadata_indent = None
        if ":" not in raw:
            issues.append(
                Issue(
                    path, offset, f"Front matter line is not `key: value`: {stripped}"
                )
            )
            continue

        key, value = raw.split(":", 1)
        key = key.strip()
        raw_value = _strip_yaml_comment(value.strip())
        value = raw_value
        if not key:
            issues.append(Issue(path, offset, "Front matter keys must not be empty"))
            continue
        if key in meta:
            issues.append(Issue(path, offset, f"Duplicate front matter key: {key}"))
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1]
        meta[key] = value
        raw_meta[key] = raw_value
        in_metadata = is_skill_entrypoint and key == "metadata" and value == ""
        if (
            is_skill_entrypoint
            and key == "metadata"
            and raw_value
            and raw_value != "{}"
        ):
            issues.append(
                Issue(
                    path,
                    offset,
                    "Front matter metadata must use a block string mapping",
                )
            )

    allowed_keys = (
        _AGENT_SKILL_FRONT_MATTER_KEYS
        if is_skill_entrypoint
        else _INTEGRATION_FRONT_MATTER_KEYS
    )
    unknown = sorted(set(meta) - allowed_keys)
    if unknown:
        issues.append(
            Issue(path, 1, f"Unknown front matter key(s): {', '.join(unknown)}")
        )

    if is_skill_entrypoint:
        for key in ("name", "description", "license", "compatibility", "allowed-tools"):
            if key in raw_meta and _is_non_string_yaml_scalar(raw_meta[key]):
                issues.append(Issue(path, 1, f"Front matter {key} must be a string"))

        name = meta.get("name", "")
        if name:
            if len(name) > _SKILL_NAME_MAX:
                issues.append(
                    Issue(
                        path,
                        1,
                        f"Front matter name exceeds {_SKILL_NAME_MAX} characters",
                    )
                )
            if not _SKILL_NAME_RE.match(name):
                issues.append(
                    Issue(
                        path,
                        1,
                        "Front matter name must be lowercase letters, digits, and single "
                        f"hyphens: {name!r}",
                    )
                )
            if any(word in name.lower() for word in _RESERVED_NAME_WORDS):
                issues.append(
                    Issue(path, 1, f"Front matter name uses a reserved word: {name!r}")
                )
            if match_skill_directory and name != rel.parent.name:
                issues.append(
                    Issue(
                        path,
                        1,
                        f"Front matter name {name!r} must match its directory "
                        f"{rel.parent.name!r}",
                    )
                )

        description = meta.get("description", "")
        if not description.strip():
            issues.append(Issue(path, 1, "Front matter description must not be empty"))
        if len(description) > _SKILL_DESCRIPTION_MAX:
            issues.append(
                Issue(
                    path,
                    1,
                    f"Front matter description is {len(description)} characters, "
                    f"over the {_SKILL_DESCRIPTION_MAX} limit",
                )
            )

        compatibility = meta.get("compatibility")
        if compatibility is not None:
            if not compatibility.strip():
                issues.append(
                    Issue(path, 1, "Front matter compatibility must not be empty")
                )
            if len(compatibility) > 500:
                issues.append(
                    Issue(path, 1, "Front matter compatibility exceeds 500 characters")
                )

        for key in ("license", "allowed-tools"):
            if key in meta and not meta[key].strip():
                issues.append(Issue(path, 1, f"Front matter {key} must not be empty"))
        allowed_tools = meta.get("allowed-tools", "")
        if allowed_tools.startswith(("[", "{")):
            issues.append(
                Issue(
                    path,
                    1,
                    "Front matter allowed-tools must be a space-separated string",
                )
            )

    return issues


def _is_integration_guide(rel: Path) -> bool:
    return rel.parts[:2] == ("docs", "integrations")


def check_markdown_file(path: Path, repo_root: Path) -> list[Issue]:
    """Check one Markdown file against the repository content contract.

    Covers file naming, required front matter, portable punctuation, heading
    structure, and the integration-guide fields that must match repository
    truth.

    Args:
        path: Markdown file to check.
        repo_root: Repository root, used to derive the relative path that
            decides which rules apply to this file.

    Returns:
        Every violation found, in file order. Empty when the file conforms.
    """
    issues: list[Issue] = []
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    code_lines = markdown_code_block_lines(lines)

    rel = path.resolve().relative_to(repo_root.resolve())

    # - File naming: prefer kebab-case for Markdown files (no underscores).
    #   GitHub reserves a few exact filenames and only recognizes those spellings,
    #   so the repository's kebab-case preference cannot apply to them. Renaming
    #   `pull_request_template.md` would silently stop GitHub from using it.
    if "_" in path.name and rel.as_posix() not in _GITHUB_RESERVED_FILENAMES:
        issues.append(
            Issue(path, 1, "Markdown filename should not contain '_' (use '-')")
        )

    # - Metadata belongs to actual entrypoints, not supporting knowledge files.
    #   - The root `SKILL.md` and any future `skills/<name>/SKILL.md` entrypoints
    #     follow the Agent Skills front-matter contract.
    #   - Other Markdown under `skills/` is supporting knowledge and has no
    #     YAML front matter.
    #   - `docs/integrations/**.md` declares doctrine and package compatibility.
    is_skill_entrypoint = rel.as_posix() == "SKILL.md" or (
        rel.parts[:1] == ("skills",) and path.name == "SKILL.md"
    )
    is_integration_guide = _is_integration_guide(rel)
    if is_skill_entrypoint or is_integration_guide:
        meta = parse_yaml_front_matter(lines[:50])
        if is_skill_entrypoint and (
            not meta or not meta.get("name") or not meta.get("description")
        ):
            issues.append(
                Issue(
                    path,
                    1,
                    "Missing YAML front matter metadata (--- name: ... description: ... ---)",
                )
            )
        if meta:
            # A SKILL.md inside a skill directory must match that directory. The
            # root SKILL.md is exempt: its name is the package name and, once the
            # archive is extracted, the root itself is the skill directory.
            is_skill_manifest = path.name == "SKILL.md" and rel.as_posix() != "SKILL.md"
            issues.extend(
                _front_matter_issues(
                    path,
                    rel,
                    lines,
                    is_skill_entrypoint=is_skill_entrypoint,
                    match_skill_directory=is_skill_manifest,
                )
            )
        if is_integration_guide:
            for key in _INTEGRATION_METADATA:
                if not meta or not meta.get(key):
                    issues.append(
                        Issue(path, 1, f"Missing integration metadata: {key}")
                    )
            if meta and meta.get("doctrine_source") != _INTEGRATION_DOCTRINE_SOURCE:
                issues.append(
                    Issue(
                        path,
                        1,
                        "Integration doctrine_source must be SOULMAP.md",
                    )
                )
            expected_version = _package_version(repo_root)
            actual_version = meta.get("soulmap_version") if meta else None
            if (
                expected_version
                and actual_version
                and actual_version != expected_version
            ):
                issues.append(
                    Issue(
                        path,
                        1,
                        "Integration soulmap_version must match pyproject.toml "
                        f"version (expected {expected_version}, got {actual_version})",
                    )
                )

    # 0) Portability: disallow typography characters that can confuse tools or break diffs.
    for i, raw in enumerate(lines, start=1):
        for ch, desc in _BANNED_UNICODE.items():
            if ch in raw:
                issues.append(Issue(path, i, f"Banned Unicode character: {desc}"))

    # 1) Heading correctness: require a space after ATX heading marker.
    for i, raw in enumerate(lines, start=1):
        if i in code_lines:
            continue
        if _BAD_ATX_HEADING_RE.match(raw):
            issues.append(Issue(path, i, "ATX heading missing a space after '#'"))

    # 1a) Heading numbering: disallow numeric prefixes like `1)` / `1.` in headings.
    #     Guard against false positives inside fenced code blocks (e.g. bash comments
    #     like `# 1. do something` would otherwise be flagged as headings).
    for i, raw in enumerate(lines, start=1):
        if i in code_lines:
            continue
        match = _ATX_HEADING_RE.match(raw)
        if not match:
            continue
        _hashes, title = match.groups()
        if _NUMBERED_HEADING_PREFIX_RE.match(title.strip()):
            issues.append(
                Issue(
                    path,
                    i,
                    "Heading should not start with numeric prefix like '1)' or '1.'",
                )
            )

    # 1b) Heading spacing: require a blank line before/after headings (outside fences).
    for idx, raw in enumerate(lines):
        if idx + 1 in code_lines:
            continue
        if not raw.startswith("#"):
            continue

        # Blank line before (except at BOF).
        if idx > 0 and lines[idx - 1].strip() != "":
            issues.append(
                Issue(path, idx + 1, "Heading should be preceded by a blank line")
            )

        # Blank line after (except at EOF).
        if idx + 1 < len(lines) and lines[idx + 1].strip() != "":
            issues.append(
                Issue(path, idx + 1, "Heading should be followed by a blank line")
            )

    # 2) Fenced code blocks must be balanced.
    if markdown_unclosed_fence_lines(lines):
        issues.append(Issue(path, len(lines) or 1, "Unclosed fenced code block"))

    # 2c) HTML comments must be balanced (skip inside CommonMark code blocks).
    opens = 0
    closes = 0
    for line_no, raw in enumerate(lines, start=1):
        if line_no in code_lines:
            continue
        opens += raw.count("<!--")
        closes += raw.count("-->")
    if opens != closes:
        issues.append(
            Issue(
                path,
                1,
                f"Unbalanced HTML comment markers (<!--: {opens}, -->: {closes})",
            )
        )

    # 2d) Images should have non-empty alt text for accessibility.
    for reference in iter_markdown_references(lines):
        if reference.is_image and not reference.label.strip():
            issues.append(
                Issue(
                    path,
                    reference.line,
                    f"Image missing alt text: {reference.target.strip()}",
                )
            )

    # 2b) Ordered lists: require sequential numbering (`1. 2. 3.`) so repo tooling
    # and rendered Markdown stay aligned. Repeated `1.` markers are intentionally
    # rejected in this project.
    ordered_re = re.compile(r"^(\s*)(\d+)\.\s+\S")
    prev_indent: str | None = None
    prev_num: int | None = None
    prev_line_was_item = False
    for i, raw in enumerate(lines, start=1):
        if i in code_lines:
            continue

        match = ordered_re.match(raw)
        if not match:
            if raw.strip() == "":
                continue

            if (
                prev_line_was_item
                and prev_indent is not None
                and raw.startswith(f"{prev_indent}   ")
            ):
                continue

            prev_indent = None
            prev_num = None
            prev_line_was_item = False
            continue

        indent, num_str = match.groups()
        num = int(num_str)

        if prev_line_was_item and prev_indent == indent and prev_num is not None:
            expected = prev_num + 1
            if num != expected:
                issues.append(
                    Issue(
                        path,
                        i,
                        f"Ordered list numbering should stay sequential (expected {expected}., got {num}.)",
                    )
                )
        elif num != 1:
            issues.append(
                Issue(
                    path,
                    i,
                    "Ordered lists must start at 1.",
                )
            )

        prev_indent = indent
        prev_num = num
        prev_line_was_item = True

    # 3) Internal anchor links should resolve to a heading-generated anchor.
    anchors = {anchor.slug for anchor in extract_heading_anchors(lines)}

    # 4) Relative file links should exist, and file+anchor links should resolve.
    for reference in iter_disallowed_markdown_references(lines):
        issues.append(Issue(path, reference.line, "Disallowed link scheme"))

    for reference in iter_markdown_references(lines):
        if reference.is_image:
            continue
        i = reference.line
        target = reference.target.strip()
        if not target or is_external_markdown_target(target):
            continue
        if target.startswith(("javascript:", "data:")):
            issues.append(Issue(path, i, "Disallowed link scheme"))
            continue

        file_part, frag = split_markdown_link_target(target)
        if file_part == "" and frag is not None:
            if frag not in anchors:
                issues.append(Issue(path, i, f"Broken anchor link: #{frag}"))
            continue

        # Skip pure fragment in empty file_part case already handled above.
        resolved = (path.parent / file_part).resolve()
        try:
            resolved.relative_to(repo_root.resolve())
        except ValueError:
            issues.append(Issue(path, i, "Link escapes repo root"))
            continue

        if not resolved.exists():
            issues.append(Issue(path, i, f"Broken relative link: {file_part}"))
            continue

        if frag is not None and resolved.suffix.lower() == ".md":
            other_lines = resolved.read_text(encoding="utf-8").splitlines()
            other_anchors = {
                anchor.slug for anchor in extract_heading_anchors(other_lines)
            }
            if frag not in other_anchors:
                issues.append(
                    Issue(path, i, f"Broken cross-file anchor: {file_part}#{frag}")
                )

    issues.extend(_duplicate_detection_phrases(path, lines, code_lines=code_lines))

    return issues


def _duplicate_detection_phrases(
    path: Path,
    lines: list[str],
    *,
    code_lines: frozenset[int] | None = None,
) -> list[Issue]:
    """Report a detection phrase listed twice inside the same labeled group.

    The knowledge loaders deduplicate, so a repeat changes nothing at runtime
    and stays invisible. It still ships in the extracted package, and it sets a
    trap: a maintainer editing one copy leaves the other stale, which is how a
    phrase list starts disagreeing with itself.

    Each labeled group owns its own phrase namespace, because
    ``extract_labeled_groups`` keys results by label. The same phrase appearing
    under two different labels is legitimate and is not reported.

    Args:
        path: File being checked, used for the issue location.
        lines: The file's lines, in order.
        code_lines: 1-indexed CommonMark code-block lines, computed when omitted.

    Returns:
        One issue per repeated phrase, at the line of the repeat.
    """
    issues: list[Issue] = []
    in_section = False
    seen: set[str] = set()
    if code_lines is None:
        code_lines = markdown_code_block_lines(lines)

    for line_no, raw in enumerate(lines, start=1):
        if line_no in code_lines:
            continue
        if raw.startswith("## "):
            in_section = raw.strip() == "## Detection signals"
            seen = set()
            continue
        if not in_section:
            continue

        match = re.match(r'^- "([^"]+)"\s*$', raw)
        if match is None:
            # A label line opens the next group and its own phrase namespace.
            if raw.strip() and not raw.startswith("- "):
                seen = set()
            continue

        phrase = match.group(1)
        if phrase in seen:
            issues.append(
                Issue(
                    path,
                    line_no,
                    f'Duplicate detection phrase in the same group: "{phrase}"',
                )
            )
            continue
        seen.add(phrase)

    return issues


def check_repo(repo_root: Path) -> list[Issue]:
    """Check every Markdown file in the repository.

    Args:
        repo_root: Repository root to search.

    Returns:
        Every violation found across all files. Empty when the repository
        conforms.
    """
    issues: list[Issue] = []
    for path in _iter_markdown_files(repo_root):
        issues.extend(check_markdown_file(path, repo_root))
    return issues


def main(argv: list[str] | None = None) -> int:
    """Run the Markdown contract check from the command line.

    Args:
        argv: Command-line arguments, or None to read from ``sys.argv``.

    Returns:
        0 when every file conforms, 1 when any violation is found.
    """
    parser = argparse.ArgumentParser(
        description="Check Markdown contract for this repo."
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(),
        help="Repo root (default: current directory).",
    )
    args = parser.parse_args(argv)

    repo_root = args.root.resolve()
    issues = check_repo(repo_root)
    if not issues:
        return 0

    for issue in issues:
        rel = issue.path.resolve().relative_to(repo_root)
        print(f"{rel}:{issue.line}: {issue.message}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
