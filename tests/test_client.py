"""Tests for the high-level Client: routing, payload shapes, dual modes."""

from __future__ import annotations

import asyncio
from typing import Any

import pytest

from balexyz import dynamic
from balexyz.client import Client
from balexyz.errors import ClientStateError
from balexyz.peers import Peer


class Recorder:
    """Replaces ``Client.call`` to capture payloads instead of hitting the network."""

    def __init__(self) -> None:
        self.calls: list[tuple[str, str, dict[str, Any]]] = []

    async def __call__(self, service: str, method: str, payload: dict[str, Any] | None = None) -> Any:
        self.calls.append((service, method, dict(payload or {})))
        return dynamic.response_type(service, method)()

    def last(self) -> tuple[str, str, dict[str, Any]]:
        return self.calls[-1]


def attach(client: Client) -> Recorder:
    recorder = Recorder()
    client.call = recorder  # type: ignore[method-assign]
    return recorder


def run(coro: Any) -> Any:
    return asyncio.run(coro)


class TestModeDetection:
    def test_bot_token_detected(self) -> None:
        client = Client("123456789:AAFakeTokenForTestingPurposes_abcd")
        assert client.is_bot
        assert not client.is_user
        run(client.close())

    def test_phone_detected(self) -> None:
        client = Client("989120000000", session_dir="")
        assert not client.is_bot
        assert client._phone == "989120000000"
        run(client.close())

    def test_session_string_detected(self) -> None:
        client = Client("123:eyJhbGciOiJIUzI1NiJ9.payload.sig", session_dir="")
        assert client.is_user
        assert client.user_id == 123
        run(client.close())

    def test_explicit_bot_token(self) -> None:
        client = Client(bot_token="55:tokenvalue")
        assert client.is_bot
        run(client.close())


class TestConference:
    def test_voice_is_default(self) -> None:
        client = Client("123456789:AAFakeTokenForTestingPurposes_abcd")
        recorder = attach(client)
        run(client.create_conference("987654321|2"))
        service, method, payload = recorder.last()
        assert (service, method) == ("bale.meet.v1.Meet", "StartGroupCall")
        assert payload["video"] is False
        assert payload["mode"] == 2
        assert payload["peer"] == {"id": 987654321, "type": 2}
        run(client.close())

    def test_video_opt_in(self) -> None:
        client = Client("123456789:AAFakeTokenForTestingPurposes_abcd")
        recorder = attach(client)
        run(client.create_conference("1|2", voice=False))
        assert recorder.last()[2]["video"] is True
        run(client.close())

    def test_modes(self) -> None:
        client = Client("123456789:AAFakeTokenForTestingPurposes_abcd")
        recorder = attach(client)
        run(client.create_conference("1|2", mode="multi_peer"))
        assert recorder.last()[2]["mode"] == 3
        run(client.create_conference("1|2", mode="live"))
        assert recorder.last()[2]["mode"] == 4
        run(client.close())

    def test_private_call_payload(self) -> None:
        client = Client("123456789:AAFakeTokenForTestingPurposes_abcd")
        recorder = attach(client)
        run(client.start_call("555|1", voice=True))
        service, method, payload = recorder.last()
        assert (service, method) == ("bale.meet.v1.Meet", "StartCall")
        assert payload["video"] is False
        assert payload["liveKitCall"]["video"] is False
        run(client.close())

    def test_join_and_leave(self) -> None:
        client = Client("123456789:AAFakeTokenForTestingPurposes_abcd")
        recorder = attach(client)
        run(client.join_call(999, name="Alice"))
        assert recorder.last()[2]["callId"] == 999
        assert recorder.last()[2]["name"] == {"value": "Alice"}
        run(client.leave_call(999, end=True))
        assert recorder.last()[2] == {"callId": 999, "end": True}
        run(client.close())

    def test_invite_and_mute(self) -> None:
        client = Client("123456789:AAFakeTokenForTestingPurposes_abcd")
        recorder = attach(client)
        run(client.invite_to_call(1, ["10|1", "11|1"]))
        assert recorder.last()[2]["invitees"] == [
            {"id": 10, "type": 1},
            {"id": 11, "type": 1},
        ]
        run(client.mute_participant(1, "10|1", muted=True))
        assert recorder.last()[2]["mute"] is True
        run(client.close())

    def test_call_id_validation(self) -> None:
        client = Client("123456789:AAFakeTokenForTestingPurposes_abcd")
        attach(client)
        with pytest.raises(ValueError):
            run(client.join_call("not-a-number"))
        run(client.close())


SESSION = "42:eyJhbGciOiJIUzI1NiJ9.payload.sig"


def user_client() -> Client:
    """A client in *user* mode, so messaging goes over RPC not the Bot API."""
    return Client(SESSION, session_dir="")


class TestMessaging:
    def test_send_message_shape(self) -> None:
        client = user_client()
        recorder = attach(client)
        run(client.send_message("42|1", "hello"))
        service, method, payload = recorder.last()
        assert (service, method) == ("bale.messaging.v2.Messaging", "SendMessage")
        assert payload["message"] == {"textMessage": {"text": "hello"}}
        assert payload["peer"] == {"id": 42, "type": 1}
        assert payload["rid"] > 0
        run(client.close())

    def test_reply_includes_quote(self) -> None:
        client = user_client()
        recorder = attach(client)
        run(client.send_message("42|1", "yo", reply_to=7))
        ref = recorder.last()[2]["quotedMessageReference"]
        assert ref["messageId"] == {"value": 7}
        run(client.close())

    def test_delete_messages(self) -> None:
        client = user_client()
        recorder = attach(client)
        run(client.delete_messages("42|1", [1, 2, 3]))
        payload = recorder.last()[2]
        assert payload["messageIds"] == [1, 2, 3]
        assert payload["justClear"] is False
        run(client.close())


class TestIntrospection:
    def test_method_catalogue(self) -> None:
        client = Client("123456789:AAFakeTokenForTestingPurposes_abcd")
        assert len(client.methods()) == 683
        assert any("Meet.StartGroupCall" in name for name in client.methods())
        assert client.find("meet")
        run(client.close())

    def test_call_requires_connection(self) -> None:
        client = Client("123456789:AAFakeTokenForTestingPurposes_abcd")
        with pytest.raises(ClientStateError):
            run(client.call("bale.users.v1.Users", "GetMe", {}))
        run(client.close())


class TestPeerIntegration:
    def test_peer_objects_accepted(self) -> None:
        client = user_client()
        recorder = attach(client)
        run(client.send_message(Peer(5, 2), "hi"))
        assert recorder.last()[2]["peer"] == {"id": 5, "type": 2}
        run(client.close())
