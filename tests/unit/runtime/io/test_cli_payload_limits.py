from __future__ import annotations

import io
import json
import sys
from collections.abc import Callable

import pytest

from soulmap.runtime.detectors.dependency_detector import (
    main as dependency_detector_main,
)
from soulmap.runtime.guards.resource_sanitizer import (
    main as resource_sanitizer_main,
)
from soulmap.runtime.guards.response_contract import main as response_contract_main
from soulmap.runtime.guards.response_safety_contract import (
    main as response_safety_contract_main,
)
from soulmap.runtime.io.cli_payload import (
    parse_json_object,
    parse_json_value,
    print_json_error,
    read_stdin_json,
    read_stdin_json_value,
    read_stdin_text,
    require_dict_field,
    require_list_field,
    require_message_history_fields,
    require_message_history_memory_fields,
    require_message_history_memory_selection_fields,
    require_message_list,
    require_non_empty_str_field,
    require_str_field,
)


def test_parse_json_object_rejects_oversize_payload(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("SOULMAP_MAX_INPUT_BYTES", "20")
    # 21 bytes: {"a":"xxxxxxxxxx"} -> 1+? keep it deterministic by building raw bytes.
    raw = '{"a":"' + ("x" * 30) + '"}'
    with pytest.raises(ValueError, match=r"Input too large"):
        parse_json_object(raw)


def test_parse_json_object_rejects_non_integer_limit(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("SOULMAP_MAX_INPUT_BYTES", "not-an-int")
    with pytest.raises(ValueError, match=r"SOULMAP_MAX_INPUT_BYTES must be an integer"):
        parse_json_object('{"a": 1}')


def test_parse_json_object_accepts_when_under_limit(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("SOULMAP_MAX_INPUT_BYTES", "1000")
    assert parse_json_object('{"a": 1}') == {"a": 1}


def test_read_stdin_json_strips_before_parsing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr("sys.stdin", io.StringIO('  {"a": 1}  '))
    assert read_stdin_json(strip=True) == {"a": 1}


class _TrackingStringIO(io.StringIO):
    """Track requested read sizes to verify stdin reads stay bounded."""

    def __init__(self, value: str) -> None:
        super().__init__(value)
        self.read_sizes: list[int] = []

    def read(self, size: int | None = -1) -> str:
        self.read_sizes.append(-1 if size is None else size)
        return super().read(size)


def test_read_stdin_json_reads_only_up_to_limit_plus_one_character(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("SOULMAP_MAX_INPUT_BYTES", "10")
    stream = _TrackingStringIO('{"a":"' + ("x" * 100_000) + '"}')
    monkeypatch.setattr("sys.stdin", stream)

    with pytest.raises(
        ValueError, match=r"Input exceeds the configured size limit"
    ) as error:
        read_stdin_json()

    assert "11 bytes" not in str(error.value)
    assert stream.read_sizes
    assert all(0 < size <= 11 for size in stream.read_sizes)
    assert sum(stream.read_sizes) <= 11


def test_read_stdin_json_supports_very_large_configured_limit(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("SOULMAP_MAX_INPUT_BYTES", str(sys.maxsize))
    stream = _TrackingStringIO('{"a":1}')
    monkeypatch.setattr("sys.stdin", stream)

    assert read_stdin_json() == {"a": 1}
    assert stream.read_sizes
    assert all(0 < size <= 64 * 1024 for size in stream.read_sizes)


def test_read_stdin_json_value_enforces_utf8_byte_limit(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("SOULMAP_MAX_INPUT_BYTES", "10")
    monkeypatch.setattr("sys.stdin", io.StringIO('["éééééé"]'))

    with pytest.raises(ValueError, match=r"Input too large"):
        read_stdin_json_value()


def test_read_stdin_json_checks_raw_size_before_stripping(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("SOULMAP_MAX_INPUT_BYTES", "10")
    monkeypatch.setattr("sys.stdin", io.StringIO((" " * 20) + '{"a":1}'))

    with pytest.raises(ValueError, match=r"Input exceeds the configured size limit"):
        read_stdin_json(strip=True)


def test_read_stdin_json_value_checks_raw_size_before_stripping(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("SOULMAP_MAX_INPUT_BYTES", "10")
    monkeypatch.setattr("sys.stdin", io.StringIO((" " * 20) + "[1]"))

    with pytest.raises(ValueError, match=r"Input exceeds the configured size limit"):
        read_stdin_json_value(strip=True)


def test_print_json_error_uses_standard_error_shape(
    capsys: pytest.CaptureFixture[str],
) -> None:
    print_json_error(ValueError("bad input"))
    captured = capsys.readouterr()
    assert captured.out.strip() == '{"error": "bad input"}'


def test_parse_json_value_accepts_array_payload() -> None:
    assert parse_json_value('[{"role": "user", "content": "hi"}]') == [
        {"role": "user", "content": "hi"}
    ]


def test_read_stdin_json_value_accepts_array_payload(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr("sys.stdin", io.StringIO(' [{"role": "user"}] '))
    assert read_stdin_json_value(strip=True) == [{"role": "user"}]


def test_require_non_empty_str_field_rejects_blank_value() -> None:
    with pytest.raises(ValueError, match=r"No 'message' field in input."):
        require_non_empty_str_field({"message": ""}, "message")


def test_require_message_history_fields_returns_common_detector_payload() -> None:
    payload = {
        "message": "hello",
        "history": [{"role": "user", "content": "hello"}],
    }
    assert require_message_history_fields(payload) == (
        "hello",
        [{"role": "user", "content": "hello"}],
    )


def test_require_list_field_normalizes_malformed_history_items() -> None:
    """A malformed history item must never crash a caller.

    Every detector indexes history items as ``m["content"]`` directly, so a
    non-dict item, or a dict missing "content" or "role" or holding a
    non-string there, has to be normalized rather than passed through.
    """
    history = require_list_field(
        {
            "history": [
                {"role": "user"},  # missing content
                "not-a-dict",  # dropped entirely
                {"role": "assistant", "content": 42},  # wrong type
                {"content": "no role"},  # missing role
                {"role": "user", "content": "hello"},  # well-formed
            ]
        },
        "history",
    )

    assert history == [
        {"role": "user", "content": ""},
        {"role": "assistant", "content": ""},
        {"role": "", "content": "no role"},
        {"role": "user", "content": "hello"},
    ]
    # Every surviving item must be safely indexable without a KeyError.
    for item in history:
        assert isinstance(item["content"], str)
        assert isinstance(item["role"], str)


def test_require_message_history_memory_fields_returns_common_selector_payload() -> (
    None
):
    payload = {
        "message": "hello",
        "history": [{"role": "user", "content": "hello"}],
        "memory": {"stage": 1},
    }
    assert require_message_history_memory_fields(payload) == (
        "hello",
        [{"role": "user", "content": "hello"}],
        {"stage": 1},
    )


def test_require_message_history_memory_selection_fields_returns_gate_payload() -> None:
    payload = {
        "message": "hello",
        "history": [{"role": "user", "content": "hello"}],
        "memory": {"stage": 1},
        "selection": {"primary_framework": "MIRROR"},
    }
    assert require_message_history_memory_selection_fields(payload) == (
        "hello",
        [{"role": "user", "content": "hello"}],
        {"stage": 1},
        {"primary_framework": "MIRROR"},
    )


def test_parse_json_helpers_reject_empty_invalid_and_scalar_payloads() -> None:
    with pytest.raises(ValueError, match="No input provided"):
        parse_json_object("")
    with pytest.raises(ValueError, match="JSON parse error"):
        parse_json_object("{")
    with pytest.raises(ValueError, match="Input must be a JSON object"):
        parse_json_object("[]")
    with pytest.raises(ValueError, match="JSON parse error"):
        parse_json_value("{")
    with pytest.raises(ValueError, match="Input must be a JSON object or array"):
        parse_json_value("true")


def test_require_field_helpers_reject_wrong_runtime_types() -> None:
    with pytest.raises(ValueError, match="Field 'message' must be a string"):
        require_str_field({"message": 1}, "message")
    with pytest.raises(ValueError, match="Field 'history' must be a list"):
        require_list_field({"history": "not-a-list"}, "history")
    with pytest.raises(ValueError, match="Field 'memory' must be a JSON object"):
        require_dict_field({"memory": []}, "memory")


def test_print_json_error_preserves_unicode_for_string_input(
    capsys: pytest.CaptureFixture[str],
) -> None:
    print_json_error("đầu vào không hợp lệ", ensure_ascii=False)

    assert capsys.readouterr().out.strip() == '{"error": "đầu vào không hợp lệ"}'


def test_require_message_list_normalizes_top_level_array_payload() -> None:
    assert require_message_list(
        [
            {"role": "user", "content": "hello"},
            "not-a-message",
            {"role": "assistant", "content": 42},
        ],
        "messages",
    ) == [
        {"role": "user", "content": "hello"},
        {"role": "assistant", "content": ""},
    ]


def test_require_message_list_rejects_non_list_payload() -> None:
    with pytest.raises(ValueError, match="Field 'messages' must be a list"):
        require_message_list("not-a-list", "messages")


@pytest.mark.parametrize(
    ("cli_main", "handles_input_error"),
    [
        pytest.param(resource_sanitizer_main, False, id="resource-sanitizer"),
        pytest.param(response_contract_main, False, id="response-contract"),
        pytest.param(response_safety_contract_main, False, id="response-safety-contract"),
        pytest.param(dependency_detector_main, True, id="dependency-detector"),
    ],
)
def test_runtime_cli_entrypoints_bound_stdin_reads(
    monkeypatch: pytest.MonkeyPatch,
    cli_main: Callable[[], int],
    handles_input_error: bool,
) -> None:
    """Every runtime JSON CLI must share the bounded stdin reader."""
    monkeypatch.setenv("SOULMAP_MAX_INPUT_BYTES", "10")
    stream = _TrackingStringIO('{"payload":"' + ("x" * 100_000) + '"}')
    monkeypatch.setattr("sys.stdin", stream)

    if handles_input_error:
        with pytest.raises(SystemExit) as error:
            cli_main()
        assert error.value.code == 1
    else:
        with pytest.raises(
            ValueError, match="Input exceeds the configured size limit"
        ):
            cli_main()

    assert stream.read_sizes
    assert all(0 < size <= 11 for size in stream.read_sizes)
    assert sum(stream.read_sizes) <= 11


def test_read_stdin_text_preserves_empty_input_for_callers(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Raw bounded readers preserve the dependency CLI's empty-input contract."""
    monkeypatch.setattr("sys.stdin", io.StringIO(""))
    assert read_stdin_text(strip=True) == ""



def test_dependency_detector_cli_preserves_empty_input_no_data(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """The bounded reader must not change the detector's empty-input response."""
    monkeypatch.setattr("sys.stdin", io.StringIO(""))

    assert dependency_detector_main() == 0
    assert json.loads(capsys.readouterr().out)["level"] == "NO_DATA"
