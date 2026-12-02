"""Peer (chat identifier) helpers for Bale.

Bale identifies a conversation by ``(id, type)`` where ``type`` is one of:

===== =========== =========================================================
type  meaning     notes
===== =========== =========================================================
1     user        private chat with a user
2     group       legacy group
3     channel     broadcast channel
4     bot         bot account
5     supergroup  modern supergroup
6     thread      forum-style thread
===== =========== =========================================================

Three textual forms are accepted everywhere in bale xyz:

``"12345|1"``
    The canonical wire form (``id|type``).
``12345`` or ``"12345"``
    A bare id, assumed to be a user.
``@username`` / ``"me"``
    Resolved lazily by the client.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

PEER_USER = 1
PEER_GROUP = 2
PEER_CHANNEL = 3
PEER_BOT = 4
PEER_SUPERGROUP = 5
PEER_THREAD = 6

_TYPE_NAMES = {
    PEER_USER: "user",
    PEER_GROUP: "group",
    PEER_CHANNEL: "channel",
    PEER_BOT: "bot",
    PEER_SUPERGROUP: "supergroup",
    PEER_THREAD: "thread",
}
_NAME_TYPES = {v: k for k, v in _TYPE_NAMES.items()}

_PEER_RE = re.compile(r"^(?P<id>-?\d+)\|(?P<type>\d+)$")
_BARE_ID_RE = re.compile(r"^-?\d+$")


@dataclass(frozen=True, slots=True)
class Peer:
    """A Bale conversation identifier."""

    id: int
    type: int = PEER_USER
    access_hash: int = 0

    def __str__(self) -> str:
        return f"{self.id}|{self.type}"

    @property
    def kind(self) -> str:
        return _TYPE_NAMES.get(self.type, "unknown")

    @property
    def is_user(self) -> bool:
        return self.type in (PEER_USER, PEER_BOT)

    @property
    def is_group(self) -> bool:
        return self.type in (PEER_GROUP, PEER_SUPERGROUP)

    @property
    def is_channel(self) -> bool:
        return self.type == PEER_CHANNEL

    def to_dict(self) -> dict[str, int]:
        """Wire representation for ``struct.Peer``."""
        data: dict[str, int] = {"id": self.id, "type": self.type}
        if self.access_hash:
            data["accessHash"] = self.access_hash
        return data

    @classmethod
    def parse(cls, value: Any, default_type: int = PEER_USER) -> Peer:
        """Parse ``int``, ``str`` or ``Peer`` into a :class:`Peer`."""
        if isinstance(value, Peer):
            return value
        if isinstance(value, int):
            return cls(value, default_type)
        if isinstance(value, str):
            text = value.strip()
            match = _PEER_RE.match(text)
            if match:
                return cls(int(match.group("id")), int(match.group("type")))
            if _BARE_ID_RE.match(text):
                return cls(int(text), default_type)
            lowered = text.casefold()
            if lowered in _NAME_TYPES:
                raise ValueError(f"a type name is not a peer: {value!r}")
        raise ValueError(
            f"cannot parse {value!r} as a peer; expected 'id|type' or an integer"
        )


def peer_type_for(username_or_kind: str) -> int:
    """Map ``"group"``/``"channel"``/... to the numeric peer type."""
    return _NAME_TYPES.get(username_or_kind.strip().casefold(), PEER_USER)


def split_peer(value: Any) -> tuple[int, int]:
    """Return ``(id, type)`` for any accepted peer form."""
    peer = Peer.parse(value)
    return peer.id, peer.type


__all__ = [
    "PEER_BOT",
    "PEER_CHANNEL",
    "PEER_GROUP",
    "PEER_SUPERGROUP",
    "PEER_THREAD",
    "PEER_USER",
    "Peer",
    "peer_type_for",
    "split_peer",
]
