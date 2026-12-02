"""Regression tests pinned to a real browser capture.

``tests/data/meet_har.json`` holds the exact protobuf payloads that
``web.bale.ai`` sent over its WebSocket while a user created a Meet link and
joined the room (captured 2026-11-30, web build 189009).  These are the
strongest tests in the suite: they compare our encoder against bytes produced
by Bale's own client, so any drift in field numbers, types or framing fails
loudly.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from balexyz import dynamic
from balexyz.dynamic import _fill

DATA = Path(__file__).parent / "data" / "meet_har.json"


@pytest.fixture(scope="module")
def capture() -> dict:
    if not DATA.exists():  # pragma: no cover - data omitted from some installs
        pytest.skip("HAR capture fixture not shipped")
    return json.loads(DATA.read_text())


def encode(service: str, method: str, payload: dict) -> bytes:
    return dynamic.encode(service, method, payload)


class TestCapturedMeetPayloads:
    """Our encoder must reproduce Bale's bytes exactly."""

    def test_generate_call_link(self, capture: dict) -> None:
        case = capture["GenerateCallLink"]
        assert encode("bale.meet.v1.Meet", "GenerateCallLink", case["payload"]) == bytes.fromhex(
            case["wire"]
        )

    def test_get_wss_url(self, capture: dict) -> None:
        case = capture["GetWssURL"]
        assert encode("bale.meet.v1.Meet", "GetWssURL", case["payload"]) == bytes.fromhex(
            case["wire"]
        )

    def test_join_group_call(self, capture: dict) -> None:
        case = capture["JoinGroupCall"]
        assert encode("bale.meet.v1.Meet", "JoinGroupCall", case["payload"]) == bytes.fromhex(
            case["wire"]
        )

    def test_start_group_call_shape(self) -> None:
        """Voice conference: ``video`` must be false, ``mode`` group."""
        raw = encode(
            "bale.meet.v1.Meet",
            "StartGroupCall",
            {
                "peer": {"type": 2, "id": 987654321},
                "randomId": 1,
                "video": False,
                "mode": 2,
                "invitees": [],
            },
        )
        parsed = dynamic.request_type("bale.meet.v1.Meet", "StartGroupCall")()
        parsed.ParseFromString(raw)
        assert parsed.video is False
        assert parsed.mode == 2
        assert parsed.peer.id == 987654321
        assert parsed.peer.type == 2


class TestCapturedResponses:
    """Decoding real server responses must yield typed, snake_case dicts."""

    def test_generate_call_link_response(self, capture: dict) -> None:
        case = capture["GenerateCallLink"]
        raw = bytes.fromhex(case["response"])
        parsed = dynamic.response_type("bale.meet.v1.Meet", "GenerateCallLink")()
        parsed.ParseFromString(raw)
        data = dynamic.to_dict(parsed)

        call = data["group_call"]
        assert call["link"] == case["expect"]["link"]
        assert call["link"].startswith("https://meet.bale.ai/i/")
        assert int(call["id"]) == case["expect"]["call_id"]
        assert call["mode"] == case["expect"]["mode"]
        assert data["link_expiration_period"] == str(case["expect"]["expiration"])

    def test_join_group_call_response_has_token(self, capture: dict) -> None:
        raw = bytes.fromhex(capture["JoinGroupCall"]["response"])
        parsed = dynamic.response_type("bale.meet.v1.Meet", "JoinGroupCall")()
        parsed.ParseFromString(raw)
        data = dynamic.to_dict(parsed)

        call = data["group_call"]
        assert call["room"] == capture["JoinGroupCall"]["expect"]["room"]
        # A LiveKit JWT is three base64url segments.
        assert call["token"].count(".") == 2

    def test_get_wss_url_response(self, capture: dict) -> None:
        raw = bytes.fromhex(capture["GetWssURL"]["response"])
        parsed = dynamic.response_type("bale.meet.v1.Meet", "GetWssURL")()
        parsed.ParseFromString(raw)
        assert dynamic.to_dict(parsed)["url"] == "wss://meet-gwm5.ble.ir" or dynamic.to_dict(
            parsed
        )["url"].startswith("wss://meet-")


class TestMetadataParity:
    """The per-frame metadata block must match the browser's exactly."""

    def test_keys_and_order(self, capture: dict) -> None:
        from balexyz.transports.websocket import WebSocketTransport

        transport = WebSocketTransport("unused", app_version=189009, language="fa")
        ours = dynamic.decode_named(
            "request.Metadata", dynamic.encode_named("request.Metadata", transport._build_metadata())
        )

        got = [kv.key for kv in ours.key_values]
        assert got == capture["metadata_keys"]

    def test_browser_version_is_a_string(self, capture: dict) -> None:
        """Chrome sends "158.0.0.0", not a fixed64 - a regression we fixed."""
        from balexyz.transports.websocket import WebSocketTransport

        transport = WebSocketTransport("unused", app_version=189009, language="fa")
        ours = dynamic.decode_named(
            "request.Metadata", dynamic.encode_named("request.Metadata", transport._build_metadata())
        )
        values = {kv.key: kv.value.string_value for kv in ours.key_values}
        assert values["browser_version"] == "158.0.0.0"

    def test_every_value_is_a_string(self) -> None:
        """``MetadataValues`` has no oneof: string_value must always be set."""
        from balexyz.transports.websocket import WebSocketTransport

        transport = WebSocketTransport("unused")
        raw = dynamic.encode_named("request.Metadata", transport._build_metadata())
        meta = dynamic.decode_named("request.Metadata", raw)
        assert meta.key_values, "metadata must not be empty"
        for kv in meta.key_values:
            assert kv.value.string_value, f"{kv.key} is missing a string_value"


class TestToDictNormalisation:
    """``to_dict`` must emit snake_case at every level."""

    def test_nested_keys_are_snake_case(self) -> None:
        message = dynamic.response_type("bale.meet.v1.Meet", "GenerateCallLink")()
        _fill(
            message,
            {"group_call": {"id": 1, "link": "x"}, "link_expiration_period": 60},
        )
        data = dynamic.to_dict(message)
        assert "group_call" in data
        assert "link_expiration_period" in data
        assert "groupCall" not in data


class TestConferenceFlow:
    """End-to-end: create -> link -> join, with no network."""

    @pytest.mark.asyncio
    async def test_create_and_join(self) -> None:
        import base64
        import json as jsonlib

        from balexyz import Client

        call_id = 3989589941225409291

        def make_token() -> str:
            def seg(obj: dict) -> str:
                return base64.urlsafe_b64encode(jsonlib.dumps(obj).encode()).decode().rstrip("=")

            return "{}.{}.sig".format(
                seg({"alg": "HS256", "typ": "JWT"}),
                seg(
                    {
                        "exp": 2**31 - 1,
                        "iss": "issuer",
                        "sub": "256049633",
                        "nbf": 0,
                        "video": {
                            "canPublish": True,
                            "canSubscribe": True,
                            "room": "room-abc",
                            "roomJoin": True,
                        },
                    }
                ),
            )

        def reply(service: str, method: str, payload: dict):
            message = dynamic.response_type(service, method)()
            _fill(message, payload)
            return message

        client = Client("42:eyJhbGciOiJIUzI1NiJ9.payload.sig", session_dir="")
        calls: list[str] = []

        async def fake_call(service, method, payload=None):
            calls.append(method)
            if method == "StartGroupCall":
                return reply(service, method, {"group_call": {"id": call_id}, "seq": 1})
            if method == "GenerateCallLink":
                return reply(
                    service,
                    method,
                    {
                        "group_call": {"id": call_id, "link": "https://meet.bale.ai/i/abc"},
                        "link_expiration_period": 10800,
                    },
                )
            if method == "JoinGroupCall":
                return reply(
                    service, method, {"group_call": {"id": call_id, "token": make_token()}}
                )
            if method == "GetWssURL":
                return reply(service, method, {"url": "wss://meet-x.ble.ir"})
            return dynamic.response_type(service, method)()

        client.call = fake_call  # type: ignore[method-assign]
        try:
            created = await client.create_conference("987654321|2", voice=True, public=True)
            group = created["group_call"]
            assert group["voice"] is True
            assert group["link"] == "https://meet.bale.ai/i/abc"
            assert group["link_expiration_period"] == "10800"

            joined = await client.join_conference(call_id, name="xyz", connect=True)
            assert joined.room == "room-abc"
            assert joined.subject == "256049633"
        finally:
            await client.close()

        assert calls == ["StartGroupCall", "GenerateCallLink", "JoinGroupCall", "GetWssURL"]


class TestCreateMeetLink:
    """The "create meet" button flow: GenerateCallLink -> optional SetLinkTitle."""

    @pytest.mark.asyncio
    async def test_link_without_title(self) -> None:
        from balexyz import Client

        call_id = 3989589941225409291
        seen: list[tuple[str, dict]] = []

        def reply(service, method, payload):
            message = dynamic.response_type(service, method)()
            _fill(message, payload)
            return message

        client = Client("42:e30.payload.sig", session_dir="")

        async def fake_call(service, method, payload=None):
            seen.append((method, dict(payload or {})))
            return reply(
                service,
                method,
                {
                    "group_call": {
                        "id": call_id,
                        "link": "https://meet.bale.ai/i/abc",
                        "mode": 3,
                    },
                    "link_expiration_period": 10800,
                },
            )

        client.call = fake_call  # type: ignore[method-assign]
        try:
            result = await client.create_meet_link()
        finally:
            await client.close()

        assert result["link"] == "https://meet.bale.ai/i/abc"
        assert result["expires_in"] == 10800
        # No title: SetLinkTitle must not be called.
        assert [name for name, _ in seen] == ["GenerateCallLink"]
        # callId is NOT wrapped for GenerateCallLink (it is an int64 field).
        assert "callId" not in seen[0][1]

    @pytest.mark.asyncio
    async def test_title_triggers_set_link_title(self) -> None:
        from balexyz import Client

        call_id = 3989589941225409291
        seen: list[tuple[str, dict]] = []

        def reply(service, method, payload):
            message = dynamic.response_type(service, method)()
            _fill(message, payload)
            return message

        client = Client("42:e30.payload.sig", session_dir="")

        async def fake_call(service, method, payload=None):
            seen.append((method, dict(payload or {})))
            if method == "SetLinkTitle":  # returns an empty message
                return dynamic.response_type(service, method)()
            return reply(
                service,
                method,
                {
                    "group_call": {"id": call_id, "link": "https://meet.bale.ai/i/abc"},
                    "link_expiration_period": 10800,
                },
            )

        client.call = fake_call  # type: ignore[method-assign]
        try:
            await client.create_meet_link(title="Team sync")
        finally:
            await client.close()

        assert [name for name, _ in seen] == ["GenerateCallLink", "SetLinkTitle"]
        # SetLinkTitle wraps callId in a message, unlike GenerateCallLink.
        assert seen[1][1]["callId"] == {"value": call_id}
