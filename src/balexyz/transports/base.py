"""Transport abstraction shared by the WebSocket and gRPC-web links."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class BaseTransport(ABC):
    """A bidirectional RPC link that multiplexes requests by index."""

    @property
    @abstractmethod
    def connected(self) -> bool:
        """Whether the underlying connection is currently open."""

    @abstractmethod
    async def connect(self) -> None:
        """Open the connection and start the reader/keepalive tasks."""

    @abstractmethod
    async def close(self) -> None:
        """Cancel background tasks and close the socket."""

    @abstractmethod
    async def request_raw(self, service: str, method: str, payload: bytes) -> bytes:
        """Send pre-encoded bytes and return the raw response bytes."""

    @abstractmethod
    async def send_raw(self, type_name: str, payload: dict[str, Any]) -> None:
        """Send a bare protobuf message (used for ``KeepAliveRequest``)."""


__all__ = ["BaseTransport"]
