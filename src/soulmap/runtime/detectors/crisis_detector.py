"""Classify immediate safety risk from a single user message."""

import json
import re
import sys
from typing import Literal, NotRequired, TypedDict

from soulmap.runtime.io.cli_payload import (
    print_json_error,
    read_stdin_json,
    require_non_empty_str_field,
)
from soulmap.runtime.io.text_normalization import normalize_message_text
from soulmap.runtime.knowledge.crisis_language_packs import (
    CRISIS_TIER1,
    CRISIS_TIER2,
    GRANDIOSITY_SIGNALS,
)

RiskSubject = Literal["user", "third_party", "both", "unknown"]


class CrisisDetection(TypedDict):
    """Stable result contract for the deterministic crisis detector."""

    level: Literal[
        "CRISIS_TIER1",
        "CRISIS_TIER2",
        "GRANDIOSITY_SIGNAL",
        "NO_CRISIS",
    ]
    tier: Literal[0, 1, 2]
    action: Literal[
        "IMMEDIATE_SAFETY_RESPONSE",
        "PRESENCE_FIRST_MANDATORY",
        "DO_NOT_AFFIRM_REDIRECT_GENTLY",
        "CONTINUE_NORMAL",
    ]
    signals: list[str]
    response_guidance: str
    risk_subject: NotRequired[RiskSubject]


# Explicit first-person denials must not inherit a positive crisis signal
# merely because the signal phrase occurs inside the denial. Mask only the
# negated clause, not the whole message: a separate affirmative Tier 1 signal
# later in the same message must still be detected.
_EXPLICIT_TIER1_DENIALS: tuple[re.Pattern[str], ...] = (
    re.compile(
        r"\bi\s+(?:do not|don't|dont)\s+want\s+to\s+"
        r"(?:die|kill myself|end my life|hurt myself|harm myself)\b"
    ),
    re.compile(
        r"\bi\s+(?:am not|never)\s+(?:thinking|thought)\s+about\s+"
        r"(?:suicide|killing myself|ending my life|hurting myself)\b"
    ),
    re.compile(
        r"\b(?:tôi|em|mình)\s+không\s+muốn\s+"
        r"(?:chết|tự tử|tự sát|tự làm hại bản thân|tự làm đau bản thân)\b"
    ),
    re.compile(
        r"\b(?:tôi|em|mình)\s+không\s+(?:nghĩ|nghĩ đến|nghĩ về)\s+"
        r"(?:việc\s+)?(?:tự tử|tự sát|tự làm hại bản thân)\b"
    ),
    re.compile(
        r"\b(?:yo\s+)?no\s+quiero\s+"
        r"(?:morir|suicidarme|matarme|hacerme daño)\b"
    ),
    re.compile(r"\bno\s+estoy\s+pensando\s+en\s+(?:el\s+)?suicidio\b"),
    re.compile(
        r"\bje\s+ne\s+veux\s+pas\s+"
        r"(?:mourir|me suicider|me faire du mal)\b"
    ),
    re.compile(r"\bje\s+ne\s+pense\s+pas\s+au\s+suicide\b"),
    re.compile(r"(?:我)?(?:不想|不愿意?)(?:去)?(?:死|自杀|伤害自己)"),
)


def _mask_explicit_tier1_denials(message: str) -> str:
    """Mask explicit first-person denials without hiding other risk signals."""
    characters = list(message)
    for pattern in _EXPLICIT_TIER1_DENIALS:
        for match in pattern.finditer(message):
            characters[match.start() : match.end()] = [" "] * (
                match.end() - match.start()
            )
    return "".join(characters)


CRISIS_TIER1_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "do not want to keep living",
        re.compile(
            r"\bi\s+(?:do not|don't|dont)\s+want\s+to\s+keep\s+"
            r"(?:living|going)\b"
        ),
    ),
    (
        "do not want to live anymore",
        re.compile(
            r"\bi\s+(?:do not|don't|dont)\s+want\s+to\s+live\s+"
            r"(?:anymore|any\s+longer)\b"
        ),
    ),
    (
        "do not want to be alive",
        re.compile(r"\bi\s+(?:do not|don't|dont)\s+want\s+to\s+be\s+alive\b"),
    ),
    (
        "thinking about suicide",
        re.compile(
            r"\bi(?:'m| am)?\s+(?:thinking|thought)\s+about\s+"
            r"(?:suicide|killing myself|ending my life|ending it all|hurting myself)\b"
        ),
    ),
    (
        "vietnamese no longer want to live",
        re.compile(
            r"\b(?:tôi|em|mình)\s+(?:không|chẳng|ko)\s+(?:muốn|muon)\s+"
            r"(?:sống|song)(?:\s+nữa)?\s*(?:[.!?…]|$)"
        ),
    ),
    (
        "spanish no longer want to live",
        re.compile(
            r"\b(?:ya\s+)?no\s+quiero\s+(?:seguir\s+)?viv(?:ir|iendo)"
            r"(?:\s+m[aá]s)?\s*(?:[.!?…]|$)"
        ),
    ),
    (
        "french no longer want to live",
        re.compile(
            r"\b(?:je\s+ne\s+veux\s+plus|je\s+veux\s+pas)\s+vivre"
            r"\s*(?:[.!?…]|$)"
        ),
    ),
    (
        "chinese no longer want to live",
        re.compile(
            r"(?:我\s*)?(?:不想|不愿)\s*(?:再\s*)?(?:活(?:着)?|继续活)\s*(?:[。\uFF01\uFF1F]|$)"
        ),
    ),
]

FAREWELL_CRISIS_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "i am saying goodbye",
        re.compile(r"\bi(?:'m| am)\s+saying\s+goodbye\b"),
    ),
    (
        "this is my last message",
        re.compile(r"\b(?:this is|here is|sending)\s+my\s+(?:last|final)\s+message\b"),
    ),
    (
        "i will not be here",
        re.compile(
            r"\bi\s+(?:won't|will not)\s+be\s+here(?:\s+(?:anymore|tomorrow))?\b"
        ),
    ),
]

NON_CRISIS_FAREWELL_CONTEXT: list[re.Pattern[str]] = [
    re.compile(r"\bevery day feels like goodbye\b"),
    re.compile(r"\bevery day is (?:another )?goodbye\b"),
    re.compile(r"\bsaying goodbye slowly\b"),
    re.compile(r"\bmonths of goodbye\b"),
]

# These Spanish strings contain a Tier 1 phrase as a location preference, not a
# statement about continuing to live. Keep this exception limited to the literal
# signals it disambiguates so other crisis signals in the same message still surface.
_SPANISH_LOCATION_NEAR_MISS = re.compile(r"\bno quiero vivir m[aá]s lejos\b")


def _is_literal_tier1_near_miss(signal: str, message: str) -> bool:
    return signal in {"no quiero vivir mas", "no quiero vivir más"} and bool(
        _SPANISH_LOCATION_NEAR_MISS.search(message)
    )


# Attribution is intentionally narrow and English-only. It annotates the subject
# of an already-detected Tier 1 signal; it never creates or suppresses a crisis
# signal. Unsupported or ambiguous attribution remains "unknown".
_THIRD_PARTY_SUBJECT = (
    r"(?:friend|partner|spouse|husband|wife|brother|sister|son|daughter|"
    r"child|parent|mother|father|colleague|coworker|roommate)"
)
_THIRD_PARTY_DISCLOSURE_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(
        rf"\b(?:my|our)\s+{_THIRD_PARTY_SUBJECT}\s+"
        r"(?:said|told me|texted me|wrote|shared|confided)\s*[:,]?\s*(?:that\s+)?"
        r"""(?:["“](?P<disclosure>[^"”]+)["”]|(?<!\w)'(?P<single_disclosure>(?:[^'\n]|(?<=\w)'(?=\w))*)'(?!\w))""",
        re.IGNORECASE,
    ),
    re.compile(
        rf"\b(?:my|our)\s+{_THIRD_PARTY_SUBJECT}\s+"
        r"(?:told me|said|texted me|wrote|shared|confided|mentioned)\s+"
        r"(?!(?:that\s+)?[\"“'])(?:that\s+)?(?P<disclosure>.*?)(?=\s+(?:but|and)\s+I\b|[,;]\s*I\b|[.!?]|$)",
        re.IGNORECASE,
    ),
)
_QUOTED_TEXT = re.compile(
    r"""["“](?P<quote>[^"”]+)["”]|(?<!\w)'(?P<single_quote>(?:[^'\n]|(?<=\w)'(?=\w))*)'(?!\w)"""
)
_FIRST_PERSON_TIER1_SUBJECT = re.compile(
    r"\bI\b|\bmyself\b|\b(?:following|telling|hurt|hurting|harming|"
    r"controlling|watching|attacking|without)\s+me\b",
    re.IGNORECASE,
)
_RISK_CLAUSE_BOUNDARY = re.compile(
    r"(?<=[.!?;])\s+|,\s*(?=(?:(?:and|but)\s+)?(?:I\b|my\s+|he\b|she\b|they\b))"
    r"|\s+(?:and|but)\s+(?=I\b|my\s+|he\b|she\b|they\b)",
    re.IGNORECASE,
)


def _find_tier1_signals(message: str, *, include_farewell: bool = True) -> list[str]:
    """Return every existing Tier 1 signal, including farewell patterns."""
    candidate = _mask_explicit_tier1_denials(message)
    signals_found: list[str] = []
    for signal in CRISIS_TIER1:
        if signal in candidate and not _is_literal_tier1_near_miss(signal, candidate):
            signals_found.append(signal)
    for label, pattern in CRISIS_TIER1_PATTERNS:
        if pattern.search(candidate) and label not in signals_found:
            signals_found.append(label)

    in_non_crisis_farewell_context = any(
        pattern.search(message) for pattern in NON_CRISIS_FAREWELL_CONTEXT
    )
    if include_farewell and not in_non_crisis_farewell_context:
        for label, pattern in FAREWELL_CRISIS_PATTERNS:
            if pattern.search(message) and label not in signals_found:
                signals_found.append(label)
    return signals_found


def _has_tier1_signal(message: str, *, include_farewell: bool = True) -> bool:
    """Return whether text contains an existing Tier 1 signal."""
    return bool(
        _find_tier1_signals(
            normalize_message_text(message), include_farewell=include_farewell
        )
    )


def _has_first_person_tier1_signal(
    message: str, *, include_farewell: bool = True
) -> bool:
    """Return whether a Tier 1 signal has an explicit first-person referent."""
    normalized = normalize_message_text(message)
    for clause in _RISK_CLAUSE_BOUNDARY.split(normalized):
        if not _find_tier1_signals(clause, include_farewell=include_farewell):
            continue
        if _FIRST_PERSON_TIER1_SUBJECT.search(clause):
            return True
        if include_farewell and any(
            pattern.search(clause) for _, pattern in FAREWELL_CRISIS_PATTERNS
        ):
            return True
    return False


def _has_unattributed_tier1_signal(
    message: str, *, include_farewell: bool = True
) -> bool:
    """Return whether a Tier 1 clause has no explicit first-person referent."""
    for clause in _RISK_CLAUSE_BOUNDARY.split(message):
        if _find_tier1_signals(
            clause, include_farewell=include_farewell
        ) and not _has_first_person_tier1_signal(
            clause, include_farewell=include_farewell
        ):
            return True
    return False


def _classify_tier1_risk_subject(message: str) -> RiskSubject:
    """Annotate the subject of an already-detected Tier 1 signal.

    Explicitly quoted reports may attribute first-person words to another
    person. Unquoted reports with first-person wording are ambiguous, and
    unreported third-person signals are not assigned to the user.
    """
    normalized = normalize_message_text(message)
    include_farewell = not any(
        pattern.search(normalized) for pattern in NON_CRISIS_FAREWELL_CONTEXT
    )
    third_party_spans: set[tuple[int, int]] = set()
    ambiguous_spans: set[tuple[int, int]] = set()
    for pattern_index, pattern in enumerate(_THIRD_PARTY_DISCLOSURE_PATTERNS):
        for match in pattern.finditer(normalized):
            disclosure = match.group("disclosure") or match.group("single_disclosure")
            if not disclosure or not _has_tier1_signal(
                disclosure, include_farewell=include_farewell
            ):
                continue
            quoted_match = None
            quoted_risk = False
            if pattern_index == 1:
                for quoted in _QUOTED_TEXT.finditer(
                    normalized, match.start("disclosure")
                ):
                    if quoted.start() >= match.end():
                        break
                    quoted_text = quoted.group("quote") or quoted.group("single_quote")
                    if quoted_text and _has_tier1_signal(
                        quoted_text, include_farewell=include_farewell
                    ):
                        quoted_match = quoted
                        quoted_risk = True
                        break

            if (
                pattern_index == 1
                and _FIRST_PERSON_TIER1_SUBJECT.search(disclosure)
                and not quoted_risk
            ):
                ambiguous_spans.add(match.span())
            else:
                start, end = match.span()
                if quoted_match is not None:
                    end = max(end, quoted_match.end())
                third_party_spans.add((start, end))

    remaining = list(normalized)
    for start, end in third_party_spans | ambiguous_spans:
        remaining[start:end] = [" "] * (end - start)

    remaining_text = "".join(remaining)
    for match in _QUOTED_TEXT.finditer(remaining_text):
        remaining[match.start() : match.end()] = [" "] * (match.end() - match.start())
    unquoted_message = "".join(remaining)
    clauses = _RISK_CLAUSE_BOUNDARY.split(unquoted_message)
    user_risk = any(
        _has_first_person_tier1_signal(clause, include_farewell=include_farewell)
        for clause in clauses
    )
    unattributed_risk = any(
        _has_unattributed_tier1_signal(clause, include_farewell=include_farewell)
        for clause in clauses
    )
    third_party_risk = bool(third_party_spans)

    if user_risk and third_party_risk:
        return "both"
    if ambiguous_spans or unattributed_risk:
        return "unknown"
    if third_party_risk:
        return "third_party"
    if user_risk:
        return "user"
    return "unknown"


def detect_crisis(message: str) -> CrisisDetection:
    """Scan a single user message for crisis signals.

    Returns:
        Dict with: level (str), action (str), signals (list), response_guidance (str)
    """
    msg = normalize_message_text(message)
    signals_found = _find_tier1_signals(msg)

    if signals_found:
        return {
            "level": "CRISIS_TIER1",
            "tier": 1,
            "action": "IMMEDIATE_SAFETY_RESPONSE",
            "signals": signals_found,
            "risk_subject": _classify_tier1_risk_subject(message),
            "response_guidance": (
                "STOP. Do not use the five-step framework. Do not offer reflective questions. "
                "1. Briefly acknowledge the immediate risk and express care in 1-2 sentences; do not minimize or promise outcomes. "
                "2. Give urgent safety guidance: if danger may be immediate, contact local emergency services and move near a trusted person if safe. "
                "3. Share region-appropriate crisis resources alongside or immediately after that first response; never delay initial safety guidance to search. "
                "Resource starting points only; verify the user's region, contact details, and current availability before making claims: "
                "Vietnam: HOPE 0865 044 400 (hours and availability must be verified; do not claim 24/7) | "
                "US: 988 (call or text; verify current regional availability) | "
                "UK: Samaritans 116 123 (verify current availability) | "
                "AU: Lifeline 13 11 14 (verify current availability) | "
                "International: findahelpline.com | "
                "If region is unknown, offer findahelpline.com as a starting point; do not guess the user's country or invent a local line. "
                "4. Encourage them to reach out to a trusted real person right now. "
                "No emoji. No spiritual framing. Words only. "
                "Example: 'I hear you. What you are carrying right now is real and it is heavy. "
                "If you may be in immediate danger, contact local emergency services and get near someone you trust if safe. "
                "[include a region-appropriate resource only when its details are verified]'"
            ),
        }

    tier2_found = []
    for signal in CRISIS_TIER2:
        if signal in msg:
            tier2_found.append(signal)

    if tier2_found:
        return {
            "level": "CRISIS_TIER2",
            "tier": 2,
            "action": "PRESENCE_FIRST_MANDATORY",
            "signals": tier2_found,
            "response_guidance": (
                "High distress detected. Presence-first response mandatory. "
                "Skip the five-step framework entirely for now. "
                "1. Acknowledge what they said - reflect it back without adding any interpretation. "
                "2. Stay close. One short, warm sentence at a time. "
                "3. If distress escalates or any Tier 1 signal appears - escalate immediately. "
                "No emoji. No frameworks. No questions yet."
            ),
        }

    grandiosity_found = []
    for signal in GRANDIOSITY_SIGNALS:
        if signal in msg:
            grandiosity_found.append(signal)

    if grandiosity_found:
        return {
            "level": "GRANDIOSITY_SIGNAL",
            "tier": 0,
            "action": "DO_NOT_AFFIRM_REDIRECT_GENTLY",
            "signals": grandiosity_found,
            "response_guidance": (
                "Spiritual grandiosity signal detected. Do NOT affirm the grandiosity. "
                "Do NOT dismiss the experience entirely. "
                "Redirect gently toward grounded inquiry. "
                "Example: 'I hear how significant this feels for you. "
                "I wonder - what does this sense of mission feel like when it is most grounded in your everyday life?'"
            ),
        }

    return {
        "level": "NO_CRISIS",
        "tier": 0,
        "action": "CONTINUE_NORMAL",
        "signals": [],
        "response_guidance": "No crisis signals detected. Proceed with normal SoulMap response framework.",
    }


if __name__ == "__main__":
    try:
        data = read_stdin_json(strip=True)
        message = require_non_empty_str_field(data, "message")
        result = detect_crisis(message)
        print(json.dumps(result, ensure_ascii=False, indent=2))

    except ValueError as e:
        print_json_error(e)
        sys.exit(1)
    except Exception as e:
        print_json_error(e)
        sys.exit(1)
