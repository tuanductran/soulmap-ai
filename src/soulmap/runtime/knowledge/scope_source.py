"""Load language-isolated scope classification keyword packs from Markdown."""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache
from typing import cast

from soulmap.runtime.io.markdown import markdown_without_code_blocks
from soulmap.runtime.knowledge.labels import SCOPE_CATEGORY_NAMES, map_label
from soulmap.runtime.knowledge.runtime_registry import runtime_skill_path

_CONTRACT_HEADING = "Scope policy"
_LANGUAGE_HEADINGS = {
    "en": "English",
    "vi": "Vietnamese",
    "es": "Spanish",
    "fr": "French",
    "zh": "Chinese",
}
_EXPECTED_PACKS = {
    "Whitelist tier 1": "WHITELIST_TIER1",
    "Whitelist tier 2": "WHITELIST_TIER2",
    "Blacklist layer 1": "BLACKLIST_LAYER1",
    "Prohibited blacklist": "BLACKLIST_PROHIBITED",
}


@dataclass(frozen=True, slots=True)
class ScopeRules:
    """Executable scope keyword packs for one or more authored languages."""

    language: str | None
    whitelist_tier1: dict[str, tuple[str, ...]]
    whitelist_tier2: dict[str, tuple[str, ...]]
    blacklist_layer1: dict[str, tuple[str, ...]]
    blacklist_prohibited: dict[str, tuple[str, ...]]


def _contract_body(text: str) -> str:
    text = markdown_without_code_blocks(text)
    match = re.search(
        rf"^## {re.escape(_CONTRACT_HEADING)}\s*$",
        text,
        re.MULTILINE,
    )
    if match is None:
        raise ValueError("Scope policy is missing.")
    start = match.end()
    next_heading = re.search(r"^##\s+", text[start:], re.MULTILINE)
    end = start + next_heading.start() if next_heading else len(text)
    return text[start:end]


def _language_heading(language: str) -> tuple[str, str]:
    """Normalize a BCP-47-style tag and resolve its authored heading."""
    if not isinstance(language, str) or not re.fullmatch(
        r"[A-Za-z]{2,8}(?:-[A-Za-z0-9]{1,8})*", language
    ):
        raise ValueError(f"Invalid language tag: {language!r}.")
    primary = language.split("-", 1)[0].casefold()
    heading = _LANGUAGE_HEADINGS.get(primary, primary)
    return primary, heading


def _language_body(body: str, language: str) -> tuple[str, str]:
    """Select exactly one level-three language section without fallback."""
    primary, expected_heading = _language_heading(language)
    body = markdown_without_code_blocks(body)
    lines = body.splitlines()
    matches = [
        index
        for index, line in enumerate(lines)
        if re.fullmatch(r"###\s+.+?\s*", line)
        and line[4:].strip().casefold() == expected_heading.casefold()
    ]
    if not matches:
        raise ValueError(
            f"Scope language section {expected_heading!r} is missing; no fallback is used."
        )
    if len(matches) != 1:
        raise ValueError(f"Scope language section {expected_heading!r} is duplicated.")

    start = matches[0] + 1
    end = len(lines)
    for index in range(start, len(lines)):
        match = re.match(r"^(#{1,6})\s+", lines[index])
        if match and len(match.group(1)) <= 3:
            end = index
            break
    return primary, "\n".join(lines[start:end])


def _literal_config(
    body: str,
    *,
    pack_level: int = 3,
    require_all_packs: bool = True,
) -> dict[str, object]:
    """Parse scope packs; language sections may intentionally cover subsets."""
    if not 1 <= pack_level < 6:
        raise ValueError("Scope pack heading level must be between 1 and 5.")
    body = markdown_without_code_blocks(body)
    pack_re = re.compile(rf"^{'#' * pack_level} (?P<pack>.+?)\s*$", re.MULTILINE)
    group_re = re.compile(
        rf"^{'#' * (pack_level + 1)} (?P<group>.+?)\s*$", re.MULTILINE
    )
    packs = list(pack_re.finditer(body))
    names = {match.group("pack") for match in packs}
    if not packs or not names <= set(_EXPECTED_PACKS):
        raise ValueError(
            "Scope runtime classification packs are incomplete or unknown."
        )
    if require_all_packs and names != set(_EXPECTED_PACKS):
        raise ValueError("Scope runtime classification packs are incomplete.")
    if len(names) != len(packs):
        raise ValueError("Scope runtime classification packs are duplicated.")

    values: dict[str, object] = {}
    for index, pack in enumerate(packs):
        end = packs[index + 1].start() if index + 1 < len(packs) else len(body)
        pack_body = body[pack.end() : end]
        groups = list(group_re.finditer(pack_body))
        if not groups:
            raise ValueError(f"Scope pack {pack.group('pack')} has no categories.")
        parsed: dict[str, list[str]] = {}
        for group_index, group in enumerate(groups):
            group_end = (
                groups[group_index + 1].start()
                if group_index + 1 < len(groups)
                else len(pack_body)
            )
            phrases = re.findall(r'"([^"]+)"', pack_body[group.end() : group_end])
            if not phrases or any(not phrase.strip() for phrase in phrases):
                raise ValueError(f"Scope category {group.group('group')} is empty.")
            category = map_label(
                group.group("group"), SCOPE_CATEGORY_NAMES, "Scope category"
            )
            if category in parsed:
                raise ValueError(
                    f"Scope category {group.group('group')} is duplicated."
                )
            parsed[category] = phrases
        values[_EXPECTED_PACKS[pack.group("pack")]] = parsed
    return values


def _freeze(value: dict[str, list[str]]) -> dict[str, tuple[str, ...]]:
    return {category: tuple(keywords) for category, keywords in value.items()}


def _authored_languages(body: str) -> tuple[str, ...]:
    """Return supported locale tags whose level-three sections are authored."""
    headings = {
        line[4:].strip().casefold()
        for line in body.splitlines()
        if re.fullmatch(r"###\s+.+?\s*", line)
    }
    return tuple(
        language
        for language, heading in _LANGUAGE_HEADINGS.items()
        if heading.casefold() in headings
    )


def _rules_for_language(body: str, language: str) -> ScopeRules:
    """Parse one authored language section into executable scope rules."""
    primary, localized_body = _language_body(body, language)
    values = _literal_config(
        localized_body,
        pack_level=4,
        require_all_packs=primary == "en",
    )
    return ScopeRules(
        language=primary,
        whitelist_tier1=_freeze(
            cast(dict[str, list[str]], values.get("WHITELIST_TIER1", {}))
        ),
        whitelist_tier2=_freeze(
            cast(dict[str, list[str]], values.get("WHITELIST_TIER2", {}))
        ),
        blacklist_layer1=_freeze(
            cast(dict[str, list[str]], values.get("BLACKLIST_LAYER1", {}))
        ),
        blacklist_prohibited=_freeze(
            cast(dict[str, list[str]], values.get("BLACKLIST_PROHIBITED", {}))
        ),
    )


def _merge_packs(
    packs: tuple[dict[str, tuple[str, ...]], ...],
) -> dict[str, tuple[str, ...]]:
    """Combine category phrases in authored order without duplicate entries."""
    merged: dict[str, tuple[str, ...]] = {}
    for pack in packs:
        for category, phrases in pack.items():
            merged[category] = tuple(
                dict.fromkeys((*merged.get(category, ()), *phrases))
            )
    return merged


@lru_cache(maxsize=16)
def load_scope_rules(language: str | None = None) -> ScopeRules:
    """Read scope policy from shipped Markdown for an explicit or omitted locale.

    An explicit tag selects only its authored section. Omission combines all
    supported authored sections to preserve safety coverage for legacy callers
    that do not provide locale. Unsupported explicit tags still raise rather
    than silently borrowing phrases from another language.
    """
    path = runtime_skill_path("scope-classification")
    body = _contract_body(path.read_text(encoding="utf-8"))
    if language is not None:
        return _rules_for_language(body, language)

    languages = _authored_languages(body)
    if not languages:
        raise ValueError("Scope policy has no recognized language sections.")
    localized_rules = tuple(_rules_for_language(body, item) for item in languages)
    return ScopeRules(
        language=None,
        whitelist_tier1=_merge_packs(
            tuple(rules.whitelist_tier1 for rules in localized_rules)
        ),
        whitelist_tier2=_merge_packs(
            tuple(rules.whitelist_tier2 for rules in localized_rules)
        ),
        blacklist_layer1=_merge_packs(
            tuple(rules.blacklist_layer1 for rules in localized_rules)
        ),
        blacklist_prohibited=_merge_packs(
            tuple(rules.blacklist_prohibited for rules in localized_rules)
        ),
    )
