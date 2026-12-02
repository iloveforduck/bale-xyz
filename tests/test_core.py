"""Tests for peers, sessions, errors and the Bot API wire format."""

from __future__ import annotations

import asyncio

import httpx
import pytest

from balexyz.botapi import BotApi, _prepare
from balexyz.errors import BotApiError, SessionError
from balexyz.peers import Peer, split_peer
from balexyz.session import Session


class TestPeer:
    def test_wire_form(self) -> None:
        peer = Peer.parse("555|2")
        assert (peer.id, peer.type) == (555, 2)
        assert str(peer) == "555|2"
        assert peer.is_group

    def test_bare_int_defaults_to_user(self) -> None:
        assert Peer.parse(42) == Peer(42, 1)

    def test_bare_string_int(self) -> None:
        assert Peer.parse("42") == Peer(42, 1)

    def test_negative_ids(self) -> None:
        assert Peer.parse("-100|3") == Peer(-100, 3)

    def test_kind_names(self) -> None:
        assert Peer(1, 1).kind == "user"
        assert Peer(1, 3).kind == "channel"
        assert Peer(1, 5).kind == "supergroup"
        assert Peer(1, 5).is_group

    def test_to_dict_includes_access_hash(self) -> None:
        assert Peer(1, 1, 7).to_dict() == {"id": 1, "type": 1, "accessHash": 7}
        assert Peer(1, 1).to_dict() == {"id": 1, "type": 1}

    def test_rejects_garbage(self) -> None:
        with pytest.raises(ValueError):
            Peer.parse("not-a-peer")
        with pytest.raises(ValueError):
            Peer.parse("1|")

    def test_split_peer(self) -> None:
        assert split_peer("9|4") == (9, 4)


class TestSession:
    def test_parse(self) -> None:
        session = Session.parse("123:abc.def.ghi")
        assert session.user_id == 123
        assert session.jwt == "abc.def.ghi"
        assert str(session) == "123:abc.def.ghi"

    def test_parse_rejects_invalid(self) -> None:
        with pytest.raises(SessionError):
            Session.parse("no-colon")

    def test_jwt_extraction(self) -> None:
        token = (
            "eyJhbGciOiJIUzI1NiJ9"
            ".eyJwYXlsb2FkIjp7InVzZXJfaWQiOjU1NX19"
            ".signature"
        )
        parsed = Session._parse_jwt_session(token)
        assert parsed == (555, token)

    def test_jwt_without_user_id(self) -> None:
        assert Session._parse_jwt_session("a.eyJ4IjoxfQ.c") is None


class TestPrepare:
    def test_drops_none(self) -> None:
        assert _prepare({"a": 1, "b": None}) == {"a": 1}

    def test_bools_become_strings(self) -> None:
        assert _prepare({"x": True}) == {"x": "true"}

    def test_reply_markup_serialised(self) -> None:
        markup = {"inline_keyboard": [[{"text": "hi"}]]}
        prepared = _prepare({"reply_markup": markup})
        assert prepared["reply_markup"].startswith("{")


class TestBotApi:
    def _api(self, handler) -> BotApi:
        client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
        return BotApi("123:token", http_client=client)

    def test_success(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            assert request.url.path == "/bot123:token/sendMessage"
            return httpx.Response(200, json={"ok": True, "result": {"message_id": 5}})

        api = self._api(handler)
        result = asyncio.run(api.send_message("42|1", "hi"))
        assert result == {"message_id": 5}
        asyncio.run(api.close())

    def test_error_raises(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            return httpx.Response(
                401,
                json={"ok": False, "error_code": 401, "description": "Unauthorized"},
            )

        api = self._api(handler)
        with pytest.raises(BotApiError) as info:
            asyncio.run(api.get_me())
        assert info.value.code == 401
        asyncio.run(api.close())

    def test_token_in_endpoint(self) -> None:
        assert BotApi("77:zzz").endpoint == "https://tapi.bale.ai/bot77:zzz"
