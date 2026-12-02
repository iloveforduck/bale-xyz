"""Bot API client for ``https://tapi.bale.ai``.

Bale's Bot API mirrors Telegram's: ``POST https://tapi.bale.ai/bot<TOKEN>/<method>``
with form or JSON parameters, responding ``{"ok": true, "result": ...}`` or
``{"ok": false, "error_code": ..., "description": ...}``.

Every documented method is also reachable through :meth:`BotApi.call`, so the
class never needs updating when Bale adds endpoints.
"""

from __future__ import annotations

import json
import logging
from typing import Any

import httpx

from balexyz.errors import BotApiError, ClientStateError

log = logging.getLogger("balexyz.botapi")

DEFAULT_BASE = "https://tapi.bale.ai"

#: Methods whose ``reply_markup`` parameter expects a JSON string.
_JSON_PARAMS = {"reply_markup", "reply_parameters", "link_preview_options"}


class BotApi:
    """Thin, fully async wrapper around Bale's Bot API."""

    def __init__(
        self,
        token: str | None,
        *,
        base_url: str = DEFAULT_BASE,
        timeout: float = 30.0,
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if not token:
            raise ClientStateError("a bot token is required")
        self.token = token
        self.base_url = base_url.rstrip("/")
        self.timeout = max(1.0, timeout)
        self._owns_client = http_client is None
        self._client = http_client or httpx.AsyncClient()

    # -- plumbing ---------------------------------------------------------
    @property
    def endpoint(self) -> str:
        return f"{self.base_url}/bot{self.token}"

    async def close(self) -> None:
        if self._owns_client and not self._client.is_closed:
            await self._client.aclose()

    async def __aenter__(self) -> BotApi:
        return self

    async def __aexit__(self, *exc: object) -> None:
        await self.close()

    async def call(self, method: str, files: dict[str, Any] | None = None, **params: Any) -> Any:
        """Invoke any Bot API method and return its ``result``."""
        data = _prepare(params)
        url = f"{self.endpoint}/{method}"
        try:
            if files:
                response = await self._client.post(
                    url, data=data, files=files, timeout=self.timeout
                )
            else:
                response = await self._client.post(
                    url, json=data or None, timeout=self.timeout
                )
        except httpx.HTTPError as error:
            raise BotApiError(-1, f"network error: {error}", method=method) from error

        try:
            payload = response.json()
        except ValueError as error:
            raise BotApiError(
                response.status_code,
                f"non-JSON response: {response.text[:200]}",
                method=method,
            ) from error

        if not isinstance(payload, dict):
            raise BotApiError(response.status_code, "malformed response", method=method)
        if payload.get("ok"):
            return payload.get("result")

        code = int(payload.get("error_code") or response.status_code)
        description = str(payload.get("description") or "unknown error")
        # Some methods answer with a result-shaped error body.
        if "result" in payload and isinstance(payload["result"], dict):
            description = str(payload["result"].get("description") or description)
        raise BotApiError(code, description, method=method)

    async def get_updates(
        self,
        *,
        offset: int | None = None,
        limit: int = 100,
        timeout: int = 0,
        allowed_updates: list[str] | None = None,
    ) -> list[dict[str, Any]]:
        """Long-poll for new updates."""
        params: dict[str, Any] = {"limit": limit, "timeout": timeout}
        if offset is not None:
            params["offset"] = offset
        if allowed_updates is not None:
            params["allowed_updates"] = allowed_updates
        result = await self.call("getUpdates", **params)
        return list(result or [])

    async def iter_updates(
        self,
        *,
        limit: int = 100,
        timeout: int = 30,
        allowed_updates: list[str] | None = None,
    ) -> Any:
        """Yield updates forever, tracking the offset automatically."""
        offset: int | None = None
        while True:
            updates = await self.get_updates(
                offset=offset, limit=limit, timeout=timeout, allowed_updates=allowed_updates
            )
            for update in updates:
                update_id = int(update.get("update_id", 0))
                offset = update_id + 1
                yield update

    # -- common convenience wrappers --------------------------------------
    async def get_me(self) -> dict[str, Any]:
        return await self.call("getMe")  # type: ignore[no-any-return]

    async def send_message(self, chat_id: str | int, text: str, **params: Any) -> dict[str, Any]:
        return await self.call("sendMessage", chat_id=str(chat_id), text=text, **params)  # type: ignore[no-any-return]

    async def edit_message_text(self, chat_id: str | int, message_id: int, text: str, **params: Any) -> Any:
        return await self.call(
            "editMessageText", chat_id=str(chat_id), message_id=message_id, text=text, **params
        )

    async def delete_message(self, chat_id: str | int, message_id: int) -> Any:
        return await self.call("deleteMessage", chat_id=str(chat_id), message_id=message_id)

    async def send_photo(self, chat_id: str | int, photo: Any, **params: Any) -> dict[str, Any]:
        return await self.call("sendPhoto", chat_id=str(chat_id), photo=photo, **params)  # type: ignore[no-any-return]

    async def send_document(self, chat_id: str | int, document: Any, **params: Any) -> dict[str, Any]:
        return await self.call("sendDocument", chat_id=str(chat_id), document=document, **params)  # type: ignore[no-any-return]

    async def send_voice(self, chat_id: str | int, voice: Any, **params: Any) -> dict[str, Any]:
        return await self.call("sendVoice", chat_id=str(chat_id), voice=voice, **params)  # type: ignore[no-any-return]

    async def send_audio(self, chat_id: str | int, audio: Any, **params: Any) -> dict[str, Any]:
        return await self.call("sendAudio", chat_id=str(chat_id), audio=audio, **params)  # type: ignore[no-any-return]

    async def send_video(self, chat_id: str | int, video: Any, **params: Any) -> dict[str, Any]:
        return await self.call("sendVideo", chat_id=str(chat_id), video=video, **params)  # type: ignore[no-any-return]

    async def send_location(self, chat_id: str | int, latitude: float, longitude: float, **params: Any) -> Any:
        return await self.call(
            "sendLocation", chat_id=str(chat_id), latitude=latitude, longitude=longitude, **params
        )

    async def send_chat_action(self, chat_id: str | int, action: str = "typing") -> Any:
        return await self.call("sendChatAction", chat_id=str(chat_id), action=action)

    async def get_chat(self, chat_id: str | int) -> dict[str, Any]:
        return await self.call("getChat", chat_id=str(chat_id))  # type: ignore[no-any-return]

    async def set_webhook(self, url: str, **params: Any) -> Any:
        return await self.call("setWebhook", url=url, **params)

    async def delete_webhook(self) -> Any:
        return await self.call("deleteWebhook")

    async def get_webhook_info(self) -> dict[str, Any]:
        return await self.call("getWebhookInfo")  # type: ignore[no-any-return]

    async def answer_callback_query(self, callback_query_id: str, text: str | None = None, **params: Any) -> Any:
        if text is not None:
            params["text"] = text
        return await self.call("answerCallbackQuery", callback_query_id=callback_query_id, **params)

    async def set_my_commands(self, commands: list[dict[str, Any]], **params: Any) -> Any:
        return await self.call("setMyCommands", commands=commands, **params)

    def __repr__(self) -> str:
        masked = f"{self.token[:8]}…" if len(self.token) > 8 else "…"
        return f"BotApi(token={masked})"


def _prepare(params: dict[str, Any]) -> dict[str, Any]:
    """Normalise parameter values for the Bot API wire format."""
    prepared: dict[str, Any] = {}
    for key, value in params.items():
        if value is None:
            continue
        if key in _JSON_PARAMS and not isinstance(value, str):
            prepared[key] = json.dumps(value, ensure_ascii=False)
            continue
        if isinstance(value, bool):
            prepared[key] = "true" if value else "false"
            continue
        if isinstance(value, (list, dict)):
            prepared[key] = json.dumps(value, ensure_ascii=False)
            continue
        prepared[key] = value
    return prepared


__all__ = ["BotApi", "DEFAULT_BASE"]
