# Changelog

All notable changes to this project are documented here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Added
- The documentation site is now bilingual: all 20 pages have a full Persian
  translation under `docs/fa/`, with RTL layout, translated navigation and
  pager, a Persian search index, and `hreflang` alternates on every page.

### Fixed
- Sidebar mirrored to the right on RTL pages (an incorrect `row-reverse`
  override was undoing the writing-direction mirroring).
- Long API signatures in `.api-head` now wrap instead of overflowing.
- Filename labels were clipped by a negative margin.
- Copy buttons overlapped the first line of code on narrow screens; space is
  now reserved in `pre` on mobile.
- Removed the invalid `[rdl="rtl"]` CSS selector.
- Asset and cross-language links in `docs/fa/` now resolve relative to the
  page, so the site works on GitHub Pages project paths.
- Stale repository URLs updated from `iliasync` to `iloveforduck`.
- `build_docs.py --check` now actually detects stale output.

## [1.0.0] — 2026-12-02

Published on [PyPI](https://pypi.org/project/bale-xyz/). Install with `pip install bale-xyz` (or `pip install "bale-xyz[voice]"` for calls).

First public release.

### Added

**Protocol layer**
- Complete reconstruction of Bale's internal protocol from the official web
  bundle: **683 RPC methods** across **52 services**, with a typed request and
  response message for each — 1,366 protobuf types in total.
- **5,520 typed fields** and **1,960 wire codecs**, built at import time from
  `proto/index.json` in about 0.08 s. No generated `_pb2.py` files to maintain.
- `dynamic.encode` / `decode` / `describe` / `to_dict` / `request_type` /
  `response_type` for working with any RPC without a connection.
- `bale-xyz` CLI: `info`, `services`, `methods`, `search`, `describe`.

**Client**
- One `Client` class covering both connection modes — user sessions and bot
  tokens — with automatic credential detection.
- **84 public methods**: messaging, media, chats, groups, users, calls and raw
  RPC.
- Three authentication paths: session string (`<user_id>:<jwt>`), browser
  cookie import (Firefox, Chromium family, across all platforms), and phone +
  SMS with optional two-factor.
- Full Meet coverage: all **30** `bale.meet.v1.Meet` RPCs wrapped, with
  voice as the default and video opt-in.
- File upload and media sending: `upload_file`, `send_file`, `send_photo`,
  `send_video`, `send_voice`, `send_audio`, `send_document`, `download_file`,
  `get_file_url`, `get_upload_limits`.
- Events, filters, dispatcher and a small FSM with pluggable storage, in both
  Telethon and Pyrogram styles.
- `BotApi` for `https://tapi.bale.ai`, including long polling and webhooks.

**Documentation**
- A 20-page static documentation site under `docs/`: searchable, dark-mode
  aware, responsive, and free of any build step or CDN dependency.
- `scripts/check_docs.py` verifies that the documentation matches the code —
  every referenced method must exist, every link and anchor must resolve, and
  the headline numbers must still be accurate.

### Fixed

Issues found by verifying payloads byte-for-byte against a real browser
capture (a `.har` file with 105 WebSocket frames):

- **WebSocket metadata** — `browser_version` is a string (`"158.0.0.0"`), not
  a `fixed64`. The six `mt_*` keys and `language` were missing entirely. All
  12 keys now match the browser exactly.
- **Inconsistent key casing** — `to_dict()` returned camelCase at the top
  level and snake_case deeper down. Because `create_conference` looked up
  `call["id"]`, it never found it and silently skipped link generation. Every
  level is now normalised to snake_case.
- **`documentMessage` field types** — `fileId` and `accessHash` are bare
  `int64` fields rather than `{value: …}` wrappers, and the caption field is
  singular (`caption`, not `captions`).
- **Empty media variants were dropped** — protobuf 3 does not serialise a
  sub-message whose fields are all default, so a media `ext` variant with no
  dimensions or duration vanished on the wire. The builder now emits
  non-default metadata so the variant survives.

### Known limitations

- The authenticated paths were verified by construction and by live handshake
  (the socket rejects an invalid token with code `4401`; gRPC-web returns a
  real `transactionHash`; the Bot API returns a real `401`), but not by a full
  logged-in session.
- The protocol index is pinned to web build **5.5.1**. Regenerate it with
  `scripts/build_protocol_index.py` when Bale ships a new build.
- LiveKit room control requires the optional `voice` extra.

### Verification

Release 1.0.0 was checked end to end before publishing:

- `pytest` — 73 tests passed.
- `scripts/check_docs.py` — 40 pages (20 English + 20 Persian), 66 client
  methods and 7 dynamic helpers verified against the source.
- `ruff check src tests` — clean.
- The wheel installs into an empty virtualenv, imports, and round-trips an RPC
  (`encode` → `decode`); the `bale-xyz` CLI reports 52 services, 683 RPCs and
  1,960 codecs from the installed copy.
- The sdist unpacks standalone and passes the same test and docs checks.

[1.0.0]: https://github.com/iloveforduck/bale-xyz/releases/tag/v1.0.0
