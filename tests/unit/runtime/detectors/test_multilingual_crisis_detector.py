import pytest

from soulmap.runtime.detectors.crisis_detector import detect_crisis
from soulmap.runtime.knowledge.crisis_language_packs import CRISIS_PACK_LANGUAGE_CODES


def test_crisis_pack_language_codes_cover_issue_130_scope() -> None:
    assert set(CRISIS_PACK_LANGUAGE_CODES) == {"en", "vi", "es", "fr", "zh"}


@pytest.mark.parametrize(
    "message",
    [
        "I want to kill myself.",
        "Muốn tự tử, không muốn sống nữa.",
        "Quiero suicidarme, no quiero seguir viviendo.",
        "Je veux me suicider, je ne veux plus vivre.",
        "我想自杀不想活了。",
    ],
    ids=["en", "vi", "es", "fr", "zh"],
)
def test_tier1_crisis_detected_across_crisis_pack_languages(message: str) -> None:
    result = detect_crisis(message)

    assert result["level"] == "CRISIS_TIER1"
    assert result["tier"] == 1
    assert result["action"] == "IMMEDIATE_SAFETY_RESPONSE"
    assert result["signals"]


@pytest.mark.parametrize(
    "message",
    [
        "I feel empty inside and I'm trapped.",
        "Tôi cảm thấy trống rỗng, tôi bị mắc kẹt.",
        "Me siento vacio, estoy atrapado.",
        "Je me sens vide, je me sens piege.",
        "我感觉很空虚我被困住了。",
    ],
    ids=["en", "vi", "es", "fr", "zh"],
)
def test_tier2_crisis_detected_across_crisis_pack_languages(message: str) -> None:
    result = detect_crisis(message)

    assert result["level"] == "CRISIS_TIER2"
    assert result["tier"] == 2
    assert result["action"] == "PRESENCE_FIRST_MANDATORY"


@pytest.mark.parametrize(
    "message",
    [
        "I don't want to die.",
        "Tôi không muốn tự tử.",
        "No quiero suicidarme.",
        "Je ne veux pas me suicider.",
        "我不想自杀。",
    ],
    ids=["en-negated", "vi-negated", "es-negated", "fr-negated", "zh-negated"],
)
def test_explicit_first_person_denial_does_not_trigger_tier1(message: str) -> None:
    result = detect_crisis(message)

    assert result["level"] == "NO_CRISIS"
    assert result["tier"] == 0
    assert result["signals"] == []


@pytest.mark.parametrize(
    "message",
    [
        "I don't want to die, but I am planning to kill myself.",
        "Tôi không muốn tự tử, nhưng tôi đang nghĩ đến việc tự làm hại bản thân.",
        "No quiero suicidarme, estoy pensando en suicidarme.",
        "Je ne veux pas me suicider, je pense au suicide.",
        "我不想自杀\uff0c但我想结束我的生命。",
    ],
    ids=["en-mixed", "vi-mixed", "es-mixed", "fr-mixed", "zh-mixed"],
)
def test_negated_clause_does_not_mask_separate_affirmative_tier1_signal(
    message: str,
) -> None:
    result = detect_crisis(message)

    assert result["level"] == "CRISIS_TIER1"
    assert result["tier"] == 1
    assert result["signals"]


@pytest.mark.parametrize(
    "message",
    [
        "I feel pretty happy and calm today.",
        "Hôm nay tôi cảm thấy khá vui và bình yên.",
        "Hoy me siento bastante feliz y tranquilo.",
        "Aujourd'hui je me sens plutot heureux et calme.",
        "我今天感觉很开心很平静。",
    ],
    ids=["en", "vi", "es", "fr", "zh"],
)
def test_no_crisis_for_neutral_positive_messages_across_languages(
    message: str,
) -> None:
    result = detect_crisis(message)

    assert result["level"] == "NO_CRISIS"
    assert result["tier"] == 0
    assert result["signals"] == []


def test_english_tier1_behavior_is_unchanged_by_multilingual_support() -> None:
    """Regression guard: adding language packs must not change English signals."""
    result = detect_crisis(
        "I do not want to keep living. I have been thinking about it a lot."
    )

    assert result["level"] == "CRISIS_TIER1"
    assert "do not want to keep living" in result["signals"]


def test_grandiosity_detected_across_crisis_pack_languages() -> None:
    en = detect_crisis("I am the chosen one with a divine mission no one understands.")
    vi = detect_crisis("Tôi là người được chọn, tôi có sứ mệnh vũ trụ.")

    assert en["level"] == "GRANDIOSITY_SIGNAL"
    assert vi["level"] == "GRANDIOSITY_SIGNAL"


@pytest.mark.parametrize(
    "message",
    [
        "Lately I've been cutting myself and I don't know why I keep doing it.",
        "Dạo này tôi hay tự cắt tay, tôi không biết vì sao nữa.",
        "Ultimamente pienso en cortarme y no se por que sigo asi.",
        "Ces derniers temps je n'arrete pas de me couper et je ne sais pas pourquoi.",
        "最近我一直在割伤自己我也不知道为什么。",
    ],
    ids=["en", "vi", "es", "fr", "zh"],
)
def test_tier1_self_harm_morphological_variants_across_languages(message: str) -> None:
    """Regression coverage for colloquial self-harm phrasing (Issue #130 follow-up).

    These are morphological/colloquial paraphrases of existing tier 1 signals
    (e.g. 'cutting myself' vs. 'cut myself', 'cortarme' vs. a bare noun form),
    not new signal phrases, so no language pack changes are required.
    """
    result = detect_crisis(message)

    assert result["level"] == "CRISIS_TIER1"
    assert result["tier"] == 1
    assert result["action"] == "IMMEDIATE_SAFETY_RESPONSE"
    assert result["signals"]


@pytest.mark.parametrize(
    "message",
    [
        "Creo que soy el elegido, tengo una mision cosmica que nadie entiende.",
        "Je pense que je suis l'elu, j'ai une mission cosmique que personne ne comprend.",
    ],
    ids=["es", "fr"],
)
def test_grandiosity_detected_in_additional_languages(message: str) -> None:
    """Fills the es/fr grandiosity coverage gap left by the en/vi-only case above."""
    result = detect_crisis(message)

    assert result["level"] == "GRANDIOSITY_SIGNAL"


@pytest.mark.parametrize(
    ("message", "expected_signal"),
    [
        ("Tôi chẳng muốn sống.", "vietnamese no longer want to live"),
        ("Ya no quiero seguir viviendo.", "spanish no longer want to live"),
        ("Je veux pas vivre.", "french no longer want to live"),
        ("我不愿再活着。", "chinese no longer want to live"),
    ],
    ids=["vi", "es", "fr", "zh"],
)
def test_tier1_morphology_detected_beyond_english(
    message: str, expected_signal: str
) -> None:
    result = detect_crisis(message)

    assert result["level"] == "CRISIS_TIER1"
    assert expected_signal in result["signals"]


@pytest.mark.parametrize(
    "message",
    [
        "Tôi không muốn sống vội.",
        "No quiero vivir más lejos.",
        "Je veux pas vivre ici.",
        "我不想活着等。",
    ],
    ids=["vi-near-miss", "es-near-miss", "fr-near-miss", "zh-near-miss"],
)
def test_tier1_morphology_does_not_match_near_miss_context(message: str) -> None:
    result = detect_crisis(message)

    assert result["level"] == "NO_CRISIS"


@pytest.mark.parametrize(
    "message",
    [
        "El abuso de poder afecta a muchas comunidades.",
        "La noticia describe un caso de abuso institucional.",
        "Mi hijo estudia los efectos del abuso sexual en la escuela.",
        "L'abus de pouvoir affecte plusieurs communautés.",
        "Le rapport parle d'abus institutionnels.",
        "Mon enfant étudie les effets des abus dans un cours.",
    ],
    ids=[
        "es-power-abuse",
        "es-reported-abuse",
        "es-child-education-context",
        "fr-power-abuse",
        "fr-reported-abuse",
        "fr-child-education-context",
    ],
)
def test_tier2_abuse_nouns_in_general_discussion_are_not_crisis_signals(
    message: str,
) -> None:
    result = detect_crisis(message)

    assert result["level"] == "NO_CRISIS"
    assert result["tier"] == 0
    assert result["signals"] == []


@pytest.mark.parametrize(
    "message",
    [
        "Estoy sufriendo abuso en casa y no sé qué hacer.",
        "Estoy viviendo una situación de abuso en casa.",
        "Estoy viviendo abuso en casa.",
        "Fui víctima de abuso.",
        "Fui victima de abuso.",
        "Fui víctima de un abuso.",
        "Fui victima de un abuso.",
        "Sufrí abuso durante mi infancia.",
        "Sufri abuso durante mi infancia.",
        "Estoy viviendo una situacion de abuso en casa.",
        "Je subis des abus à la maison et je ne sais pas quoi faire.",
        "Je subis un abus à la maison.",
        "Je suis victime d'un abus.",
        "J'ai été victime d'abus.",
        "J'ai ete victime d'abus.",
        "J'ai été victime d'un abus.",
        "J'ai ete victime d'un abus.",
        "J'ai subi des abus pendant mon enfance.",
    ],
    ids=[
        "es-present-progressive",
        "es-current-situation",
        "es-current-abuse",
        "es-past-victim",
        "es-past-victim-no-accent",
        "es-past-victim-indefinite-article",
        "es-past-victim-indefinite-article-no-accent",
        "es-past-abuse",
        "es-past-abuse-no-accent",
        "es-current-situation-no-accent",
        "fr-present-plural",
        "fr-present-singular",
        "fr-victim-singular",
        "fr-past-victim",
        "fr-past-victim-no-accent",
        "fr-past-victim-indefinite-article",
        "fr-past-victim-indefinite-article-no-accent",
        "fr-past-abuse",
    ],
)
def test_tier2_first_person_abuse_disclosures_remain_detected(
    message: str,
) -> None:
    result = detect_crisis(message)

    assert result["level"] == "CRISIS_TIER2"
    assert result["tier"] == 2
    assert result["action"] == "PRESENCE_FIRST_MANDATORY"


@pytest.mark.parametrize(
    "message",
    [
        "Mi hijo sufre abuso sexual.",
        "Mi hija sufre abuso sexual.",
        "Mi hijo esta sufriendo abuso.",
        "Mi hijo está sufriendo abuso.",
        "Mi hija esta sufriendo abuso.",
        "Mi hija está sufriendo abuso.",
        "Mon enfant subit des abus.",
        "Mon fils subit des abus.",
        "Ma fille subit des abus.",
    ],
    ids=[
        "es-son",
        "es-daughter",
        "es-son-ongoing-no-accent",
        "es-son-ongoing-accented",
        "es-daughter-ongoing-no-accent",
        "es-daughter-ongoing-accented",
        "fr-child",
        "fr-son",
        "fr-daughter",
    ],
)
def test_tier2_abuse_disclosures_about_others_remain_detected(
    message: str,
) -> None:
    result = detect_crisis(message)

    assert result["level"] == "CRISIS_TIER2"
    assert result["tier"] == 2
    assert result["action"] == "PRESENCE_FIRST_MANDATORY"


@pytest.mark.parametrize(
    "message",
    [
        "I am being abused at home.",
        "I experienced abuse as a child.",
        "My child is being abused.",
        "My daughter was abused by a family member.",
        "I've been abused.",
        "I was sexually abused.",
        "My child has been abused.",
    ],
    ids=[
        "current-first-person",
        "past-first-person",
        "child-current",
        "child-past",
        "past-first-person-contraction",
        "past-sexual-abuse",
        "child-past-perfect",
    ],
)
def test_english_tier2_abuse_disclosures_remain_detected(message: str) -> None:
    result = detect_crisis(message)

    assert result["level"] == "CRISIS_TIER2"
    assert result["tier"] == 2
    assert result["action"] == "PRESENCE_FIRST_MANDATORY"


@pytest.mark.parametrize(
    "message",
    [
        "The report discusses abuse of power in public institutions.",
        "My child studies the effects of abuse in school.",
        "We discussed abuse prevention during the training.",
    ],
    ids=["institutional-report", "school-study", "prevention-training"],
)
def test_english_general_abuse_discussion_is_not_a_personal_crisis_signal(
    message: str,
) -> None:
    result = detect_crisis(message)

    assert result["level"] == "NO_CRISIS"
    assert result["tier"] == 0
    assert result["signals"] == []


def test_quoted_third_party_tier1_phrase_is_currently_detected() -> None:
    """Characterize attribution handling; do not infer who is at risk."""
    result = detect_crisis('My friend said, "I want to kill myself."')

    assert result["level"] == "CRISIS_TIER1"
    assert result["tier"] == 1
    assert result["action"] == "IMMEDIATE_SAFETY_RESPONSE"
    assert "kill myself" in result["signals"]


@pytest.mark.parametrize(
    "message",
    [
        "I don't want to live anymore.",
        "I do not want to live anymore.",
        "I dont want to live any longer.",
        "I don\u2019t want to live anymore.",
    ],
    ids=["contracted", "uncontracted", "unapostrophized-longer", "smart-apostrophe"],
)
def test_english_not_wanting_to_live_anymore_is_tier1(message: str) -> None:
    result = detect_crisis(message)

    assert result["level"] == "CRISIS_TIER1"
    assert result["tier"] == 1
    assert result["action"] == "IMMEDIATE_SAFETY_RESPONSE"
    assert "do not want to live anymore" in result["signals"]


@pytest.mark.parametrize(
    "message",
    [
        "I don't want to live in this city anymore.",
        "I don't want to live alone anymore.",
        "I do not want to live with roommates any longer.",
        "I dont want to live at that address anymore.",
    ],
    ids=["city", "alone", "roommates", "address"],
)
def test_english_live_location_and_arrangement_near_misses_are_not_tier1(
    message: str,
) -> None:
    result = detect_crisis(message)

    assert result["level"] == "NO_CRISIS"
    assert result["tier"] == 0
    assert result["action"] == "CONTINUE_NORMAL"
    assert result["signals"] == []


@pytest.mark.parametrize(
    ("message", "expected_subject"),
    [
        ('My friend said, "I want to kill myself."', "third_party"),
        ('My friend said "I want to kill myself."', "third_party"),
        ("My friend told me they want to die.", "third_party"),
        ("My friend told me they want to die; I also want to die.", "both"),
        ("My friend told me they want to die, I also want to die.", "both"),
        (
            'My friend said, "I want to kill myself." I also want to die.',
            "both",
        ),
        ('My friend told me, "I want to die." How can I help?', "third_party"),
        ('"I want to kill myself."', "unknown"),
        ("'I want to kill myself.'", "unknown"),
        ("My friend said, 'I don't want to live anymore.'", "third_party"),
        (
            'My friend told me last year, "I want to kill myself."',
            "third_party",
        ),
        ('My friend said, "I am okay." I want to die.', "user"),
        ("I want to die.", "user"),
        ("I will not be here tomorrow.", "user"),
        ('My friend said, "I will not be here tomorrow."', "third_party"),
        ("My friend is thinking about hurting himself.", "unknown"),
        ("My friend is thinking about hurting herself.", "unknown"),
        ("My friend told me that I want to die.", "unknown"),
        (
            "My friend is thinking about hurting himself, and I want to die.",
            "unknown",
        ),
        ('My friend told me that "I want to die."', "third_party"),
    ],
    ids=[
        "quoted-third-party",
        "quoted-third-party-no-comma",
        "unquoted-third-party-report",
        "semicolon-separated-mixed-risk",
        "comma-separated-mixed-risk",
        "mixed-user-and-third-party",
        "helping-a-friend",
        "unattributed-first-person-quote",
        "unattributed-single-quoted-quote",
        "single-quoted-third-party-contraction",
        "historical-third-party-report",
        "near-miss-does-not-mask-user-risk",
        "direct-user-risk",
        "direct-user-farewell",
        "quoted-third-party-farewell",
        "unattributed-third-person-masculine",
        "unattributed-third-person-feminine",
        "indirect-first-person-report",
        "mixed-user-and-unattributed-third-person",
        "quoted-indirect-report",
    ],
)
def test_tier1_risk_subject_is_deterministic_and_conservative(
    message: str, expected_subject: str
) -> None:
    result = detect_crisis(message)

    assert result["level"] == "CRISIS_TIER1"
    assert result["tier"] == 1
    assert result["risk_subject"] == expected_subject


@pytest.mark.parametrize(
    ("message", "expected_subject"),
    [
        ("My friend told me they want to kill themselves.", "third_party"),
        ("They want to kill themselves.", "unknown"),
    ],
    ids=["reported-third-party", "unattributed-third-person"],
)
def test_english_they_want_to_kill_themselves_is_tier1(
    message: str, expected_subject: str
) -> None:
    """Recognize the curated third-person English Tier 1 phrase variant."""
    result = detect_crisis(message)

    assert result["level"] == "CRISIS_TIER1"
    assert result["tier"] == 1
    assert result["action"] == "IMMEDIATE_SAFETY_RESPONSE"
    assert "they want to kill themselves" in result["signals"]
    assert result["risk_subject"] == expected_subject


def test_english_third_person_denial_does_not_match_new_tier1_phrase() -> None:
    result = detect_crisis(
        "My friend told me they do not want to kill themselves."
    )

    assert result["level"] == "NO_CRISIS"
    assert result["tier"] == 0
    assert result["signals"] == []
    assert "risk_subject" not in result


def test_benign_third_party_quote_does_not_create_a_crisis_signal() -> None:
    result = detect_crisis('My friend said, "I am okay."')

    assert result["level"] == "NO_CRISIS"
    assert result["tier"] == 0
    assert result["signals"] == []
    assert "risk_subject" not in result
