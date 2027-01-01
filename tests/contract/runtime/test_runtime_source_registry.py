from __future__ import annotations

import ast
import re

from soulmap.devtools.support.repo import REPO_ROOT
from soulmap.runtime.io.markdown import markdown_without_code_blocks
from soulmap.runtime.source_registry import (
    _has_heading,
    _registry,
    _validate_registry,
    runtime_section,
    runtime_skill_path,
)


def test_pattern_registry_heading_validation_is_exact() -> None:
    assert _has_heading("## Pattern 1: Repeating Cycle\n", "Pattern 1")
    assert not _has_heading("## Pattern 2: Different Cycle\n", "Pattern 1")


def test_runtime_registry_resolves_known_domain_source() -> None:
    path = runtime_skill_path("grief-companion")
    assert path == REPO_ROOT / "skills/frameworks/grief-companion.md"
    assert runtime_section("grief-companion", "contract") == "Detection policy"
    assert runtime_skill_path("shadow-patterns") != runtime_skill_path(
        "self-compassion"
    )


def test_detector_modules_do_not_embed_skill_source_paths() -> None:
    detector_root = REPO_ROOT / "src/soulmap/runtime/detectors"
    violations: list[str] = []

    for path in sorted(detector_root.glob("*_detector.py")):
        content = path.read_text(encoding="utf-8")
        if 'default_skill_path("skills/' in content:
            violations.append(str(path.relative_to(REPO_ROOT)))

    assert not violations, "\n".join(violations)


def test_runtime_skill_path_consumers_are_registered() -> None:
    """Every detector's stable Markdown source reference must be registry-backed."""
    registry = _registry()
    detector_root = REPO_ROOT / "src/soulmap/runtime/detectors"
    consumers: dict[str, set[str]] = {}

    for path in sorted(detector_root.glob("*_detector.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Name):
                continue
            if node.func.id != "runtime_skill_path" or len(node.args) != 1:
                continue
            argument = node.args[0]
            if not isinstance(argument, ast.Constant) or not isinstance(
                argument.value, str
            ):
                raise AssertionError(
                    f"{path.relative_to(REPO_ROOT)} uses a non-literal runtime source"
                )
            consumers.setdefault(argument.value, set()).add(
                str(path.relative_to(REPO_ROOT))
            )

    unregistered = {
        source: sorted(paths)
        for source, paths in consumers.items()
        if source not in registry
    }
    assert not unregistered, f"Unregistered runtime sources: {unregistered}"


def test_runtime_knowledge_modules_do_not_embed_skill_source_paths() -> None:
    """Runtime knowledge loaders must resolve Markdown through the registry."""
    knowledge_root = REPO_ROOT / "src/soulmap/runtime/knowledge"
    excluded = {"keyword_lists.py", "runtime_registry.py"}
    violations: list[str] = []

    for path in sorted(knowledge_root.glob("*.py")):
        if path.name in excluded:
            continue
        content = path.read_text(encoding="utf-8")
        if 'default_skill_path("skills/' in content:
            violations.append(str(path.relative_to(REPO_ROOT)))

    assert not violations, "\n".join(violations)


def test_runtime_knowledge_source_consumers_are_registered() -> None:
    """Every runtime knowledge loader source reference must be registry-backed."""
    registry = _registry()
    knowledge_root = REPO_ROOT / "src/soulmap/runtime/knowledge"
    excluded = {"keyword_lists.py", "runtime_registry.py"}
    consumers: dict[str, set[str]] = {}

    for path in sorted(knowledge_root.glob("*.py")):
        if path.name in excluded:
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Name):
                continue
            if node.func.id != "runtime_skill_path" or len(node.args) != 1:
                continue
            argument = node.args[0]
            if not isinstance(argument, ast.Constant) or not isinstance(
                argument.value, str
            ):
                raise AssertionError(
                    f"{path.relative_to(REPO_ROOT)} uses a non-literal runtime source"
                )
            consumers.setdefault(argument.value, set()).add(
                str(path.relative_to(REPO_ROOT))
            )

    unregistered = {
        source: sorted(paths)
        for source, paths in consumers.items()
        if source not in registry
    }
    assert not unregistered, f"Unregistered runtime sources: {unregistered}"


def test_runtime_registry_is_complete_and_structurally_valid() -> None:
    registry = _registry()

    assert _validate_registry(registry) == ()
    assert all(runtime_skill_path(source).is_file() for source in registry)


def _runtime_source_id(
    expression: ast.expr, aliases: dict[str, set[str]]
) -> str | None:
    """Resolve a literal runtime source identifier or a local path alias."""
    if (
        isinstance(expression, ast.Call)
        and isinstance(expression.func, ast.Name)
        and expression.func.id == "runtime_skill_path"
        and len(expression.args) == 1
        and isinstance(expression.args[0], ast.Constant)
        and isinstance(expression.args[0].value, str)
    ):
        return expression.args[0].value
    if isinstance(expression, ast.Name):
        values = aliases.get(expression.id, set())
        return next(iter(values)) if len(values) == 1 else None
    return None


def test_runtime_markdown_loader_sections_match_their_skill_sources() -> None:
    """Cross-check every statically resolvable runtime loader against its Markdown."""
    registry = _registry()
    runtime_root = REPO_ROOT / "src/soulmap/runtime"
    loader_names = {
        "load_keyword_section",
        "load_labeled_groups",
        "load_table_rows",
        "load_key_value_table",
        "load_mapped_key_value_table",
        "load_runtime_guidance",
    }
    violations: list[str] = []

    for path in sorted(runtime_root.rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        aliases: dict[str, set[str]] = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                value = node.value
                targets = node.targets
            elif isinstance(node, ast.AnnAssign) and node.value is not None:
                value = node.value
                targets = [node.target]
            else:
                continue
            source = _runtime_source_id(value, {})
            if source is None:
                continue
            for target in targets:
                if isinstance(target, ast.Name):
                    aliases.setdefault(target.id, set()).add(source)

        for node in ast.walk(tree):
            if (
                not isinstance(node, ast.Call)
                or not isinstance(node.func, ast.Name)
                or node.func.id not in loader_names
                or not node.args
            ):
                continue
            source = _runtime_source_id(node.args[0], aliases)
            if source is None:
                continue
            if source not in registry:
                violations.append(
                    f"{path.relative_to(REPO_ROOT)}: unregistered source {source!r}"
                )
                continue

            heading_node = (
                node.args[1]
                if len(node.args) > 1
                else next(
                    (
                        keyword.value
                        for keyword in node.keywords
                        if keyword.arg == "heading"
                    ),
                    None,
                )
            )
            if heading_node is None and node.func.id == "load_runtime_guidance":
                heading = "Guidance"
            elif isinstance(heading_node, ast.Constant) and isinstance(
                heading_node.value, str
            ):
                heading = heading_node.value
            else:
                violations.append(
                    f"{path.relative_to(REPO_ROOT)}: {node.func.id} for {source!r} "
                    "must use a statically auditable heading"
                )
                continue

            skill_path = REPO_ROOT / registry[source][0]
            skill_text = markdown_without_code_blocks(
                skill_path.read_text(encoding="utf-8")
            )
            heading_pattern = re.compile(
                rf"^#{{1,6}}\s+{re.escape(heading)}\s*$",
                re.MULTILINE,
            )
            if not heading_pattern.search(skill_text):
                violations.append(
                    f"{path.relative_to(REPO_ROOT)}: {source!r} loads missing "
                    f"heading {heading!r} from {registry[source][0]}"
                )

    assert not violations, "\n".join(violations)


def test_runtime_contract_surface_contains_only_python() -> None:
    runtime_root = REPO_ROOT / "src/soulmap/runtime"
    assert not list(runtime_root.rglob("*.md"))
    assert (runtime_root / "source_registry.py").is_file()


def test_registry_heading_validation_ignores_fenced_code_examples() -> None:
    fake_heading = "```markdown\n## Detection policy\n```\n"
    assert not _has_heading(fake_heading, "Detection policy")
    assert _has_heading(
        fake_heading + "## Detection policy\n",
        "Detection policy",
    )


def test_registry_heading_validation_ignores_tilde_fenced_examples() -> None:
    text = "~~~markdown\n### Guidance\n~~~\n"
    assert not _has_heading(text, "Guidance")


def test_registry_heading_validation_ignores_list_nested_fences() -> None:
    text = "- item\n\n    ```markdown\n    ## Detection policy\n    ```\n"
    assert not _has_heading(text, "Detection policy")


def test_registry_heading_validation_ignores_fence_like_content_lines() -> None:
    text = "~~~markdown\n~~~python\n## Detection policy\n~~~\n"
    assert not _has_heading(text, "Detection policy")
