"""Assemble the page list consumed by ``build_docs.py``."""

from __future__ import annotations

from build_docs import Page
from docs_pages_a import AUTH, INSTALL, MESSAGING, OVERVIEW, QUICKSTART
from docs_pages_b import BOTS, CHATS, CONFERENCES, EVENTS, FSM, RAW_RPC
from docs_pages_c import (
    API_CLIENT,
    API_PROTOCOL,
    API_TYPES,
    CLI,
    CONTRIBUTING,
    ENUMS,
    HAR,
    LIMITATIONS,
    PROTOCOL,
)

VERSION = "1.0.0"

PAGES: list[Page] = [
    Page(
        slug="index.html",
        title="Overview",
        description="bale xyz — a complete async Python client for the Bale messenger: user sessions, bot tokens, voice conferences and all 683 RPCs.",
        body=OVERVIEW,
        keywords="overview bale xyz introduction",
    ),
    Page(
        slug="install.html",
        title="Installation",
        description="Install bale-xyz with pip, from source, from a zip, or from git. Requirements and troubleshooting.",
        body=INSTALL,
        keywords="pip install setup requirements wheel",
    ),
    Page(
        slug="quickstart.html",
        title="Quick start",
        description="Five minutes from pip install to sending a message and creating a meeting link.",
        body=QUICKSTART,
        keywords="quickstart hello world example",
    ),
    Page(
        slug="auth.html",
        title="Authentication",
        description="Session strings, browser cookie import, phone + SMS login, and bot tokens.",
        body=AUTH,
        keywords="login session jwt phone sms two factor bot token",
    ),
    Page(
        slug="messaging.html",
        title="Messages & media",
        description="Send, reply, edit, forward, react, upload files and send photos, video, voice notes and documents.",
        body=MESSAGING,
        keywords="send message reply edit forward react upload photo video voice document",
    ),
    Page(
        slug="chats.html",
        title="Chats, groups and users",
        description="Dialogs, history, chat and user objects, group creation and membership.",
        body=CHATS,
        keywords="dialogs history groups users members search",
    ),
    Page(
        slug="conferences.html",
        title="Conferences & Meet",
        description="Voice-first conferences: meet links, group calls, private calls, moderation, recording and streaming.",
        body=CONFERENCES,
        keywords="conference meet call voice audio video livekit rtc recording",
    ),
    Page(
        slug="bots.html",
        title="Bot API",
        description="Bot tokens against tapi.bale.ai: long polling, webhooks, media and errors.",
        body=BOTS,
        keywords="bot token webhook polling tapi",
    ),
    Page(
        slug="events.html",
        title="Events & dispatcher",
        description="Telethon and Pyrogram style handlers, filters, event classes and pulling updates manually.",
        body=EVENTS,
        keywords="events handlers dispatcher filters on_message update",
    ),
    Page(
        slug="fsm.html",
        title="FSM & state machines",
        description="Multi-step conversations with StatesGroup, State and FSMContext.",
        body=FSM,
        keywords="fsm state machine wizard conversation states storage",
    ),
    Page(
        slug="raw-rpc.html",
        title="Raw RPC escape hatch",
        description="Reach all 683 RPCs through client.call, with typed encoding and parsed responses.",
        body=RAW_RPC,
        keywords="rpc call invoke raw methods describe encode",
    ),
    Page(
        slug="api-client.html",
        title="Client reference",
        description="Every public member of the Client class, grouped by purpose.",
        body=API_CLIENT,
        keywords="client api reference methods signatures",
    ),
    Page(
        slug="api-types.html",
        title="Types & models",
        description="Message, User, Chat, Dialog, Peer, Media and keyboard models.",
        body=API_TYPES,
        keywords="types models message user chat peer keyboard",
    ),
    Page(
        slug="api-protocol.html",
        title="Protocol index",
        description="How the 683 request and response types are built at import time from index.json.",
        body=API_PROTOCOL,
        keywords="protocol index schema dynamic protobuf codecs",
    ),
    Page(
        slug="enums.html",
        title="Enums & errors",
        description="CallMode, ChatType, CallRecordQuality and the exception hierarchy.",
        body=ENUMS,
        keywords="enums errors exceptions floodwait rpcerror",
    ),
    Page(
        slug="cli.html",
        title="Command line",
        description="The bale-xyz CLI: info, services, methods, search and describe.",
        body=CLI,
        keywords="cli command line terminal bale-xyz",
    ),
    Page(
        slug="protocol.html",
        title="Wire protocol",
        description="WebSocket handshake, request envelope, metadata keys, gRPC-web and the join sequence.",
        body=PROTOCOL,
        keywords="wire protocol websocket handshake envelope metadata grpc",
    ),
    Page(
        slug="har-verification.html",
        title="HAR verification",
        description="How conference payloads were proved byte-identical against a real browser capture.",
        body=HAR,
        keywords="har capture verification byte identical browser",
    ),
    Page(
        slug="limitations.html",
        title="Limitations",
        description="What is verified, what is untested, coverage gaps and operational notes.",
        body=LIMITATIONS,
        keywords="limitations caveats untested coverage",
    ),
    Page(
        slug="contributing.html",
        title="Contributing",
        description="Development setup, conventions, adding a wrapper and rebuilding these docs.",
        body=CONTRIBUTING,
        keywords="contributing development tests layout",
    ),
]
