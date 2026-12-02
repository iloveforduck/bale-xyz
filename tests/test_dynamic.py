"""Tests for the dynamic protobuf schema layer."""

from __future__ import annotations

import threading

import pytest

from balexyz import dynamic


def test_index_covers_every_rpc() -> None:
    pairs = dynamic.INDEX.all_methods()
    assert len(pairs) == 683
    assert len(dynamic.INDEX.services) == 52
    assert len(dynamic.INDEX.codecs) == 1960


def test_every_method_builds() -> None:
    failures: list[tuple[str, str, str]] = []
    for service, method in dynamic.INDEX.all_methods():
        try:
            dynamic.request_type(service, method)
            dynamic.response_type(service, method)
        except Exception as error:  # pragma: no cover - regression guard
            failures.append((service, method, repr(error)))
    assert not failures, failures[:5]


def test_nested_messages_are_typed() -> None:
    request = dynamic.request_type("bale.messaging.v2.Messaging", "SendMessage")
    message_field = request.DESCRIPTOR.fields_by_name["message"]
    assert message_field.type == 11
    assert message_field.message_type is not None
    # A union member must itself be a typed message.
    text = message_field.message_type.fields_by_name["textMessage"]
    assert text.type == 11
    assert text.message_type.fields_by_name["text"].type == 9


def test_no_field_falls_back_to_raw_bytes() -> None:
    """Only genuine ``bytes`` fields may use wire type 12."""
    raw_allowed = 0
    for codec_id, specs in dynamic.INDEX.codecs.items():
        descriptor = dynamic._BUILDER.class_for_codec(codec_id)
        declared_bytes = {s["name"] for s in specs if s["t"] == "bytes"}
        for field in descriptor.DESCRIPTOR.fields:
            if field.type == 12:
                assert field.name in declared_bytes, (codec_id, field.name)
                raw_allowed += 1
    assert raw_allowed > 0


def test_roundtrip_nested_request() -> None:
    payload = {
        "peer": {"type": 1, "id": 12345, "accessHash": 999},
        "rid": 42,
        "message": {"textMessage": {"text": "hello"}},
    }
    raw = dynamic.encode("bale.messaging.v2.Messaging", "SendMessage", payload)
    message = dynamic.request_type("bale.messaging.v2.Messaging", "SendMessage")()
    message.ParseFromString(raw)
    assert message.peer.id == 12345
    assert message.peer.accessHash == 999
    assert message.rid == 42
    assert message.message.textMessage.text == "hello"


def test_string_shorthand_becomes_text_message() -> None:
    raw = dynamic.encode(
        "bale.messaging.v2.Messaging",
        "SendMessage",
        {"peer": {"type": 1, "id": 7}, "rid": 1, "message": "shorthand"},
    )
    message = dynamic.request_type("bale.messaging.v2.Messaging", "SendMessage")()
    message.ParseFromString(raw)
    assert message.message.textMessage.text == "shorthand"


def test_start_group_call_is_audio_only_by_default() -> None:
    raw = dynamic.encode(
        "bale.meet.v1.Meet",
        "StartGroupCall",
        {"peer": {"type": 2, "id": 100}, "randomId": 5, "video": False, "mode": 2},
    )
    message = dynamic.request_type("bale.meet.v1.Meet", "StartGroupCall")()
    message.ParseFromString(raw)
    assert message.video is False
    assert message.mode == 2


def test_envelope_types_roundtrip() -> None:
    raw = dynamic.encode_named(
        "request.Request",
        {"ws_request": {"service_name": "s", "method": "m", "payload": b"\x08\x01", "index": 9}},
    )
    decoded = dynamic.decode_named("request.Request", raw)
    assert decoded.ws_request.index == 9
    assert decoded.ws_request.payload == b"\x08\x01"


def test_thread_safe_registration() -> None:
    errors: list[BaseException] = []

    def worker() -> None:
        try:
            for service, method in dynamic.INDEX.all_methods()[:120]:
                dynamic.request_type(service, method)
                dynamic.response_type(service, method)
        except BaseException as error:  # pragma: no cover
            errors.append(error)

    threads = [threading.Thread(target=worker) for _ in range(8)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert not errors


def test_describe_reports_signature() -> None:
    text = dynamic.describe("bale.meet.v1.Meet", "StartGroupCall")
    assert "peer" in text and "invitees" in text


def test_unknown_method_raises() -> None:
    with pytest.raises(LookupError):
        dynamic.request_type("bale.nope.v1.Nope", "Missing")
