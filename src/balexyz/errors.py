"""Typed exception hierarchy for bale xyz."""

from __future__ import annotations

from typing import Any


class BaleError(Exception):
    """Base class for every error raised by bale xyz."""


class ClientStateError(BaleError):
    """The client is not connected, not authorised, or otherwise unusable."""


class SessionError(BaleError):
    """Session string or cookie extraction failed."""


class TransportError(BaleError):
    """The underlying WebSocket / HTTP link failed."""


class RpcError(BaleError):
    """A remote RPC returned an application-level error."""

    def __init__(
        self,
        code: int,
        message: str,
        *,
        reason: str | None = None,
        details: Any = None,
    ) -> None:
        self.code = code
        self.message = message
        self.reason = reason
        self.details = details
        location = f" [{reason}]" if reason else ""
        super().__init__(f"({code}) {message}{location}")

    def __str__(self) -> str:  # pragma: no cover - cosmetic
        return f"({self.code}) {self.message}"


class AuthError(RpcError):
    """Authentication or session handling failed."""


class BotApiError(BaleError):
    """The Bot API (``https://tapi.bale.ai``) returned ``ok: false``."""

    def __init__(self, code: int, description: str, *, method: str | None = None) -> None:
        self.code = code
        self.description = description
        self.method = method
        prefix = f"{method}: " if method else ""
        super().__init__(f"{prefix}({code}) {description}")


class FloodWait(RpcError):
    """Rate limited; retry after ``seconds``."""

    def __init__(self, seconds: int, message: str = "Too many requests", **kw: Any) -> None:
        self.seconds = seconds
        super().__init__(429, message, **kw)


__all__ = [
    "AuthError",
    "BaleError",
    "BotApiError",
    "ClientStateError",
    "FloodWait",
    "RpcError",
    "SessionError",
    "TransportError",
]
