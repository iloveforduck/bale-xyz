"""Multiplexed WebSocket RPC transport for Bale's web protocol.

Bale's web client talks to ``wss://next-ws.bale.ai/ws/`` and wraps every call
in a ``request.Request`` / ``response.Response`` envelope:

.. code-block:: text

    request  { ws_request { service_name, method, payload, metadata, index } }
    response { ws_response { error, response, index } }
    update   { ws_update   { update } }

Requests are multiplexed by ``index``; responses arrive out of order and are
matched back to the future that issued them.  Unsolicited ``ws_update``
frames are pushed onto an :class:`asyncio.Queue` and dispatched to listeners.
"""

from __future__ import annotations

import asyncio
import logging
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from typing import Any

from balexyz.dynamic import decode_named, encode_named, to_dict
from balexyz.errors import ClientStateError, RpcError
from balexyz.transports.base import BaseTransport

try:  # websockets >= 13
    from websockets.asyncio.client import ClientConnection, connect
    from websockets.typing import Origin
except ImportError:  # pragma: no cover - legacy websockets
    from websockets.client import WebSocketClientProtocol as ClientConnection  # type: ignore
    from websockets.client import connect  # type: ignore
    from websockets.typing import Origin  # type: ignore

log = logging.getLogger("balexyz.transport.ws")

UpdateHandler = Callable[[dict[str, Any]], Awaitable[None] | None]

API_KEY = "C28D46DC4C3A7A26564BFCC48B929086A95C93C98E789A19847BEE8627DE4E7D"
DEFAULT_URI = "wss://next-ws.bale.ai/ws/"
DEFAULT_ORIGIN = "https://web.bale.ai"
DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
)


@dataclass(slots=True)
class _Pending:
    future: asyncio.Future[bytes]
    service: str
    method: str
    created: float = field(default_factory=time.monotonic)


class WebSocketTransport(BaseTransport):
    """Async WebSocket link to Bale, multiplexing RPCs by index."""

    _last_index = 0

    def __init__(
        self,
        access_token: str,
        *,
        uri: str = DEFAULT_URI,
        origin: str = DEFAULT_ORIGIN,
        timeout: float = 30.0,
        app_version: int = 189009,
        browser_type: str = "1",
        browser_version: str = "158.0.0.0",
        os_type: str = "3",
        language: str = "fa",
        keepalive_interval: float = 15.0,
        user_agent: str = DEFAULT_USER_AGENT,
        api_key: str = API_KEY,
        on_update: UpdateHandler | None = None,
    ) -> None:
        self.access_token = access_token
        self.uri = uri
        self.origin = origin
        self.timeout = max(1.0, timeout)
        self.keepalive_interval = max(1.0, keepalive_interval)
        self.user_agent = user_agent
        self.api_key = api_key
        self._app_version = app_version
        self._browser_type = browser_type
        self._browser_version = browser_version
        self._os_type = os_type
        self.language = language

        self._socket: ClientConnection | None = None
        self._reader_task: asyncio.Task[None] | None = None
        self._keepalive_task: asyncio.Task[None] | None = None
        self._pending: dict[int, _Pending] = {}
        self._next_index = 0
        self._send_lock = asyncio.Lock()
        self._handlers: list[UpdateHandler] = []
        if on_update is not None:
            self._handlers.append(on_update)

        self.updates: asyncio.Queue[dict[str, Any]] = asyncio.Queue()
        self._metadata: dict[str, Any] = {}
        self.closed = asyncio.Event()

    # -- lifecycle --------------------------------------------------------
    @property
    def connected(self) -> bool:
        return self._socket is not None

    def add_update_handler(self, handler: UpdateHandler) -> None:
        self._handlers.append(handler)

    def remove_update_handler(self, handler: UpdateHandler) -> None:
        try:
            self._handlers.remove(handler)
        except ValueError:
            pass

    def next_index(self) -> int:
        """Allocate a request index, unique for this transport instance."""
        self._next_index += 1
        return self._next_index

    def _build_metadata(self) -> dict[str, Any]:
        """Build the per-connection metadata block.

        Captured from the real web client (HAR): *every* value is a
        ``string_value`` — including ``browser_version``, which is a Chrome
        version string such as ``"158.0.0.0"``, not a number.  The server
        mirrors each key under an ``mt_`` prefix plus ``language``.
        """
        session_id = str(int(time.time() * 1000))
        base = {
            "app_version": str(self._app_version),
            "browser_type": str(self._browser_type),
            "browser_version": self._browser_version,
            "os_type": str(self._os_type),
            "session_id": session_id,
        }
        pairs: list[dict[str, Any]] = [
            {"key": k, "value": {"string_value": v}} for k, v in base.items()
        ]
        pairs += [
            {"key": f"mt_{k}", "value": {"string_value": v}} for k, v in base.items()
        ]
        pairs += [
            {"key": "language", "value": {"string_value": self.language}},
            {"key": "mt_language", "value": {"string_value": self.language}},
        ]
        return {"key_values": pairs}

    async def connect(self) -> None:
        if self._socket is not None:
            return
        self._metadata = self._build_metadata()
        headers = {
            "Cookie": f"access_token={self.access_token}",
            "Accept-Language": "fa,en-US;q=0.9,en;q=0.8",
            "User-Agent": self.user_agent,
            "Origin": self.origin,
        }
        log.debug("connecting to %s", self.uri)
        self._socket = await connect(
            self.uri,
            origin=Origin(self.origin),
            additional_headers=headers,
            user_agent_header=self.user_agent,
            compression=None,
            max_size=None,
        )
        self.closed.clear()
        self._reader_task = asyncio.create_task(self._reader(), name="balexyz-ws-reader")
        await self.keepalive()
        self._keepalive_task = asyncio.create_task(
            self._keepalive_loop(), name="balexyz-ws-keepalive"
        )

    async def close(self) -> None:
        socket, self._socket = self._socket, None
        tasks = [
            t
            for t in (self._keepalive_task, self._reader_task)
            if t is not None and t is not asyncio.current_task()
        ]
        for task in tasks:
            task.cancel()
        self._keepalive_task = self._reader_task = None
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
        if socket is not None:
            try:
                await socket.close()
            except Exception:  # pragma: no cover - best effort
                pass
        self._fail_pending(ClientStateError("Bale WebSocket closed"))
        self.closed.set()

    async def __aenter__(self) -> WebSocketTransport:
        await self.connect()
        return self

    async def __aexit__(self, *exc: object) -> None:
        await self.close()

    # -- requests ---------------------------------------------------------
    async def keepalive(self) -> None:
        await self.send_raw(
            "request.KeepAliveRequest",
            {"payloads": {"value_should_2": 2}},
        )

    async def send_raw(self, type_name: str, payload: dict[str, Any]) -> None:
        socket = self._socket
        if socket is None:
            raise ClientStateError("Bale WebSocket is not connected")
        await self._send(encode_named(type_name, payload))

    async def _send(self, data: bytes) -> None:
        socket = self._socket
        if socket is None:
            raise ClientStateError("Bale WebSocket is not connected")
        async with self._send_lock:
            await socket.send(data)

    async def request_raw(self, service: str, method: str, payload: bytes) -> bytes:
        """Send an encoded request body, return the raw response body."""
        index = self.next_index()
        future: asyncio.Future[bytes] = (
            asyncio.get_running_loop().create_future()
        )
        self._pending[index] = _Pending(future=future, service=service, method=method)
        envelope = {
            "ws_request": {
                "service_name": service,
                "method": method,
                "payload": payload,
                "metadata": self._metadata,
                "index": index,
            }
        }
        try:
            await self._send(encode_named("request.Request", envelope))
            return await asyncio.wait_for(future, timeout=self.timeout)
        except TimeoutError as error:
            raise ClientStateError(
                f"timed out after {self.timeout:.0f}s waiting for "
                f"{service}/{method} (index {index})"
            ) from error
        finally:
            self._pending.pop(index, None)

    # -- reader -----------------------------------------------------------
    async def _reader(self) -> None:
        socket = self._socket
        if socket is None:
            return
        try:
            async for incoming in socket:
                if isinstance(incoming, str):
                    continue
                try:
                    await self._dispatch(bytes(incoming))
                except Exception:  # pragma: no cover - never kill the reader
                    log.exception("failed to handle frame")
        except asyncio.CancelledError:
            raise
        except Exception as error:
            log.debug("reader stopped: %s", error)
            self._fail_pending(error)
        finally:
            if self._socket is socket:
                self._socket = None
                if self._keepalive_task is not None:
                    self._keepalive_task.cancel()
                self.closed.set()

    async def _dispatch(self, data: bytes) -> None:
        response = decode_named("response.Response", data)

        if response.HasField("ws_update"):
            update = to_dict(response.ws_update)
            await self.updates.put(update)
            for handler in list(self._handlers):
                try:
                    result = handler(update)
                    if asyncio.iscoroutine(result):
                        await result
                except Exception:  # pragma: no cover - user handler errors
                    log.exception("update handler raised")
            return

        if not response.HasField("ws_response"):
            return
        ws_response = response.ws_response
        pending = self._pending.get(int(ws_response.index))
        if pending is None or pending.future.done():
            return
        if ws_response.HasField("error"):
            err = ws_response.error
            code = int(getattr(err, "code", -1))
            message = str(getattr(err, "message", "") or "Unknown RPC error")
            pending.future.set_exception(
                RpcError(code, message, reason=f"{pending.service}/{pending.method}")
            )
            return
        pending.future.set_result(bytes(ws_response.response))

    # -- keepalive --------------------------------------------------------
    async def _keepalive_loop(self) -> None:
        try:
            while True:
                await asyncio.sleep(self.keepalive_interval)
                if self._socket is None:
                    return
                try:
                    await self.keepalive()
                except Exception:  # pragma: no cover - transient
                    log.debug("keepalive failed", exc_info=True)
        except asyncio.CancelledError:
            raise

    def _fail_pending(self, error: BaseException) -> None:
        for pending in self._pending.values():
            if not pending.future.done():
                pending.future.set_exception(error)
        self._pending.clear()


__all__ = ["API_KEY", "DEFAULT_ORIGIN", "DEFAULT_URI", "WebSocketTransport"]
