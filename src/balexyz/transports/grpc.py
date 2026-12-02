"""Asynchronous gRPC-web transport for Bale RPC calls.

Bale exposes every RPC as a plain gRPC-web unary endpoint at
``https://next-ws.bale.ai/<service>/<method>``.  This transport is used for
everything that must work *before* a WebSocket session exists (phone login,
code validation, sign-up) and for one-shot calls where opening a socket is
overkill.

Frames are the standard gRPC-web layout: a 5-byte header
(``flags | length`` big-endian) followed by the protobuf body.  Trailers use
flag ``0x80``.
"""

from __future__ import annotations

import asyncio
import time
from collections.abc import AsyncIterator, Mapping
from typing import Any
from urllib.parse import unquote

import httpx

from balexyz.dynamic import decode, encode, to_dict
from balexyz.errors import RpcError
from balexyz.transports.base import BaseTransport

_RETRIABLE = {408, 409, 425, 429}
_DEFAULT_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36"
)


class GrpcTransport(BaseTransport):
    """Unary and streaming RPCs over Bale's gRPC-web endpoint."""

    def __init__(
        self,
        *,
        base_url: str = "https://next-ws.bale.ai",
        origin: str = "https://web.bale.ai",
        app_version: str = "113466",
        browser_type: str = "1",
        browser_version: str = "138.0.0.0",
        os_type: str = "3",
        timeout: float = 30.0,
        max_retries: int = 1,
        retry_delay: float = 0.4,
        user_agent: str = _DEFAULT_UA,
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = max(1.0, timeout)
        self.max_retries = max(0, max_retries)
        self.retry_delay = max(0.0, retry_delay)
        self._owns_client = http_client is None
        self._client = http_client or httpx.AsyncClient()
        self._access_token: str | None = None
        session_id = str(int(time.time() * 1000))
        self._headers = {
            "content-type": "application/grpc-web+proto",
            "user-agent": user_agent,
            "app_version": app_version,
            "browser_type": browser_type,
            "browser_version": browser_version,
            "os_type": os_type,
            "mt_app_version": app_version,
            "mt_browser_type": browser_type,
            "mt_browser_version": browser_version,
            "mt_os_type": os_type,
            "mt_session_id": session_id,
            "origin": origin,
            "session_id": session_id,
        }

    # -- lifecycle --------------------------------------------------------
    @property
    def connected(self) -> bool:
        return not self._client.is_closed

    async def connect(self) -> None:
        if self._client.is_closed:
            self._client = httpx.AsyncClient()

    async def close(self) -> None:
        if self._owns_client and not self._client.is_closed:
            await self._client.aclose()

    async def __aenter__(self) -> GrpcTransport:
        await self.connect()
        return self

    async def __aexit__(self, *exc: object) -> None:
        await self.close()

    def set_access_token(self, token: str | None) -> None:
        """Authenticate subsequent requests with a session JWT."""
        self._access_token = token

    # -- raw transport API ------------------------------------------------
    async def send_raw(self, type_name: str, payload: dict[str, Any]) -> None:
        raise NotImplementedError("the gRPC-web link is request/response only")

    async def request_raw(self, service: str, method: str, payload: bytes) -> bytes:
        return await self._post(
            service, method, payload, access_token=self._access_token
        )

    # -- high level -------------------------------------------------------
    async def call(
        self,
        service: str,
        method: str,
        payload: dict[str, Any] | None = None,
        *,
        access_token: str | None = None,
        raw: bool = False,
    ) -> Any:
        """Encode, send and decode a single unary RPC."""
        body = encode(service, method, payload or {})
        data = await self._post(
            service,
            method,
            body,
            access_token=access_token or self._access_token,
        )
        return data if raw else decode(service, method, data)

    async def call_named(
        self,
        service: str,
        method: str,
        payload: dict[str, Any] | None = None,
        *,
        access_token: str | None = None,
    ) -> dict[str, Any]:
        """Like :meth:`call` but returns a JSON-friendly dict."""
        return to_dict(await self.call(service, method, payload, access_token=access_token))

    async def call_unknown(
        self,
        service: str,
        method: str,
        payload: dict[str, Any] | None = None,
        *,
        access_token: str | None = None,
    ) -> bytes:
        """Send an RPC whose request codec is known only at runtime."""
        body = encode(service, method, payload or {})
        return await self._post(
            service, method, body, access_token=access_token or self._access_token
        )

    async def stream_raw(
        self,
        service: str,
        method: str,
        payload: bytes,
        *,
        access_token: str | None = None,
        timeout: float | None = None,
    ) -> AsyncIterator[bytes]:
        """Yield each protobuf frame from a server-streaming RPC."""
        body = _frame(payload)
        headers = self._auth_headers(access_token or self._access_token)
        read_timeout: Any = (
            httpx.Timeout(self.timeout, read=None) if timeout is None else timeout
        )
        async with self._client.stream(
            "POST",
            f"{self.base_url}/{service}/{method}",
            content=body,
            headers=headers,
            timeout=read_timeout,
        ) as response:
            _check_headers(response.headers, service, method)
            if not response.is_success:
                raise RpcError(
                    response.status_code, f"HTTP {response.status_code}",
                    reason=f"{service}/{method}",
                )
            buffer = b""
            trailers: dict[str, str] = {}
            async for chunk in response.aiter_bytes():
                buffer += chunk
                while len(buffer) >= 5:
                    length = int.from_bytes(buffer[1:5], "big")
                    end = 5 + length
                    if len(buffer) < end:
                        break
                    flags, frame, buffer = buffer[0], buffer[5:end], buffer[end:]
                    if flags & 0x80:
                        trailers.update(_parse_trailers(frame))
                    else:
                        yield frame
            if buffer:
                raise RpcError(-1, "truncated gRPC-web stream frame",
                               reason=f"{service}/{method}")
            _check_trailers(trailers, service, method)

    async def upload(self, url: str, payload: bytes, *, chunk_size: int | None = None) -> None:
        """PUT bytes to a Nasim upload URL returned by Bale."""
        content: Any = payload
        if chunk_size is not None:
            if chunk_size <= 0:
                raise ValueError("chunk_size must be positive")

            async def chunks() -> AsyncIterator[bytes]:
                for offset in range(0, len(payload), chunk_size):
                    yield payload[offset : offset + chunk_size]

            content = chunks()
        response = await self._client.put(url, content=content, timeout=self.timeout)
        response.raise_for_status()

    async def download(self, url: str, *, timeout: float | None = None) -> bytes:
        """GET bytes from a file URL returned by Bale."""
        response = await self._client.get(
            url, timeout=timeout if timeout is not None else self.timeout
        )
        response.raise_for_status()
        return response.content

    # -- internals --------------------------------------------------------
    def _auth_headers(self, access_token: str | None) -> dict[str, str]:
        headers = dict(self._headers)
        if access_token:
            headers["cookie"] = f"access_token={access_token}"
        return headers

    async def _post(
        self,
        service: str,
        method: str,
        payload: bytes,
        *,
        access_token: str | None,
    ) -> bytes:
        body = _frame(payload)
        headers = self._auth_headers(access_token)
        url = f"{self.base_url}/{service}/{method}"
        last: Exception | None = None
        for attempt in range(self.max_retries + 1):
            try:
                response = await self._client.post(
                    url, content=body, headers=headers, timeout=self.timeout
                )
                _check_headers(response.headers, service, method)
                if not response.is_success:
                    raise RpcError(
                        response.status_code,
                        f"HTTP {response.status_code}",
                        reason=f"{service}/{method}",
                    )
                data, trailers = _unframe(response.content)
                _check_trailers(trailers, service, method)
                return data
            except (httpx.TimeoutException, httpx.NetworkError) as error:
                last = error
                if attempt >= self.max_retries:
                    raise
            except RpcError as error:
                last = error
                if attempt >= self.max_retries or not _retriable(error.code):
                    raise
            await asyncio.sleep(self.retry_delay * (attempt + 1))
        raise last if last else AssertionError("unreachable")


def _frame(payload: bytes) -> bytes:
    return b"\x00" + len(payload).to_bytes(4, "big") + payload


def _retriable(status: int) -> bool:
    return status in _RETRIABLE or status >= 500


def _check_headers(metadata: Mapping[str, str], service: str, method: str) -> None:
    _check_trailers(metadata, service, method)


def _check_trailers(metadata: Mapping[str, str], service: str, method: str) -> None:
    raw = metadata.get("grpc-status", "0")
    try:
        status = int(raw)
    except (TypeError, ValueError):
        status = -1
    message = metadata.get("grpc-message")
    if message or status != 0:
        raise RpcError(
            status,
            unquote(message) if message else "Unknown gRPC error",
            reason=f"{service}/{method}",
            details=dict(metadata),
        )


def _unframe(body: bytes) -> tuple[bytes, dict[str, str]]:
    offset = 0
    frames: list[bytes] = []
    trailers: dict[str, str] = {}
    while offset < len(body):
        if len(body) - offset < 5:
            raise RpcError(-1, "Truncated gRPC-web frame header")
        flags = body[offset]
        length = int.from_bytes(body[offset + 1 : offset + 5], "big")
        start, end = offset + 5, offset + 5 + length
        if end > len(body):
            raise RpcError(-1, "Truncated gRPC-web response")
        frame = body[start:end]
        if flags & 0x80:
            trailers.update(_parse_trailers(frame))
        else:
            frames.append(frame)
        offset = end
    return b"".join(frames), trailers


def _parse_trailers(frame: bytes) -> dict[str, str]:
    trailers: dict[str, str] = {}
    for line in frame.decode("utf-8", errors="replace").splitlines():
        key, sep, value = line.partition(":")
        if sep:
            trailers[key.strip().lower()] = value.strip()
    return trailers


__all__ = ["GrpcTransport"]
