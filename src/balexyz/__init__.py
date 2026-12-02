"""bale xyz — a complete, modern Python client for the Bale messenger.

One library, every capability:

* **User sessions** — phone login, browser cookie import, or an exported
  ``<user_id>:<jwt>`` string, unlocking all ~680 internal RPCs.
* **Bot tokens** — the full Bot API at ``https://tapi.bale.ai``.
* **Conferences** — voice-first group calls, private calls, join links,
  recording, layout and participant management.
* **Typed protocol** — every RPC request/response is a real protobuf message,
  rebuilt at import time from the official web protocol AST.

Quick start
-----------

.. code-block:: python

    import asyncio
    from balexyz import Client

    async def main():
        async with Client("989120000000") as client:      # phone or session
            print(client.me)

    asyncio.run(main())

Bots:

.. code-block:: python

    from balexyz import BotApi

    bot = BotApi("123456:ABC-DEF...")
    await bot.send_message(chat_id="42|1", text="hello")
"""

from __future__ import annotations

from balexyz import dynamic
from balexyz.botapi import BotApi
from balexyz.client import Client
from balexyz.enums import CallMode, CallRecordQuality, ChatAction, ChatType
from balexyz.errors import (
    AuthError,
    BaleError,
    BotApiError,
    ClientStateError,
    FloodWait,
    RpcError,
    SessionError,
    TransportError,
)
from balexyz.events import NewMessage, Update
from balexyz.filters import Filter
from balexyz.peers import Peer
from balexyz.session import Session
from balexyz.transports.grpc import GrpcTransport
from balexyz.transports.websocket import WebSocketTransport

__version__ = "1.0.0"
__all__ = [
    "AuthError",
    "BaleError",
    "BotApi",
    "BotApiError",
    "CallMode",
    "CallRecordQuality",
    "ChatAction",
    "ChatType",
    "Client",
    "ClientStateError",
    "Filter",
    "FloodWait",
    "GrpcTransport",
    "NewMessage",
    "Peer",
    "RpcError",
    "Session",
    "SessionError",
    "TransportError",
    "Update",
    "WebSocketTransport",
    "__version__",
    "dynamic",
]
