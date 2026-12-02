"""The high-level bale xyz client.

Two connection modes share one API surface:

**User session** (full account access, ~680 RPCs, encrypted chats, calls)
    Log in with a phone number, or reuse an exported ``<user_id>:<jwt>``
    session string, or scrape it straight out of a local browser.

**Bot token** (Bot API, ``https://tapi.bale.ai/bot<TOKEN>/<method>``)
    Pass the token to :class:`Client` and every bot method is available.

Both modes can even coexist: a client created from a bot token still exposes
the raw RPC layer via :attr:`Client.rpc` when a session is attached.
"""

from __future__ import annotations

import asyncio
import contextlib
import inspect
import logging
import re
import time
from collections.abc import AsyncIterator, Callable, Iterable, Mapping
from pathlib import Path
from typing import Any

from balexyz import dynamic
from balexyz.botapi import BotApi
from balexyz.dispatcher import Dispatcher
from balexyz.errors import AuthError, ClientStateError, RpcError
from balexyz.peers import Peer
from balexyz.rpc import RpcClient
from balexyz.session import Session, SessionStorage
from balexyz.transports.grpc import GrpcTransport
from balexyz.transports.websocket import API_KEY, WebSocketTransport

log = logging.getLogger("balexyz.client")

Prompt = Callable[[str], "str | Any"]

_SESSION_RE = re.compile(r"^\d+:.+$", re.DOTALL)
_PHONE_RE = re.compile(r"^\+?[\d\s()-]{7,}$")
_BOT_TOKEN_RE = re.compile(r"^\d+:[A-Za-z0-9_-]{20,}$")

DEVICE_HASH = "ce5ced83-a9ab-47fa-80c8-ed425eeb2ace"

# ``fileKind`` hint sent with GetNasimFileUploadUrl.  The server only uses it
# as a hint for quota accounting; ``0`` (generic) is always accepted.
_FILE_KINDS = {
    "document": 0,
    "photo": 0,
    "video": 0,
    "voice": 0,
    "audio": 0,
    "gif": 0,
}



class Client:
    """Unified Bale client for user sessions and bot tokens."""

    def __init__(
        self,
        credential: str | None = None,
        *,
        # -- shared ------------------------------------------------------
        timeout: float = 30.0,
        session_dir: str | Path = "sessions",
        session_name: str | None = None,
        device_title: str = "bale xyz",
        # -- user session ------------------------------------------------
        websocket_uri: str = "wss://next-ws.bale.ai/ws/",
        origin: str = "https://web.bale.ai",
        auto_connect: bool = False,
        # -- bot token ---------------------------------------------------
        bot_token: str | None = None,
        bot_api_url: str = "https://tapi.bale.ai",
        # -- prompts -----------------------------------------------------
        phone_prompt: Prompt | None = None,
        code_prompt: Prompt | None = None,
        password_prompt: Prompt | None = None,
        name_prompt: Prompt | None = None,
    ) -> None:
        self.device_title = device_title
        self.timeout = max(1.0, timeout)

        credential = credential.strip() if credential else None
        if bot_token is None and credential and _BOT_TOKEN_RE.match(credential):
            bot_token, credential = credential, None

        self._bot = BotApi(bot_token, base_url=bot_api_url, timeout=self.timeout) if bot_token else None
        self._credential = credential
        self._phone: str | None = None
        self._session: Session | None = None

        if credential:
            if _SESSION_RE.match(credential):
                self._session = Session.parse(credential)
            elif _PHONE_RE.match(credential):
                self._phone = re.sub(r"\D", "", credential)
            else:
                session_name = session_name or credential

        storage_key = session_name or self._phone or "default"
        self._storage = SessionStorage(session_dir, storage_key)
        self._persist = session_name != "" and session_dir != ""

        self.grpc = GrpcTransport(timeout=self.timeout, origin=origin)
        if self._session:
            self.grpc.set_access_token(self._session.jwt)
        self._ws: WebSocketTransport | None = None
        self._ws_uri = websocket_uri
        self._origin = origin
        self.rpc = RpcClient(self.grpc)  # rebound to the socket on connect

        self._phone_prompt = phone_prompt or _terminal_prompt
        self._code_prompt = code_prompt or _terminal_prompt
        self._password_prompt = password_prompt or _terminal_password_prompt
        self._name_prompt = name_prompt or _terminal_prompt

        self._update_handlers: list[Callable[[dict[str, Any]], Any]] = []
        self._update_queue: asyncio.Queue[dict[str, Any]] = asyncio.Queue()
        self._event_queue: asyncio.Queue[Any] = asyncio.Queue()
        self._closed = False
        self.dispatcher = Dispatcher()

        self.me: dict[str, Any] | None = None
        self.user_id: int | None = self._session.user_id if self._session else None

        if auto_connect:
            # Best-effort eager connect for scripts that never await start().
            with contextlib.suppress(RuntimeError):
                asyncio.get_event_loop().create_task(self.connect())

    # ------------------------------------------------------------------
    # properties
    # ------------------------------------------------------------------
    @property
    def is_bot(self) -> bool:
        """True when this client is driven purely by a bot token."""
        return self._bot is not None and self._session is None

    @property
    def is_user(self) -> bool:
        """True when a user session is attached."""
        return self._session is not None

    @property
    def connected(self) -> bool:
        return self._ws is not None and self._ws.connected

    @property
    def bot(self) -> BotApi:
        if self._bot is None:
            raise ClientStateError("this client has no bot token")
        return self._bot

    @property
    def session(self) -> Session | None:
        return self._session

    # ------------------------------------------------------------------
    # lifecycle
    # ------------------------------------------------------------------
    async def start(self) -> Client:
        """Connect and verify the session, returning ``self``."""
        await self.connect()
        return self

    async def connect(self) -> None:
        """Authenticate if needed, then open the WebSocket."""
        if self._session is None:
            await self._authorize()
        assert self._session is not None
        if self._ws is not None and self._ws.connected:
            return
        self._ws = WebSocketTransport(
            self._session.jwt,
            uri=self._ws_uri,
            origin=self._origin,
            timeout=self.timeout,
        )
        self._ws.add_update_handler(self._on_update)
        await self._ws.connect()
        self.rpc = RpcClient(self._ws)
        await self._load_me()

    async def _authorize(self) -> None:
        """Load a stored session or run interactive phone login."""
        stored = await self._storage.load() if self._persist else None
        if stored is not None:
            self._session = stored
            self.grpc.set_access_token(stored.jwt)
            self.user_id = stored.user_id
            return

        phone = self._phone
        if not phone:
            phone = re.sub(r"\D", "", str(await _resolve(self._phone_prompt, "Phone number: ")))
        if not phone:
            raise AuthError("no phone number available for authentication")

        started = await self.grpc.call(
            "bale.auth.v1.Auth",
            "StartPhoneAuth",
            {
                "phoneNumber": int(phone),
                "appId": 4,
                "apiKey": API_KEY,
                "deviceHash": DEVICE_HASH.encode(),
                "deviceTitle": self.device_title,
                "sendCodeType": 1,
                "options": [0, 1],
            },
        )
        tx = started.transactionHash
        hint = "verification code"
        if started.sentCodeType == 3:
            hint = "code sent in the Bale app"
        code = str(await _resolve(self._code_prompt, f"Enter {hint}: ")).strip()

        response = await self.grpc.call(
            "bale.auth.v1.Auth",
            "ValidateCode",
            {
                "transactionHash": tx,
                "code": code,
                "isJwt": {"value": True},
            },
        )
        await self._finish_auth(response)

    async def _finish_auth(self, response: Any) -> None:
        """Complete authentication, handling 2FA and sign-up if required."""
        user = getattr(response, "user", None)
        jwt_field = getattr(response, "jwt", None)
        if user is None or jwt_field is None:
            # 2FA challenge
            if getattr(response, "transactionHash", ""):
                pw = str(await _resolve(self._password_prompt, "Two-factor password: "))
                response = await self.grpc.call(
                    "bale.auth.v1.Auth",
                    "ValidatePassword",
                    {
                        "transactionHash": response.transactionHash,
                        "password": pw,
                        "isJwt": {"value": True},
                    },
                )
                user = getattr(response, "user", None)
                jwt_field = getattr(response, "jwt", None)
        if user is None or jwt_field is None:
            raise AuthError("authentication did not return a session")

        token = getattr(jwt_field, "value", None) or str(jwt_field)
        self._session = Session(int(user.id), token)
        self.user_id = int(user.id)
        self.grpc.set_access_token(token)
        if self._persist:
            await self._storage.save(self._session)

    async def _load_me(self) -> None:
        response = await self.rpc.call("bale.users.v1.Users", "GetMe", {})
        self.me = dynamic.to_dict(response)
        users = self.me.get("users") or ([self.me["user"]] if self.me.get("user") else [])
        self.user_id = int(users[0]["id"]) if users else self.user_id

    async def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        if self._ws is not None:
            await self._ws.close()
            self._ws = None
        await self.grpc.close()
        if self._bot is not None:
            await self._bot.close()

    async def __aenter__(self) -> Client:
        return await self.start()

    async def __aexit__(self, *exc: object) -> None:
        await self.close()

    async def export_session(self) -> str:
        """Return the ``<user_id>:<jwt>`` session string."""
        if self._session is None:
            stored = await self._storage.load()
            if stored is None:
                raise ClientStateError("no authenticated session available")
            self._session = stored
        return str(self._session)

    # ------------------------------------------------------------------
    # updates
    # ------------------------------------------------------------------
    def on_update(self, handler: Callable[[dict[str, Any]], Any]) -> Callable:
        """Register a callback for raw ``ws_update`` frames.

        Handlers may be sync or async and are called with the decoded dict.
        """
        self._update_handlers.append(handler)
        return handler

    def _on_update(self, update: dict[str, Any]) -> None:
        self._update_queue.put_nowait(update)
        for handler in list(self._update_handlers):
            try:
                result = handler(update)
                if inspect.isawaitable(result):
                    asyncio.create_task(result)
            except Exception:
                log.exception("update handler raised")
        asyncio.create_task(self._process_update(update), name="balexyz-update")

    async def _process_update(self, update: dict[str, Any]) -> None:
        """Turn a raw frame into typed events and fan out to the dispatcher."""
        from balexyz.events import build_updates
        from balexyz.models import wrap_message

        try:
            await self.dispatcher.dispatch_raw_update(self, update)
            for event in build_updates(update, wrap_message):
                event.bind(self)
                self._event_queue.put_nowait(event)
                await self.dispatcher.dispatch_update(self, event)
        except Exception as error:  # pragma: no cover - handler isolation
            log.exception("failed to dispatch update")
            await self.dispatcher.dispatch_error(self, error)

    async def next_event(self, timeout: float | None = None) -> Any:
        """Await the next typed event (:class:`NewMessage`, ...)."""
        if timeout is None:
            return await self._event_queue.get()
        return await asyncio.wait_for(self._event_queue.get(), timeout)

    async def iter_events(self) -> AsyncIterator[Any]:
        """Yield typed events forever."""
        while True:
            yield await self.next_event()

    def on_message(
        self, filter: Any = None
    ) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """Decorator registering a message handler, Telethon style."""

        def decorator(callback: Callable[..., Any]) -> Callable[..., Any]:
            self.dispatcher.add_message_handler(callback, filter)
            return callback

        return decorator

    def on_event(self, *events: Any) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """Decorator registering a handler for one or more event classes."""
        if not events:
            raise TypeError("on_event() needs at least one event class")

        def decorator(callback: Callable[..., Any]) -> Callable[..., Any]:
            for event in events:
                self.dispatcher.add_update_handler(callback, event)
            return callback

        return decorator

    async def next_update(self, timeout: float | None = None) -> dict[str, Any]:
        """Await the next raw update frame."""
        if timeout is None:
            return await self._update_queue.get()
        return await asyncio.wait_for(self._update_queue.get(), timeout)

    async def iter_updates(self) -> AsyncIterator[dict[str, Any]]:
        """Yield update frames forever."""
        while True:
            yield await self.next_update()

    async def run(self, task: Callable[[Client], Any] | None = None) -> None:
        """Connect and block, optionally running one coroutine first."""
        await self.connect()
        try:
            if task is None:
                await asyncio.Event().wait()
            else:
                result = task(self)
                if inspect.isawaitable(result):
                    await result
        finally:
            await self.close()

    def run_forever(self) -> None:
        """Blocking entry point for scripts (no asyncio needed)."""
        try:
            asyncio.get_running_loop()
        except RuntimeError:
            with contextlib.suppress(KeyboardInterrupt):
                asyncio.run(self.run())
            return
        raise ClientStateError("use 'await client.run()' inside async code")

    # ------------------------------------------------------------------
    # generic RPC
    # ------------------------------------------------------------------
    async def call(
        self, service: str, method: str, payload: dict[str, Any] | None = None
    ) -> Any:
        """Invoke any of the ~680 bundled RPCs directly."""
        if not self.connected:
            raise ClientStateError("client is not connected; call await client.start()")
        return await self.rpc.call(service, method, payload)

    async def invoke(
        self, service: str, method: str, payload: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """Like :meth:`call` but returns a JSON-friendly dict."""
        return dynamic.to_dict(await self.call(service, method, payload))

    @property
    def api(self) -> Any:
        """Attribute-style access: ``client.api("bale.users.v1.Users").GetMe()``."""
        return lambda service: self.rpc.method_proxy(service)

    async def rpc_stream(
        self, service: str, method: str, payload: dict[str, Any] | None = None
    ) -> AsyncIterator[Any]:
        """Iterate a server-streaming RPC's decoded responses."""
        body = dynamic.encode(service, method, payload or {})
        token = self._session.jwt if self._session else None
        async for frame in self.grpc.stream_raw(
            service, method, body, access_token=token
        ):
            yield dynamic.decode(service, method, frame)

    # ------------------------------------------------------------------
    # bot API passthrough
    # ------------------------------------------------------------------
    async def bot_call(self, method: str, **params: Any) -> Any:
        """Call any Bot API method by name."""
        return await self.bot.call(method, **params)

    async def get_me(self) -> dict[str, Any]:
        if self._bot is not None and self._session is None:
            return await self._bot.get_me()
        if not self.connected:
            await self.connect()
        return self.me or {}

    # ------------------------------------------------------------------
    # messaging
    # ------------------------------------------------------------------
    async def send_message(
        self,
        chat_id: str | int | Peer,
        text: str,
        *,
        reply_to: int | None = None,
        silent: bool = False,
        edit: bool = False,
    ) -> Any:
        """Send a plain text message to any peer."""
        if self._bot is not None and self._session is None:
            params: dict[str, Any] = {"chat_id": str(chat_id), "text": text}
            if reply_to:
                params["reply_to_message_id"] = reply_to
            if silent:
                params["disable_notification"] = True
            return await self._bot.call("sendMessage", **params)

        from balexyz.helpers import build_text_message

        peer = Peer.parse(chat_id)
        body = build_text_message(text)
        payload: dict[str, Any] = {
            "peer": peer.to_dict(),
            "rid": _rid(),
            "message": body,
            "isSilent": silent,
        }
        if reply_to:
            payload["quotedMessageReference"] = {
                "messageId": {"value": reply_to},
                "peer": peer.to_dict(),
            }
        method = "EditMessage" if edit else "SendMessage"
        return await self.call("bale.messaging.v2.Messaging", method, payload)

    async def edit_message(
        self,
        chat_id: str | int | Peer,
        message_id: int,
        text: str,
    ) -> Any:
        """Replace the text of an existing message."""
        if self._bot is not None and self._session is None:
            return await self._bot.call(
                "editMessageText",
                chat_id=str(chat_id),
                message_id=message_id,
                text=text,
            )
        return await self.send_message(chat_id, text, edit=True)

    async def delete_messages(
        self, chat_id: str | int | Peer, message_ids: Iterable[int], *, revoke: bool = True
    ) -> Any:
        """Delete one or more messages."""
        if self._bot is not None and self._session is None:
            return await self._bot.call(
                "deleteMessages",
                chat_id=str(chat_id),
                message_ids=list(message_ids),
                revoke=revoke,
            )
        return await self.call(
            "bale.messaging.v2.Messaging",
            "DeleteMessage",
            {
                "peer": Peer.parse(chat_id).to_dict(),
                "messageIds": list(message_ids),
                "justClear": not revoke,
            },
        )

    # ------------------------------------------------------------------
    # files and media
    # ------------------------------------------------------------------
    async def upload_file(
        self,
        path: str | Path | None = None,
        *,
        data: bytes | None = None,
        name: str | None = None,
        mime_type: str = "application/octet-stream",
        chat_id: str | int | Peer | None = None,
        kind: str = "document",
        chunk_size: int = 0,
        put: bool = True,
    ) -> dict[str, Any]:
        """Upload a file and return the metadata needed to send it.

        Bale has no single "send file" RPC.  The browser performs three
        requests, and so does this method:

        1. ``ai.bale.server.Files.GetNasimFileUploadUrl`` — reserve a slot and
           receive a ``fileId`` plus a Nasim upload URL.
        2. ``PUT`` the bytes to that URL, in ``chunkSize`` blocks.
        3. (optional) return the reference; sending is a separate
           ``SendMessage`` with a ``documentMessage`` body.

        Pass either ``path`` or ``data``.  ``put=False`` stops after step 1, so
        you can stream the bytes yourself.

        Returns a dict with ``file_id``, ``url``, ``name``, ``mime_type``,
        ``size``, ``access_hash`` and ``duplicate`` (Bale de-duplicates by
        content hash, so an identical file returns ``duplicate=True`` and a
        usable ``file_id`` without re-uploading).
        """

        if (path is None) == (data is None):
            raise ValueError("pass exactly one of 'path' or 'data'")

        if path is not None:
            file_path = Path(path)
            # Reading a large file is blocking I/O; keep the event loop free.
            payload = await asyncio.to_thread(file_path.read_bytes)
            name = name or file_path.name
        else:
            payload = bytes(data or b"")
            name = name or "file"

        size = len(payload)
        # Bale's own client sends a CRC of the payload so the server can
        # short-circuit duplicates.  crc32 keeps the same spirit.
        crc = 0
        import zlib

        crc = zlib.crc32(payload) & 0xFFFFFFFF

        request: dict[str, Any] = {
            "expectedSize": size,
            "crc": crc,
            "name": name,
            "mimeType": mime_type,
            "compressedSize": size,
            "fileKind": _FILE_KINDS.get(kind.lower(), 0),
        }
        if chunk_size:
            request["chunkSize"] = chunk_size
        if chat_id is not None:
            request["exPeer"] = Peer.parse(chat_id).to_dict()
            request["sendType"] = {"type": 0}

        response = await self.call(
            "ai.bale.server.Files", "GetNasimFileUploadUrl", request
        )
        info = dynamic.to_dict(response)
        file_id = int(info.get("file_id") or 0)
        url = info.get("url") or ""
        duplicate = bool(info.get("duplicate"))

        if put and url and not duplicate:
            block = int(info.get("chunk_size") or request.get("chunkSize") or 0) or None
            await self.grpc.upload(url, payload, chunk_size=block)

        return {
            "file_id": file_id,
            "access_hash": int(info.get("access_hash") or 0),
            "url": url,
            "name": name,
            "mime_type": mime_type,
            "size": size,
            "crc": crc,
            "duplicate": duplicate,
            "chunk_size": int(info.get("chunk_size") or 0),
            "kind": kind,
        }

    async def send_file(
        self,
        chat_id: str | int | Peer,
        path: str | Path | None = None,
        *,
        data: bytes | None = None,
        name: str | None = None,
        mime_type: str = "application/octet-stream",
        caption: str | None = None,
        kind: str = "document",
        width: int = 0,
        height: int = 0,
        duration: int = 0,
        reply_to: int | None = None,
        silent: bool = False,
    ) -> Any:
        """Upload and send a file in one call (upload → ``SendMessage``)."""
        from balexyz.helpers import build_document_message

        uploaded = await self.upload_file(
            path,
            data=data,
            name=name,
            mime_type=mime_type,
            chat_id=chat_id,
            kind=kind,
        )
        body = build_document_message(
            file_id=uploaded["file_id"],
            access_hash=uploaded["access_hash"],
            name=uploaded["name"],
            mime_type=uploaded["mime_type"],
            size=uploaded["size"],
            caption=caption,
            kind=None if kind == "document" else kind,
            width=width,
            height=height,
            duration=duration,
        )
        return await self._send_body(chat_id, body, reply_to=reply_to, silent=silent)

    async def send_photo(
        self,
        chat_id: str | int | Peer,
        photo: str | Path | bytes,
        *,
        caption: str | None = None,
        **kwargs: Any,
    ) -> Any:
        """Send an image, rendered as a photo rather than a file."""
        return await self._send_media(chat_id, photo, "photo", "image/jpeg", caption, kwargs)

    async def send_video(
        self,
        chat_id: str | int | Peer,
        video: str | Path | bytes,
        *,
        caption: str | None = None,
        **kwargs: Any,
    ) -> Any:
        """Send a video."""
        return await self._send_media(chat_id, video, "video", "video/mp4", caption, kwargs)

    async def send_voice(
        self,
        chat_id: str | int | Peer,
        voice: str | Path | bytes,
        *,
        caption: str | None = None,
        **kwargs: Any,
    ) -> Any:
        """Send a voice note (opus in an ogg container)."""
        return await self._send_media(chat_id, voice, "voice", "audio/ogg", caption, kwargs)

    async def send_audio(
        self,
        chat_id: str | int | Peer,
        audio: str | Path | bytes,
        *,
        caption: str | None = None,
        **kwargs: Any,
    ) -> Any:
        """Send an audio track."""
        return await self._send_media(chat_id, audio, "audio", "audio/mpeg", caption, kwargs)

    async def send_document(
        self,
        chat_id: str | int | Peer,
        document: str | Path | bytes,
        *,
        caption: str | None = None,
        name: str | None = None,
        mime_type: str = "application/octet-stream",
        **kwargs: Any,
    ) -> Any:
        """Send an arbitrary file with no preview."""
        return await self._send_media(
            chat_id, document, "document", mime_type, caption, kwargs, name=name
        )

    async def _send_media(
        self,
        chat_id: str | int | Peer,
        source: str | Path | bytes,
        kind: str,
        mime_type: str,
        caption: str | None,
        kwargs: dict[str, Any],
        *,
        name: str | None = None,
    ) -> Any:
        width = int(kwargs.pop("width", 0))
        height = int(kwargs.pop("height", 0))
        duration = int(kwargs.pop("duration", 0))
        if isinstance(source, (bytes, bytearray)):
            data, name = bytes(source), name or f"{kind}.bin"
            path = None
        else:
            data, path = None, Path(source)
        return await self.send_file(
            chat_id,
            path,
            data=data,
            name=name,
            mime_type=mime_type,
            caption=caption,
            kind=kind,
            width=width,
            height=height,
            duration=duration,
            **kwargs,
        )

    async def download_file(self, file_id: int, *, ciphertext: bool = False) -> bytes:
        """Resolve a ``file_id`` to a URL and download its bytes."""
        response = await self.call(
            "ai.bale.server.Files",
            "GetNasimFileUrl",
            {"file": {"fileId": int(file_id)}, "ciphertext": ciphertext},
        )
        url = dynamic.to_dict(response).get("file_url") or {}
        if isinstance(url, dict):
            url = url.get("url") or url.get("value")
        if not url:
            raise RpcError(-1, f"file {file_id} has no downloadable URL")
        return await self.grpc.download(str(url))

    async def get_file_url(self, file_id: int, *, ciphertext: bool = False) -> str | None:
        """Return the CDN URL for a file without downloading it."""
        response = await self.call(
            "ai.bale.server.Files",
            "GetNasimFileUrl",
            {"file": {"fileId": int(file_id)}, "ciphertext": ciphertext},
        )
        url = dynamic.to_dict(response).get("file_url") or {}
        if isinstance(url, dict):
            url = url.get("url") or url.get("value")
        return str(url) if url else None

    async def get_upload_limits(self) -> dict[str, Any]:
        """Quota information: upload cap, temporary and permanent storage."""
        response = await self.call("ai.bale.server.Files", "GetUploadLimits", {})
        return dynamic.to_dict(response)

    async def _send_body(
        self,
        chat_id: str | int | Peer,
        body: dict[str, Any],
        *,
        reply_to: int | None = None,
        silent: bool = False,
    ) -> Any:
        peer = Peer.parse(chat_id)
        payload: dict[str, Any] = {
            "peer": peer.to_dict(),
            "rid": _rid(),
            "message": body,
            "isSilent": silent,
        }
        if reply_to:
            payload["quotedMessageReference"] = {
                "messageId": {"value": reply_to},
                "peer": peer.to_dict(),
            }
        return await self.call("bale.messaging.v2.Messaging", "SendMessage", payload)

    async def send_typing(self, chat_id: str | int | Peer, action: str = "typing") -> Any:
        """Broadcast a chat action such as ``typing``."""
        if self._bot is not None and self._session is None:
            return await self._bot.call(
                "sendChatAction", chat_id=str(chat_id), action=action
            )
        return await self.call(
            "bale.messaging.v2.Messaging",
            "SetTyping",
            {"peer": Peer.parse(chat_id).to_dict(), "action": {"type": _action_type(action)}},
        )

    async def get_chat(self, chat_id: str | int | Peer) -> dict[str, Any]:
        """Fetch the peer summary (user, group or channel)."""
        if self._bot is not None and self._session is None:
            return await self._bot.call("getChat", chat_id=str(chat_id))
        response = await self.call(
            "bale.users.v1.Users", "LoadUsers", {"users": [Peer.parse(chat_id).to_dict()]}
        )
        return dynamic.to_dict(response)

    # ------------------------------------------------------------------
    # conferences & calls  (voice *or* video)
    # ------------------------------------------------------------------
    async def create_conference(
        self,
        chat_id: str | int | Peer,
        *,
        voice: bool = True,
        mode: str | int = "group",
        invitees: Iterable[str | int | Peer] = (),
        title: str | None = None,
        public: bool = False,
    ) -> dict[str, Any]:
        """Create a group conference.

        This is the *meet* entry point: a persistent room that participants
        join and leave, ideal for group voice chats.

        Parameters
        ----------
        voice:
            ``True`` (default) creates an **audio-only** conference; pass
            ``False`` for a video conference.
        mode:
            ``"group"`` (default), ``"multi_peer"``, ``"channel_live"`` or the
            raw integer from :class:`balexyz.enums.CallMode`.
        invitees:
            Extra peers to ring immediately.
        public, title:
            When ``public`` is true a shareable join link is generated.
        """
        from balexyz.enums import CallMode

        if isinstance(mode, str):
            resolved = {
                "private": CallMode.PRIVATE,
                "group": CallMode.GROUP,
                "multi_peer": CallMode.MULTI_PEER,
                "live": CallMode.CHANNEL_LIVE,
                "channel_live": CallMode.CHANNEL_LIVE,
            }.get(mode.casefold(), CallMode.GROUP)
            mode_value = int(resolved)
        else:
            mode_value = int(mode)

        peer = Peer.parse(chat_id)
        response = await self.call(
            "bale.meet.v1.Meet",
            "StartGroupCall",
            {
                "peer": peer.to_dict(),
                "randomId": _rid(),
                "video": not voice,
                "mode": mode_value,
                "invitees": [Peer.parse(p).to_dict() for p in invitees],
            },
        )
        result = dynamic.to_dict(response)
        # ``to_dict`` preserves proto field names, so keys are snake_case.
        call = result.get("group_call") or result.get("groupCall") or {}
        call["voice"] = voice

        if public and call.get("id"):
            link = await self.call(
                "bale.meet.v1.Meet",
                "GenerateCallLink",
                {
                    "isPublic": True,
                    "callId": {"value": int(call["id"])},
                    **({"title": {"value": title}} if title else {}),
                },
            )
            link_data = dynamic.to_dict(link)
            call["link"] = _link_from(link_data) or call.get("link")
            call["link_expiration_period"] = link_data.get("link_expiration_period")

        result["group_call"] = call
        return result

    async def create_meet_link(
        self,
        *,
        title: str | None = None,
        is_public: bool = True,
        voice: bool = True,
    ) -> dict[str, Any]:
        """Create a shareable Meet link — the browser's "create call" button.

        This is the exact flow ``web.bale.ai`` performs when you press
        *create meet*: a single ``GenerateCallLink`` RPC that returns a
        standalone room plus a ``https://meet.bale.ai/i/<slug>`` URL.
        No chat is involved, so no peer is needed.

        The call id is an **int64** — a 19-digit number that the server
        accepts directly.  Only ``SetLinkTitle`` wraps it in ``{value: ...}``.

        Parameters
        ----------
        title:
            Display title shown inside the room.
        is_public:
            ``True`` (default) makes the link joinable by anyone holding it.
        voice:
            ``True`` (default) marks the room audio-first.

        Returns
        -------
        dict
            ``{"group_call": {...}, "link": str, "expires_in": int,
            "expires_at": int}`` — ``expires_in`` is seconds (Bale uses
            10800, i.e. three hours).
        """
        response = await self.call(
            "bale.meet.v1.Meet",
            "GenerateCallLink",
            {"isPublic": is_public, "title": {"value": title} if title else None},
        )
        data = dynamic.to_dict(response)
        call = data.get("group_call") or {}
        call["voice"] = voice

        if title and call.get("id"):
            await self.call(
                "bale.meet.v1.Meet",
                "SetLinkTitle",
                {
                    "title": title,
                    "callId": {"value": int(call["id"])},
                    "linkUrl": {"text": call.get("link") or ""},
                },
            )

        expires_in = data.get("link_expiration_period")
        return {
            "group_call": call,
            "link": call.get("link"),
            "expires_in": int(expires_in) if expires_in else None,
            "expires_at": call.get("end_date"),
        }

    async def set_call_link_title(
        self, call_id: int | str, title: str, link: str | None = None
    ) -> None:
        """Rename an existing Meet link."""
        await self.call(
            "bale.meet.v1.Meet",
            "SetLinkTitle",
            {
                "title": title,
                "callId": {"value": _int_call_id(call_id)},
                "linkUrl": {"text": link or ""},
            },
        )

    async def get_call_link_details(self, session: str) -> dict[str, Any]:
        """Resolve a Meet link slug (``zfqw-52pog-g5o5``) into its room."""
        response = await self.call(
            "bale.meet.v1.Meet", "GetCallLinkDetails", {"session": session}
        )
        data = dynamic.to_dict(response)
        return data.get("group_call") or data

    async def get_ongoing_calls(self) -> list[dict[str, Any]]:
        """List conferences currently in progress for this account."""
        response = await self.call(
            "bale.meet.v1.Meet", "GetOngoingCalls", {"pageNumber": 1, "pageSize": 50}
        )
        return dynamic.to_dict(response).get("call_logs") or []

    # -- call participation & moderation --------------------------------
    async def receive_call(self, call_id: int | str) -> None:
        """Mark an incoming private call as ringing (pick up the invite)."""
        await self.call(
            "bale.meet.v1.Meet", "ReceiveCall", {"callId": _int_call_id(call_id)}
        )

    async def ask_to_join_call(self, call_id: int | str, name: str) -> None:
        """Request entry to a room that requires approval."""
        await self.call(
            "bale.meet.v1.Meet",
            "AskToJoinCall",
            {"callId": _int_call_id(call_id), "name": name},
        )

    async def answer_join_request(
        self, call_id: int | str, requester: str, *, allow: bool = True
    ) -> None:
        """Approve or deny a pending join request."""
        await self.call(
            "bale.meet.v1.Meet",
            "AnswerCallJoinRequest",
            {
                "callId": _int_call_id(call_id),
                "requesterIdentifier": requester,
                "isAllowed": allow,
            },
        )

    async def remove_from_call(
        self,
        call_id: int | str,
        identity: str,
        *,
        block: bool = False,
    ) -> None:
        """Kick a participant out of a conference."""
        await self.call(
            "bale.meet.v1.Meet",
            "RemoveParticipant",
            {
                "callId": _int_call_id(call_id),
                "identity": identity,
                "blockFromCall": block,
            },
        )

    async def take_call_action(
        self,
        call_id: int | str,
        *,
        raise_hand: str | None = None,
        lower_hand: str | None = None,
    ) -> None:
        """Raise or lower a participant's hand."""
        payload: dict[str, Any] = {"callId": _int_call_id(call_id)}
        if raise_hand is not None:
            payload["raiseHand"] = {"userIdentity": raise_hand}
        if lower_hand is not None:
            payload["lowerHand"] = {"userIdentity": lower_hand}
        await self.call("bale.meet.v1.Meet", "TakeCallAction", payload)

    async def raise_hand(self, call_id: int | str, identity: str) -> None:
        """Shortcut for :meth:`take_call_action` with ``raise_hand``."""
        await self.take_call_action(call_id, raise_hand=identity)

    async def lower_hand(self, call_id: int | str, identity: str) -> None:
        """Shortcut for :meth:`take_call_action` with ``lower_hand``."""
        await self.take_call_action(call_id, lower_hand=identity)

    async def send_call_reaction(
        self, call_id: int | str, reaction: str
    ) -> None:
        """Send an emoji reaction into a live call."""
        await self.call(
            "bale.meet.v1.Meet",
            "SendCallReaction",
            {"callId": _int_call_id(call_id), "reaction": reaction},
        )

    async def update_call_layout(self, call_id: int | str, layout: str) -> None:
        """Change the room layout, e.g. ``"grid"`` or ``"spotlight"``."""
        await self.call(
            "bale.meet.v1.Meet",
            "UpdateLayout",
            {"callId": _int_call_id(call_id), "requestedLayout": layout},
        )

    async def send_call_fanoos_event(
        self,
        event_name: str,
        items: Mapping[str, str] | None = None,
        *,
        date: int | None = None,
    ) -> None:
        """Emit an analytics/lantern ("fanoos") event inside a call.

        Mirrors the web client's telemetry hook: ``items`` becomes a list of
        ``{key, value}`` pairs, ``date`` defaults to now in milliseconds.
        """
        import time as _time

        pairs = [{"key": k, "value": str(v)} for k, v in (items or {}).items()]
        await self.call(
            "bale.meet.v1.Meet",
            "SendFanoosEvent",
            {
                "eventName": event_name,
                "items": {"items": pairs} if pairs else None,
                "date": date if date is not None else int(_time.time() * 1000),
            },
        )

    # -- recording -------------------------------------------------------
    async def start_call_recording(
        self,
        call_id: int | str,
        *,
        quality: str | int = "high",
        layout: str = "",
    ) -> None:
        """Begin recording a conference.

        ``quality`` accepts a name from
        :class:`balexyz.enums.CallRecordQuality` or a raw integer.
        """
        from balexyz.enums import CallRecordQuality

        if isinstance(quality, str):
            try:
                quality_value = int(CallRecordQuality[quality.upper()])
            except KeyError:
                quality_value = int(CallRecordQuality.HIGH)
        else:
            quality_value = int(quality)

        await self.call(
            "bale.meet.v1.Meet",
            "StartRecording",
            {
                "callId": _int_call_id(call_id),
                "layout": layout,
                "quality": quality_value,
            },
        )

    async def stop_call_recording(self, call_id: int | str) -> None:
        """Stop an in-progress recording."""
        await self.call(
            "bale.meet.v1.Meet", "StopRecording", {"callId": _int_call_id(call_id)}
        )

    # -- live streaming --------------------------------------------------
    async def start_call_stream(
        self,
        owner: str | int | Peer,
        *,
        url: str = "",
        rtmp_server: str = "",
    ) -> str | None:
        """Start an outgoing RTMP stream, returning the stream key."""
        response = await self.call(
            "bale.meet.v1.Meet",
            "StartStream",
            {
                "streamUser": Peer.parse(owner).to_dict(),
                "url": url,
                "rtmpServer": rtmp_server,
            },
        )
        return dynamic.to_dict(response).get("stream_key")

    async def delete_call_stream(self, owner: str | int | Peer) -> None:
        """Tear down the owner's outgoing stream."""
        await self.call(
            "bale.meet.v1.Meet",
            "DeleteStream",
            {"streamUser": Peer.parse(owner).to_dict()},
        )

    # -- call history ----------------------------------------------------
    async def delete_call_logs(
        self,
        call_ids: Iterable[int | str] = (),
        *,
        all: bool = False,
        invert: bool = False,
    ) -> None:
        """Delete call-history entries (either explicit ids or everything)."""
        await self.call(
            "bale.meet.v1.Meet",
            "DeleteCallLogs",
            {
                "callIds": [{"value": _int_call_id(c)} for c in call_ids],
                "all": all,
                "invert": invert,
            },
        )

    async def submit_call_feedback(
        self,
        call_id: int | str,
        *,
        rate: int,
        opinion: str | None = None,
    ) -> None:
        """Rate a finished call (``rate`` is 1–5)."""
        await self.call(
            "bale.meet.v1.Meet",
            "SubmitCallFeedback",
            {
                "callId": _int_call_id(call_id),
                "rate": int(rate),
                "userOpinion": {"text": opinion} if opinion else None,
            },
        )

    async def start_call(
        self,
        chat_id: str | int | Peer,
        *,
        voice: bool = True,
        invite_enable: bool | None = None,
    ) -> dict[str, Any]:
        """Start a private one-to-one call (voice by default)."""
        peer = Peer.parse(chat_id)
        rid = _rid()
        live_kit: dict[str, Any] = {"peer": peer.to_dict(), "rid": rid, "video": not voice}
        if invite_enable is not None:
            live_kit["inviteEnable"] = {"value": invite_enable}
        response = await self.call(
            "bale.meet.v1.Meet",
            "StartCall",
            {
                "peer": peer.to_dict(),
                "rid": rid,
                "video": not voice,
                "liveKitCall": live_kit,
            },
        )
        return dynamic.to_dict(response)

    async def join_call(
        self, call_id: int | str, *, name: str | None = None
    ) -> dict[str, Any]:
        """Join an existing conference by call id."""
        response = await self.call(
            "bale.meet.v1.Meet",
            "JoinGroupCall",
            {
                "callId": _int_call_id(call_id),
                "name": {"value": name} if name else None,
            },
        )
        return dynamic.to_dict(response)

    async def join_conference(
        self,
        call_id: int | str,
        *,
        name: str | None = None,
        connect: bool = False,
    ) -> Any:
        """Join a conference, optionally returning LiveKit credentials.

        With ``connect=False`` the raw join response is returned.  With
        ``connect=True`` a :class:`balexyz.rtc.CallRtcConnection` is returned,
        from which ``await conn.connect()`` yields an official LiveKit room.
        """
        joined = await self.join_call(call_id, name=name)
        if not connect:
            return joined
        from balexyz.rtc import call_rtc_connection_from_group_call

        group_call = joined.get("group_call") or joined.get("groupCall") or {}
        fallback = None
        try:
            url_response = await self.call(
                "bale.meet.v1.Meet", "GetWssURL", {"callId": _int_call_id(call_id)}
            )
            fallback = dynamic.to_dict(url_response).get("url")
        except RpcError:
            pass
        return call_rtc_connection_from_group_call(group_call, fallback_url=fallback)

    async def leave_call(self, call_id: int | str, *, end: bool = False) -> dict[str, Any]:
        """Leave a conference; ``end=True`` closes it for everyone."""
        response = await self.call(
            "bale.meet.v1.Meet",
            "LeaveGroupCall",
            {"callId": _int_call_id(call_id), "end": end},
        )
        return dynamic.to_dict(response)

    async def accept_call(
        self, call_id: int | str, *, invite_enable: bool | None = None
    ) -> dict[str, Any]:
        """Answer an incoming call."""
        response = await self.call(
            "bale.meet.v1.Meet",
            "AcceptCall",
            {
                "callId": _int_call_id(call_id),
                "inviteEnable": (
                    {"value": invite_enable} if invite_enable is not None else None
                ),
            },
        )
        return dynamic.to_dict(response)

    async def discard_call(
        self, call_id: int | str, *, duration: int = 0, reason: int = 0
    ) -> dict[str, Any]:
        """Reject or hang up a call."""
        response = await self.call(
            "bale.meet.v1.Meet",
            "DiscardCall",
            {"callId": _int_call_id(call_id), "duration": duration, "reason": reason},
        )
        return dynamic.to_dict(response)

    async def get_call(self, chat_id: str | int | Peer) -> dict[str, Any] | None:
        """Return the active conference for a chat, if any."""
        response = await self.call(
            "bale.meet.v1.Meet", "GetGroupCall", {"peer": Peer.parse(chat_id).to_dict()}
        )
        data = dynamic.to_dict(response)
        return data.get("group_call") or data or None

    async def invite_to_call(
        self, call_id: int | str, invitees: Iterable[str | int | Peer]
    ) -> dict[str, Any]:
        """Ring additional participants into an existing call."""
        response = await self.call(
            "bale.meet.v1.Meet",
            "InviteToCall",
            {
                "callId": _int_call_id(call_id),
                "invitees": [Peer.parse(p).to_dict() for p in invitees],
            },
        )
        return dynamic.to_dict(response)

    async def mute_participant(
        self, call_id: int | str, participant: str | int | Peer, *, muted: bool = True
    ) -> dict[str, Any]:
        """Mute or unmute a conference participant."""
        response = await self.call(
            "bale.meet.v1.Meet",
            "MuteParticipant",
            {
                "callId": _int_call_id(call_id),
                "peer": Peer.parse(participant).to_dict(),
                "mute": muted,
            },
        )
        return dynamic.to_dict(response)

    async def generate_call_link(
        self, call_id: int | str, *, public: bool = True, title: str | None = None
    ) -> dict[str, Any]:
        """Create a shareable join link for a conference."""
        response = await self.call(
            "bale.meet.v1.Meet",
            "GenerateCallLink",
            {
                "isPublic": public,
                "callId": {"value": _int_call_id(call_id)},
                "title": {"value": title} if title else None,
            },
        )
        return dynamic.to_dict(response)

    async def get_call_logs(self, *, limit: int = 50) -> dict[str, Any]:
        """List recent call history entries."""
        response = await self.call(
            "bale.meet.v1.Meet", "GetCallLogs", {"count": limit}
        )
        return dynamic.to_dict(response)

    async def get_call_state(self, call_id: int | str) -> dict[str, Any] | None:
        """Poll the current participant state of a call."""
        response = await self.call(
            "bale.meet.v1.Meet", "GetCallState", {"callId": _int_call_id(call_id)}
        )
        data = dynamic.to_dict(response)
        return data or None

    # ------------------------------------------------------------------
    # chats & groups
    # ------------------------------------------------------------------
    async def get_dialogs(self, *, limit: int = 100) -> dict[str, Any]:
        """Fetch the chat list."""
        response = await self.call(
            "bale.messaging.v2.Messaging",
            "LoadDialogs",
            {"limit": limit, "excludePinned": False, "archive": {"value": False}},
        )
        return dynamic.to_dict(response)

    async def get_history(
        self, chat_id: str | int | Peer, *, limit: int = 50, before: int | None = None
    ) -> dict[str, Any]:
        """Load message history for a chat."""
        payload: dict[str, Any] = {
            "peer": Peer.parse(chat_id).to_dict(),
            "limit": limit,
            "loadMode": 1,
        }
        if before:
            payload["date"] = {"value": before}
        response = await self.call(
            "bale.messaging.v2.Messaging", "LoadHistory", payload
        )
        return dynamic.to_dict(response)

    async def create_group(self, title: str, members: Iterable[str | int | Peer] = ()) -> Any:
        """Create a group chat."""
        if self._bot is not None and self._session is None:
            raise ClientStateError("bot tokens cannot create groups")
        return await self.call(
            "bale.groups.v1.Groups",
            "CreateGroup",
            {
                "title": title,
                "members": [Peer.parse(m).to_dict() for m in members],
                "rid": _rid(),
            },
        )

    async def get_group_info(self, chat_id: str | int | Peer) -> dict[str, Any]:
        """Fetch full group metadata."""
        response = await self.call(
            "bale.groups.v1.Groups",
            "LoadFullGroup",
            {"groupId": Peer.parse(chat_id).id},
        )
        return dynamic.to_dict(response)

    async def add_group_member(
        self, chat_id: str | int | Peer, user: str | int | Peer
    ) -> Any:
        """Add a user to a group."""
        return await self.call(
            "bale.groups.v1.Groups",
            "InviteUser",
            {
                "groupId": Peer.parse(chat_id).id,
                "user": Peer.parse(user).to_dict(),
            },
        )

    async def remove_group_member(
        self, chat_id: str | int | Peer, user: str | int | Peer
    ) -> Any:
        """Kick a user out of a group."""
        return await self.call(
            "bale.groups.v1.Groups",
            "KickUser",
            {
                "groupId": Peer.parse(chat_id).id,
                "user": Peer.parse(user).to_dict(),
            },
        )

    # ------------------------------------------------------------------
    # search & users
    # ------------------------------------------------------------------
    async def search_users(self, query: str, *, limit: int = 20) -> dict[str, Any]:
        """Search the global directory for users."""
        response = await self.call(
            "bale.search.v1.Search",
            "SearchUsers",
            {"query": query, "limit": limit},
        )
        return dynamic.to_dict(response)

    async def search_messages(
        self, chat_id: str | int | Peer, query: str, *, limit: int = 20
    ) -> dict[str, Any]:
        """Full-text search inside a single chat."""
        response = await self.call(
            "bale.search.v1.Search",
            "SearchMessages",
            {"peer": Peer.parse(chat_id).to_dict(), "query": query, "limit": limit},
        )
        return dynamic.to_dict(response)

    async def resolve_username(self, username: str) -> dict[str, Any]:
        """Resolve ``@name`` into a peer record."""
        response = await self.call(
            "bale.users.v1.Users", "ResolveUsername", {"username": username.lstrip("@")}
        )
        return dynamic.to_dict(response)

    # ------------------------------------------------------------------
    # introspection
    # ------------------------------------------------------------------
    def methods(self) -> list[str]:
        """Every ``service.method`` pair available over the RPC link."""
        return [f"{svc}.{name}" for svc, name in dynamic.INDEX.all_methods()]

    def find(self, term: str) -> list[str]:
        """Search the RPC catalogue."""
        return [f"{svc}.{name}" for svc, name in dynamic.INDEX.search(term)]

    def describe(self, service: str, method: str) -> str:
        """Print the request/response signature of an RPC."""
        return dynamic.describe(service, method)


# ----------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------
def _rid() -> int:
    """A monotonically increasing microsecond timestamp used as ``randomId``."""
    return time.time_ns() // 1_000


def _int_call_id(value: int | str) -> int:
    if isinstance(value, int):
        return value
    text = str(value).strip()
    if text.isdigit():
        return int(text)
    raise ValueError(f"{value!r} is not a numeric call id")


def _action_type(action: str) -> int:
    return {
        "typing": 0,
        "record_voice": 1,
        "upload_voice": 2,
        "record_video": 3,
        "upload_video": 4,
        "upload_photo": 5,
        "upload_document": 6,
        "find_location": 7,
        "cancel": 8,
    }.get(action, 0)


def _link_from(data: Mapping[str, Any]) -> str | None:
    group_call = data.get("group_call") or data.get("groupCall") or {}
    link = group_call.get("link")
    if isinstance(link, str) and link:
        return link
    if isinstance(link, Mapping):
        return link.get("value") or link.get("text")
    return None


async def _resolve(prompt: Prompt, text: str) -> str:
    value = prompt(text)
    if inspect.isawaitable(value):
        value = await value
    return str(value)


async def _terminal_prompt(text: str) -> str:
    return await asyncio.to_thread(input, text)


async def _terminal_password_prompt(text: str) -> str:
    import getpass

    return await asyncio.to_thread(getpass.getpass, text)


__all__ = ["Client"]
