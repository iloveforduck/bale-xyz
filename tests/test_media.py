"""Uploads, media and document-message encoding.

These tests pin the *shape* of the ``documentMessage`` payload against the
recovered protocol: ``fileId``/``accessHash`` are bare int64 fields, the caption
field is singular, and the media ``ext`` oneof selects the render kind.
"""

from __future__ import annotations

import pathlib

import pytest

from balexyz import Client, dynamic
from balexyz.dynamic import _fill
from balexyz.helpers import build_document_message


def _reply(service: str, method: str, payload: dict):
    message = dynamic.response_type(service, method)()
    _fill(message, payload)
    return message


def test_document_message_field_types() -> None:
    """Pin the field numbers/types the web client actually uses."""
    body = build_document_message(
        file_id=7,
        access_hash=0,
        name="a.pdf",
        size=10,
        caption="hi",
        kind="photo",
    )
    doc = body["documentMessage"]
    assert doc["fileId"] == 7
    assert doc["fileSize"] == 10
    assert doc["caption"] == {"text": "hi"}
    # protobuf3 drops all-default sub-messages, so the builder must emit
    # non-zero metadata for the variant to reach the wire at all.
    assert doc["ext"] == {"documentExPhoto": {"w": 1, "h": 1}}

    # It must survive a real encode/decode round-trip.
    encoded = dynamic.encode("bale.messaging.v2.Messaging", "SendMessage", {
        "peer": {"id": 1, "type": 1},
        "rid": 1,
        "message": body,
    })
    assert encoded  # non-empty

    request = dynamic.request_type("bale.messaging.v2.Messaging", "SendMessage")()
    request.ParseFromString(encoded)
    assert request.message.documentMessage.fileId == 7
    assert request.message.documentMessage.caption.text == "hi"
    # The recovered protocol has no declared oneofs, so ``ext`` is a plain
    # optional message: check that the photo variant is the one set.
    assert request.message.documentMessage.ext.HasField("documentExPhoto")


def test_document_message_rejects_unknown_kind() -> None:
    with pytest.raises(ValueError, match="unknown media kind"):
        build_document_message(
            file_id=1, access_hash=0, name="x", size=1, kind="hologram"
        )


@pytest.mark.parametrize(
    ("kind", "oneof"),
    [
        ("photo", "documentExPhoto"),
        ("video", "documentExVideo"),
        ("voice", "documentExVoice"),
        ("gif", "documentExGif"),
        ("audio", "documentExAudio"),
    ],
)
def test_every_media_ext(kind: str, oneof: str) -> None:
    body = build_document_message(file_id=1, access_hash=0, name="x", size=1, kind=kind)
    ext = body["documentMessage"]["ext"]
    assert list(ext) == [oneof]
    assert ext[oneof]  # never empty, otherwise protobuf omits it


class _FakeClient:
    """Client with a stubbed RPC layer that records what would hit the wire."""

    def __init__(self) -> None:
        self.client = Client("256049633:eyJhbGciOiJIUzI1NiJ9.p.s", session_dir="")
        self.calls: list[tuple[str, str, dict]] = []
        self.puts: list[tuple[str, int, int | None]] = []

        async def fake_call(service: str, method: str, payload: dict | None = None):
            self.calls.append((service, method, dict(payload or {})))
            if method == "GetNasimFileUploadUrl":
                return _reply(
                    service,
                    method,
                    {
                        "fileId": 99887766,
                        "url": "https://nasim.ble.ir/put/abc",
                        "duplicate": False,
                        "chunkSize": 1048576,
                    },
                )
            return _reply(service, method, {})

        async def fake_upload(url: str, payload: bytes, *, chunk_size=None):
            self.puts.append((url, len(payload), chunk_size))

        self.client.call = fake_call  # type: ignore[method-assign]
        self.client.grpc.upload = fake_upload  # type: ignore[method-assign]

    async def close(self) -> None:
        await self.client.close()


@pytest.mark.asyncio
async def test_upload_file_three_steps(tmp_path: pathlib.Path) -> None:
    fake = _FakeClient()
    target = tmp_path / "doc.pdf"
    target.write_bytes(b"%PDF-1.4 body" * 4)

    try:
        info = await fake.client.upload_file(target)
    finally:
        await fake.close()

    # step 1: slot request
    service, method, payload = fake.calls[0]
    assert (service, method) == ("ai.bale.server.Files", "GetNasimFileUploadUrl")
    assert payload["name"] == "doc.pdf"
    assert payload["expectedSize"] == target.stat().st_size
    assert payload["mimeType"] == "application/octet-stream"
    # step 2: the bytes actually got PUT, with the server's block size
    assert fake.puts == [("https://nasim.ble.ir/put/abc", target.stat().st_size, 1048576)]
    # step 3: usable reference returned
    assert info["file_id"] == 99887766
    assert info["duplicate"] is False


@pytest.mark.asyncio
async def test_upload_skips_put_when_duplicate(tmp_path: pathlib.Path) -> None:
    fake = _FakeClient()
    target = tmp_path / "same.bin"
    target.write_bytes(b"abc")

    async def dup_call(service: str, method: str, payload: dict | None = None):
        fake.calls.append((service, method, dict(payload or {})))
        return _reply(service, method, {
            "fileId": 5, "url": "https://nasim/put/x", "duplicate": True, "chunkSize": 4096,
        })

    fake.client.call = dup_call  # type: ignore[method-assign]
    try:
        info = await fake.client.upload_file(target)
    finally:
        await fake.close()

    assert info["duplicate"] is True
    assert info["file_id"] == 5
    assert fake.puts == []  # server already has the bytes


@pytest.mark.asyncio
async def test_upload_requires_exactly_one_source() -> None:
    fake = _FakeClient()
    try:
        with pytest.raises(ValueError, match="exactly one"):
            await fake.client.upload_file()
        with pytest.raises(ValueError, match="exactly one"):
            await fake.client.upload_file("x", data=b"y")
    finally:
        await fake.close()


@pytest.mark.asyncio
async def test_send_photo_uses_photo_ext(tmp_path: pathlib.Path) -> None:
    fake = _FakeClient()
    target = tmp_path / "cat.jpg"
    target.write_bytes(b"\xff\xd8\xff" + b"0" * 32)

    try:
        await fake.client.send_photo("987654321|1", target, caption="kitty")
    finally:
        await fake.close()

    service, method, payload = fake.calls[-1]
    assert (service, method) == ("bale.messaging.v2.Messaging", "SendMessage")
    doc = payload["message"]["documentMessage"]
    assert doc["mimeType"] == "image/jpeg"
    assert doc["caption"] == {"text": "kitty"}
    assert list(doc["ext"]) == ["documentExPhoto"]
    assert payload["peer"] == {"id": 987654321, "type": 1}


@pytest.mark.asyncio
async def test_send_file_accepts_raw_bytes() -> None:
    fake = _FakeClient()
    try:
        await fake.client.send_file("987654321|1", data=b"inline", name="a.txt", mime_type="text/plain")
    finally:
        await fake.close()

    _, _, payload = fake.calls[-1]
    doc = payload["message"]["documentMessage"]
    assert doc["name"] == "a.txt"
    assert doc["fileSize"] == 6
    # plain document: no ext oneof at all
    assert "ext" not in doc


@pytest.mark.asyncio
async def test_send_document_no_ext_document_key() -> None:
    """``len(body) == 1`` matters: Message is a oneof, two keys would collide."""
    fake = _FakeClient()
    try:
        await fake.client.send_document("1|1", b"x", name="x.bin")
    finally:
        await fake.close()
    body = fake.calls[-1][2]["message"]
    content = [k for k in body if not k.startswith("_")]
    assert content == ["documentMessage"]
