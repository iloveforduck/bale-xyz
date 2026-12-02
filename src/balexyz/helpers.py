"""Small builders that turn friendly Python values into Bale message bodies."""

from __future__ import annotations

from typing import Any

# Message content variants understood by ``Message`` (the union used by
# SendMessage).  Kept as a plain tuple so callers can validate cheaply.
CONTENT_FIELDS = (
    "textMessage",
    "documentMessage",
    "stickerMessage",
    "jsonMessage",
    "binaryMessage",
    "orderMessage",
    "purchaseMessage",
    "serviceMessage",
    "templateMessage",
    "pollMessage",
    "giftPacketMessage",
    "locationMessage",
    "liveMessage",
    "story",
)


def build_text_message(text: str, *, mentions: list[int] | None = None) -> dict[str, Any]:
    """Build a ``Message`` union containing plain text."""
    body: dict[str, Any] = {"text": text}
    if mentions:
        body["mentions"] = mentions
    return {"textMessage": body}


# The ``ext`` oneof on ``documentMessage`` selects how the client renders the
# file.  Field names come straight from the recovered protocol AST.
DOCUMENT_EXT_FIELDS = (
    "documentExPhoto",
    "documentExVideo",
    "documentExVoice",
    "documentExGif",
    "documentExAudio",
)

_KIND_TO_EXT = {
    "photo": "documentExPhoto",
    "video": "documentExVideo",
    "voice": "documentExVoice",
    "gif": "documentExGif",
    "audio": "documentExAudio",
}


def build_document_message(
    *,
    file_id: int,
    access_hash: int,
    name: str,
    mime_type: str = "application/octet-stream",
    size: int = 0,
    caption: str | None = None,
    kind: str | None = None,
    width: int = 0,
    height: int = 0,
    duration: int = 0,
) -> dict[str, Any]:
    """Build a ``Message`` union containing a file attachment.

    Verified against the recovered protocol: ``fileId`` / ``accessHash`` are
    plain ``int64`` fields (not ``{value: ...}`` wrappers), ``fileSize`` is an
    ``int32``, and the caption field is singular — ``caption``, not
    ``captions``.

    ``kind`` selects the ``ext`` variant so the recipient renders the file as a
    photo, video, voice note, GIF or audio track instead of a plain document.
    Accepts ``"photo"``, ``"video"``, ``"voice"``, ``"gif"`` or ``"audio"``.

    ``width`` / ``height`` / ``duration`` matter: an *empty* sub-message
    serialises to zero bytes and would be dropped by protobuf, so a media
    variant needs at least one real value to appear on the wire. When the
    caller supplies none, a ``1×1`` placeholder (or ``1s`` for voice) is used so
    the variant survives the round-trip.
    """
    document: dict[str, Any] = {
        "fileId": int(file_id),
        "accessHash": int(access_hash),
        "name": name,
        "mimeType": mime_type,
        "fileSize": int(size),
    }
    if caption:
        document["caption"] = {"text": caption}
    if kind:
        key = _KIND_TO_EXT.get(kind.lower())
        if key is None:
            raise ValueError(
                f"unknown media kind {kind!r}; expected one of {sorted(_KIND_TO_EXT)}"
            )
        variant: dict[str, Any] = {}
        if key in {"documentExPhoto", "documentExVideo", "documentExGif"}:
            # protobuf3 drops all-default sub-messages, so guarantee non-zero.
            variant["w"] = int(width) if width else 1
            variant["h"] = int(height) if height else 1
        if key in {"documentExVideo", "documentExGif", "documentExVoice", "documentExAudio"}:
            variant["duration"] = int(duration) if duration else 1
        document["ext"] = {key: variant}
    return {"documentMessage": document}


def build_sticker_message(sticker_id: int, access_hash: int = 0) -> dict[str, Any]:
    """Build a ``Message`` union containing a sticker."""
    body: dict[str, Any] = {"stickerId": {"value": sticker_id}}
    if access_hash:
        body["stickerCollectionAccessHash"] = {"value": access_hash}
    return {"stickerMessage": body}


def build_json_message(payload: Any) -> dict[str, Any]:
    """Build a ``Message`` union carrying structured JSON (bot cards, forms)."""
    import json

    if not isinstance(payload, str):
        payload = json.dumps(payload, ensure_ascii=False)
    return {"jsonMessage": {"json": payload}}


def message_text(raw: Any) -> str:
    """Extract readable text from any ``Message``-shaped mapping."""
    if not isinstance(raw, dict):
        return ""
    text = raw.get("textMessage") or {}
    if isinstance(text, dict):
        return str(text.get("text") or "")
    for value in raw.values():
        if isinstance(value, dict):
            inner = message_text(value)
            if inner:
                return inner
    return ""


def unwrap(value: Any) -> Any:
    """Unwrap Bale's ``{value: ...}`` optional wrappers."""
    if isinstance(value, dict):
        if "value" in value:
            return value["value"]
        if "text" in value:
            return value["text"]
    return value


__all__ = [
    "CONTENT_FIELDS",
    "DOCUMENT_EXT_FIELDS",
    "build_document_message",
    "build_json_message",
    "build_sticker_message",
    "build_text_message",
    "message_text",
    "unwrap",
]
