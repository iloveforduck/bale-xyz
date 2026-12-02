"""RPC surface: turns dynamic protobuf schemas into awaitable methods.

``RpcClient`` owns a transport and knows how to encode a request from plain
Python data, ship it, and decode the reply into a live protobuf message.
Every one of the ~680 bundled RPCs is reachable through :meth:`call`, and
:meth:`invoke` offers a dict-in/dict-out variant for scripting.
"""

from __future__ import annotations

import logging
from typing import Any

from balexyz import dynamic
from balexyz.errors import RpcError
from balexyz.transports.base import BaseTransport

log = logging.getLogger("balexyz.rpc")


class RpcClient:
    """Low-level request/response driver over a transport."""

    def __init__(self, transport: BaseTransport) -> None:
        self.transport = transport

    # -- raw ---------------------------------------------------------------
    async def call_raw(self, service: str, method: str, payload: bytes) -> bytes:
        """Send pre-encoded bytes for ``service.method`` and return raw bytes."""
        return await self.transport.request_raw(service, method, payload)

    async def call(
        self,
        service: str,
        method: str,
        payload: dict[str, Any] | None = None,
        *,
        raw: bool = False,
    ) -> Any:
        """Invoke an RPC and return its decoded response message.

        Parameters
        ----------
        service, method:
            Canonical Bale RPC identifiers, e.g.
            ``"bale.messaging.v2.Messaging"`` / ``"SendMessage"``.
        payload:
            Plain Python dict matching the request schema.  Nested dicts are
            filled recursively; lists map to repeated fields.
        raw:
            When true the undecoded response bytes are returned instead.
        """
        encoded = dynamic.encode(service, method, payload or {})
        body = await self.transport.request_raw(service, method, encoded)
        if raw:
            return body
        return dynamic.decode(service, method, body)

    async def invoke(
        self, service: str, method: str, payload: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """Like :meth:`call` but returns a JSON-friendly ``dict``."""
        message = await self.call(service, method, payload)
        return dynamic.to_dict(message)

    # -- ergonomic dynamic access -----------------------------------------
    def method_proxy(self, service: str) -> _ServiceProxy:
        """Return an attribute-style proxy: ``rpc.service('ns.Svc').Method({...})``."""
        return _ServiceProxy(self, service)


class _ServiceProxy:
    """``await rpc.service("bale.users.v1.Users").GetMe({})``"""

    __slots__ = ("_rpc", "_service")

    def __init__(self, rpc: RpcClient, service: str) -> None:
        self._rpc = rpc
        self._service = service

    def __getattr__(self, name: str) -> Any:
        if name.startswith("_"):
            raise AttributeError(name)
        known = dynamic.INDEX.methods(self._service)
        if name not in known:
            lowered = {k.casefold(): k for k in known}
            resolved = lowered.get(name.casefold())
            if resolved is None:
                raise AttributeError(
                    f"{self._service} has no method {name!r}; "
                    f"try one of: {', '.join(list(known)[:12])}"
                )
            name = resolved

        async def _call(payload: dict[str, Any] | None = None, **kwargs: Any) -> Any:
            data = dict(payload or {})
            data.update(kwargs)
            return await self._rpc.call(self._service, name, data)

        _call.__name__ = name
        return _call

    def __dir__(self) -> list[str]:
        return sorted(dynamic.INDEX.methods(self._service))


__all__ = ["RpcClient", "RpcError"]
