"""Page bodies for the documentation site.

Each ``Page.body`` is raw HTML; ``scripts/build_docs.py`` wraps it in the shared
chrome.  Headings with an ``id`` automatically become sidebar-visible anchors in
the in-page table of contents and entries in the search index.
"""

from __future__ import annotations

from build_docs import Page

VERSION = "1.0.0"


# ----------------------------------------------------------------------
# 1. overview
# ----------------------------------------------------------------------
OVERVIEW = """
<section class="hero">
<h1>Every part of Bale, in one async client.</h1>
<p class="lead">
  <strong>bale xyz</strong> is a complete Python client for the Bale messenger
  (بله). User sessions, bot tokens, voice calls, and typed access to all
  <strong>683 internal RPCs</strong> — rebuilt at import time from the official
  web protocol, with no generated boilerplate to maintain.
</p>

<div class="badges">
  <span class="badge ok">683 RPCs typed</span>
  <span class="badge ok">30/30 Meet methods</span>
  <span class="badge info">Python 3.10+</span>
  <span class="badge">MIT</span>
  <span class="badge">zero code-gen</span>
</div>

<div class="btn-row">
  <a class="btn btn-primary" href="install.html">Install now →</a>
  <a class="btn btn-ghost" href="quickstart.html">Quick start</a>
  <a class="btn btn-ghost" href="conferences.html">Voice conferences</a>
</div>
</section>

<div class="stats">
  <div class="stat"><b>683</b><span>RPC methods</span></div>
  <div class="stat"><b>52</b><span>services</span></div>
  <div class="stat"><b>5,520</b><span>typed fields</span></div>
  <div class="stat"><b>30</b><span>Meet calls</span></div>
  <div class="stat"><b>73</b><span>tests</span></div>
</div>

<h2 id="why">Why this library</h2>

<p>
  Most Bale clients either stop at the Bot API or hard-code a handful of
  endpoints. bale xyz takes the third path: it reconstructs the <em>entire</em>
  protocol description from the public web bundle, then builds real protobuf
  messages at runtime. That means every RPC — even the obscure ones like
  <code>bale.kifpool.v1.Kifpool</code> — produces a proper typed request, and a
  new Bale release only requires regenerating one index file.
</p>

<div class="grid grid-2">
  <a class="card" href="conferences.html">
    <span class="icon" aria-hidden="true">▤</span>
    <h3>Voice-first conferences</h3>
    <p>All 30 <code>bale.meet.v1.Meet</code> methods wrapped, with payloads verified byte-for-byte against a real browser capture.</p>
  </a>
  <a class="card" href="auth.html">
    <span class="icon" aria-hidden="true">◈</span>
    <h3>Three ways to authenticate</h3>
    <p>Phone + SMS code, an exported <code>user_id:jwt</code> string, or scraping the session straight out of a local browser.</p>
  </a>
  <a class="card" href="bots.html">
    <span class="icon" aria-hidden="true">◇</span>
    <h3>Bots and users, one API</h3>
    <p>Pass a bot token and the same <code>Client</code> speaks the Telegram-style Bot API. Sessions and bots coexist.</p>
  </a>
  <a class="card" href="raw-rpc.html">
    <span class="icon" aria-hidden="true">✦</span>
    <h3>Nothing is unreachable</h3>
    <p>Every RPC without a convenience wrapper is one <code>client.call(...)</code> away, with typed encoding handled for you.</p>
  </a>
</div>

<h2 id="architecture">How it fits together</h2>

<p>Five layers, each usable on its own:</p>

<div class="table-wrap">
<table>
<thead><tr><th>Layer</th><th>What it gives you</th><th>Module</th></tr></thead>
<tbody>
<tr><td><strong>Protocol</strong></td><td>683 request + 683 response protobuf types, built at import from <code>index.json</code></td><td><code>dynamic.py</code>, <code>proto/</code></td></tr>
<tr><td><strong>Transport</strong></td><td>Multiplexed WebSocket with request indices; gRPC-web for auth and uploads</td><td><code>transports/</code></td></tr>
<tr><td><strong>RPC</strong></td><td><code>call(service, method, payload)</code> → parsed response message</td><td><code>rpc.py</code></td></tr>
<tr><td><strong>Client</strong></td><td>74 high-level methods: messages, media, chats, calls</td><td><code>client.py</code></td></tr>
<tr><td><strong>Framework</strong></td><td>Events, filters, dispatcher, FSM — Telethon and Pyrogram styles</td><td><code>events.py</code>, <code>filters.py</code>, <code>fsm.py</code></td></tr>
</tbody>
</table>
</div>

<h2 id="honest">What is verified, and what is not</h2>

<div class="warn">
  <strong>Read this before you trust the library with an important account.</strong>
  <p>
    The protocol, transports, encoders and conference payloads are verified
    against a real browser capture (a <code>.har</code> file) and a live
    handshake. But no end-to-end login with a real account was performed during
    development. The first thing you should run with your own credentials is
    <code>await client.start()</code> followed by {" "}
    <code>await client.create_meet_link()</code>.
  </p>
</div>

<div class="table-wrap">
<table>
<thead><tr><th>Area</th><th>Status</th><th>Evidence</th></tr></thead>
<tbody>
<tr><td>Protobuf encoding</td><td><span class="badge ok">verified</span></td><td>Byte-identical to captured frames for <code>GenerateCallLink</code>, <code>GetWssURL</code>, <code>JoinGroupCall</code>, <code>SetLinkTitle</code></td></tr>
<tr><td>WebSocket handshake metadata</td><td><span class="badge ok">verified</span></td><td>All 12 <code>key_values</code> match the browser exactly</td></tr>
<tr><td>Auth flow</td><td><span class="badge info">live handshake</span></td><td>Reached Bale's servers; returned a real <code>transactionHash</code> and code <code>4401</code></td></tr>
<tr><td>gRPC-web transport</td><td><span class="badge info">live handshake</span></td><td>Real <code>transactionHash</code> received over HTTP/2</td></tr>
<tr><td>Bot API</td><td><span class="badge info">live 401</span></td><td>Request reaches <code>tapi.bale.ai</code> and is rejected with the expected auth error</td></tr>
<tr><td>Full logged-in session</td><td><span class="badge">untested</span></td><td>Needs your credentials</td></tr>
</tbody>
</table>
</div>

<p><a href="limitations.html">Full limitations →</a></p>
"""


# ----------------------------------------------------------------------
# 2. install
# ----------------------------------------------------------------------
INSTALL = """
<h1>Installation</h1>
<p class="lead">
  bale xyz is a pure-Python wheel with three runtime dependencies. No compiler,
  no protoc, no build step.
</p>

<h2 id="pip">Install from PyPI</h2>

<pre><code>pip install bale-xyz</code></pre>

<p>
  For anything that involves actually joining a call room you also want the
  LiveKit WebRTC stack:
</p>

<pre><code>pip install "bale-xyz[voice]"</code></pre>

<blockquote>
  <p>
    The import name is <code>balexyz</code>, the distribution name is
    <code>bale-xyz</code>. That split is intentional: PyPI normalises
    <code>_</code> and <code>-</code> to the same thing, so <code>balexyz</code>
    would collide with the module name in some toolchains.
  </p>
</blockquote>

<h2 id="requirements">Requirements</h2>

<div class="table-wrap">
<table>
<thead><tr><th>Item</th><th>Version</th><th>Why</th></tr></thead>
<tbody>
<tr><td>Python</td><td>3.10, 3.11, 3.12, 3.13</td><td>Uses <code>X | Y</code> unions and <code>match</code>-free modern syntax</td></tr>
<tr><td><code>protobuf</code></td><td>&gt;= 7.35.1, &lt; 8</td><td>Dynamic message construction</td></tr>
<tr><td><code>websockets</code></td><td>&gt;= 13.0</td><td>The main RPC link</td></tr>
<tr><td><code>httpx</code></td><td>&gt;= 0.27</td><td>gRPC-web, Bot API, uploads</td></tr>
<tr><td><code>livekit</code></td><td>&gt;= 0.17</td><td>Optional — only for joining real call rooms</td></tr>
</tbody>
</table>
</div>

<h2 id="venv">Isolated install (recommended)</h2>

<pre><code>python -m venv .venv
source .venv/bin/activate        # Windows: .venv\\Scripts\\activate
pip install --upgrade pip
pip install "bale-xyz[voice]"</code></pre>

<h2 id="from-source">Install from the GitHub checkout</h2>

<p>You have three equivalent options once you unpack the zip:</p>

<div class="steps">
<ol class="steps">
<li>
  <p><strong>Straight from the folder</strong> — simplest, and it picks up local edits immediately.</p>
  <pre><code>cd bale-xyz
pip install -e ".[voice]"</code></pre>
  <p>Editable mode writes a <code>.pth</code> link, so <code>import balexyz</code> reads the source tree directly.</p>
</li>
<li>
  <p><strong>From a built wheel</strong> — closest to what PyPI ships.</p>
  <pre><code>cd bale-xyz
pip install build
python -m build --wheel
pip install dist/bale_xyz-1.0.0-py3-none-any.whl</code></pre>
</li>
<li>
  <p><strong>Directly from the zip file</strong> — pip can install an archive.</p>
  <pre><code>pip install /path/to/bale-xyz-1.0.0.zip</code></pre>
  <p>Extras work the same way: <code>pip install "/path/to/bale-xyz-1.0.0.zip[voice]"</code>.</p>
</li>
</ol>
</div>

<h2 id="from-git">Install from a git URL</h2>

<pre><code># latest main
pip install "git+https://github.com/iliasync/bale-xyz.git"

# pinned tag, with extras
pip install "bale-xyz[voice] @ git+https://github.com/iliasync/bale-xyz@v1.0.0"</code></pre>

<h2 id="verify">Verify the install</h2>

<p>The library ships a CLI that answers questions about the protocol with no credentials and no network:</p>

<pre><code>bale-xyz info</code></pre>

<pre><code>bale-xyz 1.0.0
  services        : 52
  RPC methods     : 683
  wire codecs     : 1960
  index release   : web@5.5.1+169491</code></pre>

<p>And from Python:</p>

<pre><code>import balexyz

print(balexyz.__version__)
print(len(balexyz.dynamic.INDEX.all_methods()), "RPCs")</code></pre>

<h2 id="troubleshooting">Troubleshooting</h2>

<div class="table-wrap">
<table>
<thead><tr><th>Symptom</th><th>Fix</th></tr></thead>
<tbody>
<tr><td><code>ModuleNotFoundError: No module named 'balexyz'</code></td><td>You are probably in a different interpreter. Run <code>python -c "import sys; print(sys.executable)"</code> and install with that exact interpreter.</td></tr>
<tr><td><code>TypeError: Descriptors cannot be created directly</code></td><td>An old <code>protobuf</code> is shadowing the new one. <code>pip install -U "protobuf>=7.35.1"</code>.</td></tr>
<tr><td><code>ResolutionImpossible</code> on <code>protobuf</code></td><td>Another package pinned protobuf &lt; 7. Use a separate venv for bale xyz.</td></tr>
<tr><td>Wheel builds but <code>index.json</code> is missing</td><td>Install from the sdist or repo, not a hand-zipped <code>src/</code> folder — or check <code>pyproject.toml</code> <code>package-data</code>.</td></tr>
<tr><td><code>ImportError</code> on <code>livekit</code></td><td>Expected: it is an optional extra. <code>pip install "bale-xyz[voice]"</code>.</td></tr>
</tbody>
</table>
</div>

<div class="tip">
  <strong>The index is version-pinned on purpose.</strong>
  <p>
    <code>index.json</code> describes the protocol of web build
    <code>5.5.1</code>. Bale changes endpoints without notice, so a mismatch
    shows up as an <code>UNIMPLEMENTED</code> RPC rather than a silent
    corruption. To regenerate against a newer bundle, see
    <a href="api-protocol.html#rebuild">Rebuilding the index</a>.
  </p>
</div>
"""


# ----------------------------------------------------------------------
# 3. quickstart
# ----------------------------------------------------------------------
QUICKSTART = """
<h1>Quick start</h1>
<p class="lead">Five minutes from <code>pip install</code> to a message sent and a meeting link created.</p>

<h2 id="hello">1. Say hello</h2>

<div class="filename">hello.py</div>
<pre><code>import asyncio
from balexyz import Client


async def main() -> None:
    # A session string is "<user_id>:<jwt>". See the Authentication page.
    async with Client("256049633:eyJhbGciOi...") as client:
        print("logged in as", client.user_id)

        await client.send_message("987654321|1", "hello from bale xyz")
        await client.send_message("me", "note to self")


asyncio.run(main())</code></pre>

<div class="note">
  <strong>What just happened.</strong>
  <p>
    <code>async with</code> connects the WebSocket, authenticates, and calls
    <code>GetMe</code> to populate <code>client.me</code>. The peer
    <code>"987654321|1"</code> is Bale's canonical <code>id|type</code> form.
    See <a href="messaging.html#peers">peer addressing</a> for the short forms.
  </p>
</div>

<h2 id="meeting">2. Create a meeting link</h2>

<p>This is exactly what the browser's “create call” button does:</p>

<pre><code>meeting = await client.create_meet_link(title="Team sync", is_public=True)

print(meeting["link"])        # https://meet.bale.ai/i/zfqw-52pog-g5o5
print(meeting["expires_in"])  # 10800  → three hours</code></pre>

<h2 id="voice">3. Start an audio-only conference for a group</h2>

<pre><code>result = await client.create_conference(
    "987654321|2",   # the group
    voice=True,      # ← audio only; video=False would enable the camera
)
call = result["group_call"]
print(call["id"], call["room"])</code></pre>

<h2 id="events">4. React to incoming messages</h2>

<pre><code>@client.on_message()
async def handler(message):
    print(message.text, "from", message.sender_id)

    if message.text == "/ping":
        await message.reply("pong")


await client.run_forever()</code></pre>

<h2 id="bot">5. Or use a bot token</h2>

<p>The same class. Detection is automatic — a string matching <code>123456:ABC…</code> is treated as a bot token.</p>

<pre><code>from balexyz import Client

bot = Client("123456789:AAH4x-veryLongTokenValueHere")

async with bot:
    me = await bot.get_me()
    print(me["username"])

    await bot.send_message("987654321|1", "beep")</code></pre>

<h2 id="offline">6. Explore without credentials</h2>

<p>Great for discovery before you have a session:</p>

<pre><code>from balexyz import Client, dynamic

# Describe any of the 683 RPCs — request and response, no network
print(dynamic.describe("bale.meet.v1.Meet", "StartGroupCall"))

# Build a payload and look at the bytes
raw = dynamic.encode(
    "bale.meet.v1.Meet", "GenerateCallLink", {"isPublic": True}
)
print(raw.hex())   # 0801  — identical to the browser's frame</code></pre>

<h2 id="patterns">Patterns that save you time</h2>

<div class="grid grid-2">
  <div class="card">
    <h3>Timeouts</h3>
    <p><code>Client(cred, timeout=30.0)</code> applies to every RPC, the WebSocket and the Bot API.</p>
  </div>
  <div class="card">
    <h3>Disable session persistence</h3>
    <p><code>Client(cred, session_dir="")</code> keeps JWTs in memory only. Useful for tests and CI.</p>
  </div>
  <div class="card">
    <h3>Async or blocking</h3>
    <p><code>await client.run()</code> awaits one coroutine; <code>client.run_forever()</code> blocks like Telethon.</p>
  </div>
  <div class="card">
    <h3>Avoid the async trap</h3>
    <p>Never call <code>asyncio.run()</code> twice on the same client. Create one event loop per process.</p>
  </div>
</div>

<h2 id="next">Where to go next</h2>

<ul>
  <li><a href="auth.html">Authentication</a> — the three login paths and their trade-offs</li>
  <li><a href="messaging.html">Messages &amp; media</a> — replies, edits, forwarding, uploads</li>
  <li><a href="conferences.html">Conferences &amp; Meet</a> — the complete call surface</li>
  <li><a href="raw-rpc.html">Raw RPC</a> — reaching the other 600 methods</li>
</ul>
"""


# ----------------------------------------------------------------------
# 4. auth
# ----------------------------------------------------------------------
AUTH = """
<h1>Authentication</h1>
<p class="lead">
  <code>Client</code> accepts three kinds of credential and picks the right code
  path from the string you give it. Bots and user sessions are detected
  automatically.
</p>

<h2 id="matrix">Which method should I use?</h2>

<div class="table-wrap">
<table>
<thead><tr><th>Method</th><th>Credential</th><th>Good for</th><th>Needs the app installed?</th></tr></thead>
<tbody>
<tr><td><a href="#session">Session string</a></td><td><code>"256049633:eyJ…"</code></td><td>Servers, scripts, CI</td><td>Already logged in once</td></tr>
<tr><td><a href="#browser">Browser import</a></td><td>Nothing — reads cookies</td><td>Local scripts, migrating off the web</td><td>Yes (logged into web.bale.ai)</td></tr>
<tr><td><a href="#phone">Phone + code</a></td><td><code>"989120000000"</code></td><td>Fresh headless deployments</td><td>Yes, to receive the SMS</td></tr>
<tr><td><a href="#bot">Bot token</a></td><td><code>"123456:ABC…"</code></td><td>Bots, notifications</td><td>No</td></tr>
</tbody>
</table>
</div>

<h2 id="session">Session string</h2>

<p>The canonical form is <code>&lt;user_id&gt;:&lt;jwt&gt;</code>. Everything after the first colon is the token, so JWTs with dots are fine.</p>

<pre><code>from balexyz import Client

client = Client("256049633:eyJhbGciOiJIUzI1NiJ9.payload.signature")
await client.start()

print(client.user_id)      # 256049633
print(client.is_user)      # True</code></pre>

<p>Export it once you are logged in, and keep it somewhere safe:</p>

<pre><code>token = await client.export_session()
print(token)               # "256049633:eyJhbGciOi..."</code></pre>

<div class="danger">
  <strong>That string is a full account takeover.</strong>
  <p>
    Anyone holding it can read and send messages as you, including in
    encrypted chats. Never commit it, never log it, never paste it into an
    issue. The default <code>session_dir="./sessions"</code> writes it with
    mode <code>0o600</code>; pass <code>session_dir=""</code> to keep it in
    memory only.
  </p>
</div>

<h2 id="browser">Import from a local browser</h2>

<p>
  The web client stores its session in cookies. bale xyz can read them directly
  from the profile of an already-logged-in browser — no password, no SMS.
</p>

<pre><code>from balexyz import Client, Session

# Automatic: detects firefox / chrome / chromium / edge / brave / opera / vivaldi
session = Session.from_browser()

# Or be explicit
session = Session.from_firefox()                    # ~/.mozilla/firefox/...
session = Session.from_chromium("chrome")           # Windows, macOS, Linux
session = Session.from_chromium("edge", profile_path="/custom/profile")

client = Client(str(session))
await client.start()</code></pre>

<div class="table-wrap">
<table>
<thead><tr><th>Platform</th><th>Handled</th></tr></thead>
<tbody>
<tr><td>Linux</td><td>Native <code>~/.config</code>, Snap, Flatpak</td></tr>
<tr><td>Windows</td><td><code>%APPDATA%</code> / <code>%LOCALAPPDATA%</code></td></tr>
<tr><td>macOS</td><td><code>~/Library/Application Support</code></td></tr>
<tr><td>Android (Termux)</td><td><code>~/../usr/share</code> paths</td></tr>
</tbody>
</table>
</div>

<div class="warn">
  <strong>Chromium locks its cookie database while running.</strong>
  <p>
    Close the browser first. If you cannot, point
    <code>profile_path</code> at a copied profile directory. On macOS the
    <code>Cookies</code> file may also be encrypted with a Keychain-held key —
    bale xyz does not attempt to decrypt it.
  </p>
</div>

<h2 id="phone">Phone number + SMS code</h2>

<p>
  The flow is <code>StartPhoneAuth</code> → <code>ValidateCode</code> →
  (optional <code>ValidatePassword</code>). The client drives it for you and
  prompts with plain <code>input()</code> unless you supply callbacks.
</p>

<pre><code>from balexyz import Client

client = Client(
    "989120000000",
    phone_prompt=None,          # the number is already known
    code_prompt=None,           # → input("Enter verification code: ")
    password_prompt=None,       # → input("Two-factor password: ")
    session_name="work",
)
await client.start()</code></pre>

<h3 id="custom-prompts">Driving the prompts yourself</h3>

<p>Prompt callables may be sync or async, and can raise to abort:</p>

<pre><code>import asyncio

async def ask_code(prompt: str) -> str:
    # e.g. read from Redis, a web form, or a queue
    return await asyncio.to_thread(input, prompt)


client = Client(
    "989120000000",
    phone_prompt=lambda _: "989120000000",
    code_prompt=ask_code,
    password_prompt=lambda _: "my-2fa-password",
)</code></pre>

<h3 id="auth-states">The three possible outcomes</h3>

<div class="table-wrap">
<table>
<thead><tr><th>Outcome</th><th>What the client does</th></tr></thead>
<tbody>
<tr><td>Code accepted, account exists</td><td>Stores the session and connects immediately</td></tr>
<tr><td>Two-factor enabled</td><td><code>ValidateCode</code> returns no JWT; the client calls <code>ValidatePassword</code> with <code>password_prompt</code></td></tr>
<tr><td>New number</td><td>Raises <code>AuthError</code> — sign-up (<code>SignUp</code>) is not driven automatically; call it through <a href="raw-rpc.html">raw RPC</a></td></tr>
</tbody>
</table>
</div>

<div class="note">
  <strong>Code delivery differs by account.</strong>
  <p>
    <code>StartPhoneAuth</code> returns <code>sentCodeType</code>. When it is
    <code>3</code>, the code arrives inside the Bale app rather than by SMS — the
    client changes the prompt text accordingly. Watch
    <code>bale.auth.v1.Auth</code> for <code>ResendCode</code> and
    <code>CancelCode</code> if you need retries.
  </p>
</div>

<h2 id="bot">Bot token</h2>

<p>Auto-detected by the <code>\d+:[A-Za-z0-9_-]{20,}</code> shape:</p>

<pre><code>bot = Client("123456789:AAH4x-veryLongTokenValueHere")
await bot.start()

print(bot.is_bot)     # True
print((await bot.get_me())["first_name"])</code></pre>

<p>Bot mode talks to <code>https://tapi.bale.ai</code> only — it never opens the user WebSocket. See <a href="bots.html">Bot API</a>.</p>

<h2 id="persistence">Session storage</h2>

<div class="table-wrap">
<table>
<thead><tr><th>Argument</th><th>Default</th><th>Effect</th></tr></thead>
<tbody>
<tr><td><code>session_dir</code></td><td><code>"./sessions"</code></td><td>Directory for stored sessions; empty string disables persistence</td></tr>
<tr><td><code>session_name</code></td><td>derived from the user id</td><td>Filename inside <code>session_dir</code></td></tr>
<tr><td><code>device_title</code></td><td><code>"bale xyz"</code></td><td>Name shown under "active sessions" in Bale</td></tr>
</tbody>
</table>
</div>

<pre><code># ephemeral: nothing touches the disk
client = Client(cred, session_dir="")

# multiple accounts side by side
work = Client(cred_a, session_dir="sessions", session_name="work")
personal = Client(cred_b, session_dir="sessions", session_name="personal")</code></pre>

<h2 id="errors">Auth errors</h2>

<pre><code>from balexyz import AuthError, SessionError, ClientStateError

try:
    await client.start()
except AuthError as exc:
    print("rejected:", exc.code, exc.message)       # e.g. 4401 wrong code
except SessionError as exc:
    print("cookie extraction failed:", exc)
except ClientStateError as exc:
    print("client used before connecting:", exc)</code></pre>
"""


# ----------------------------------------------------------------------
# 5. messaging
# ----------------------------------------------------------------------
MESSAGING = """
<h1>Messages &amp; media</h1>
<p class="lead">
  Send, reply, edit, forward, react and upload. Every method works with a peer
  string, a bare id, or a resolved <code>@username</code>.
</p>

<h2 id="peers">Peer addressing</h2>

<p>Bale identifies a conversation by <code>(id, type)</code>. Three textual forms are accepted everywhere:</p>

<div class="table-wrap">
<table>
<thead><tr><th>Form</th><th>Example</th><th>Meaning</th></tr></thead>
<tbody>
<tr><td><code>"id|type"</code></td><td><code>"987654321|2"</code></td><td>Canonical wire form</td></tr>
<tr><td>bare id</td><td><code>987654321</code></td><td>Assumed to be a user</td></tr>
<tr><td>username</td><td><code>"@bale_team"</code></td><td>Resolved lazily</td></tr>
<tr><td><code>"me"</code></td><td><code>"me"</code></td><td>Your own saved messages</td></tr>
</tbody>
</table>
</div>

<div class="table-wrap">
<table>
<thead><tr><th>Type</th><th>Constant</th><th>Meaning</th></tr></thead>
<tbody>
<tr><td>1</td><td><code>Peer.user</code></td><td>Private chat</td></tr>
<tr><td>2</td><td><code>Peer.group</code></td><td>Legacy group</td></tr>
<tr><td>3</td><td><code>Peer.channel</code></td><td>Broadcast channel</td></tr>
<tr><td>4</td><td><code>Peer.bot</code></td><td>Bot account</td></tr>
<tr><td>5</td><td><code>Peer.supergroup</code></td><td>Modern supergroup</td></tr>
<tr><td>6</td><td><code>Peer.thread</code></td><td>Forum thread</td></tr>
</tbody>
</table>
</div>

<pre><code>from balexyz import Peer

Peer.parse("987654321|2").to_dict()    # {"id": 987654321, "type": 2}
Peer.parse(987654321).to_dict()        # {"id": 987654321, "type": 1}
str(Peer.parse("@bale_team"))          # "@bale_team"</code></pre>

<h2 id="send">Sending text</h2>

<pre><code># plain
await client.send_message("987654321|1", "hello")

# reply to a specific message
await client.send_message("987654321|1", "see above", reply_to=12345)

# no notification sound
await client.send_message("987654321|1", "deploy finished", silent=True)</code></pre>

<p>Signature:</p>

<div class="api">
  <div class="api-head"><span class="kw">async</span> <span class="name">send_message</span>(chat_id, text, *, reply_to=None, silent=False, edit=False)</div>
  <div class="api-body">
    <dl>
      <dt>chat_id</dt><dd>Peer string, bare id or <code>@username</code></dd>
      <dt>text</dt><dd>Plain text; markup is not parsed by the server</dd>
      <dt>reply_to</dt><dd>Message id to quote</dd>
      <dt>silent</dt><dd>Suppress the push notification</dd>
      <dt>edit</dt><dd>Route to <code>EditMessage</code> instead of <code>SendMessage</code></dd>
      <dt>returns</dt><dd>The raw response message (<code>bale.messaging.v2</code>)</dd>
    </dl>
  </div>
</div>

<h2 id="edit-delete">Edit and delete</h2>

<pre><code>await client.edit_message("987654321|1", message_id=12345, text="corrected")

# revoke=True deletes for everyone; False only for your own view
await client.delete_messages("987654321|1", [12345, 12346], revoke=True)</code></pre>

<p>On a <code>Message</code> object the same thing is shorter:</p>

<pre><code>await message.edit_text("new body")
await message.delete()
await message.seen()          # mark the chat as read</code></pre>

<h2 id="upload">Files and media</h2>

<p>
  Bale has no single "send file" RPC. The browser reserves an upload slot, pushes
  the bytes to a Nasim URL, then sends a message that references the file id.
  bale xyz exposes all three layers, plus one-call shortcuts.
</p>

<h3 id="upload-three-steps">The three layers</h3>

<div class="api">
  <div class="api-head"><span class="kw">async</span> <span class="name">upload_file</span>(path=None, *, data=None, name=None, mime_type="application/octet-stream", chat_id=None, kind="document", put=True)</div>
  <div class="api-body">
    <p>Reserve a slot (<code>GetNasimFileUploadUrl</code>), then <code>PUT</code> the bytes to the returned URL. Returns a reference you can reuse.</p>
    <pre><code>info = await client.upload_file("report.pdf", mime_type="application/pdf")

info["file_id"]      # 99887766
info["url"]          # https://nasim.ble.ir/put/...
info["duplicate"]    # True → Bale already had these bytes; no PUT was made
info["size"]         # 184320
info["crc"]          # zlib.crc32 of the payload</code></pre>
    <p>Pass <code>put=False</code> to stop after the slot is reserved and stream the bytes yourself.</p>
  </div>
</div>

<div class="api">
  <div class="api-head"><span class="kw">async</span> <span class="name">send_file</span>(chat_id, path=None, *, data=None, name=None, mime_type="…", caption=None, kind="document", width=0, height=0, duration=0, reply_to=None, silent=False)</div>
  <div class="api-body">
    <p>Upload and send in one call. Use this when you do not want to manage the reference.</p>
    <pre><code>await client.send_file("987654321|1", "report.pdf",
                       caption="Q4 numbers", mime_type="application/pdf")</code></pre>
  </div>
</div>

<div class="api">
  <div class="api-head"><span class="kw">async</span> <span class="name">download_file</span>(file_id, *, ciphertext=False) → bytes</div>
  <div class="api-body">
    <p>Resolve the id to a CDN URL (<code>GetNasimFileUrl</code>) and download it. Use <code>get_file_url()</code> if you only want the link.</p>
  </div>
</div>

<h3 id="media-shortcuts">Media shortcuts</h3>

<p>
  These set the right MIME type and the <code>ext</code> variant, so the
  recipient sees a photo bubble instead of a paperclip:
</p>

<div class="table-wrap">
<table>
<thead><tr><th>Method</th><th>MIME</th><th><code>ext</code> variant</th><th>Extra metadata</th></tr></thead>
<tbody>
<tr><td><code>send_photo</code></td><td><code>image/jpeg</code></td><td><code>documentExPhoto</code></td><td><code>width</code>, <code>height</code></td></tr>
<tr><td><code>send_video</code></td><td><code>video/mp4</code></td><td><code>documentExVideo</code></td><td><code>width</code>, <code>height</code>, <code>duration</code></td></tr>
<tr><td><code>send_voice</code></td><td><code>audio/ogg</code></td><td><code>documentExVoice</code></td><td><code>duration</code></td></tr>
<tr><td><code>send_audio</code></td><td><code>audio/mpeg</code></td><td><code>documentExAudio</code></td><td><code>duration</code></td></tr>
<tr><td><code>send_document</code></td><td>yours</td><td>none</td><td>—</td></tr>
</tbody>
</table>
</div>

<pre><code>await client.send_photo("987654321|1", "cat.jpg", caption="look", width=1280, height=960)
await client.send_voice("987654321|1", "note.ogg", duration=12)
await client.send_document("987654321|1", "invoice.pdf", name="invoice.pdf",
                           mime_type="application/pdf")</code></pre>

<div class="warn">
  <strong>Why dimensions are not optional in spirit.</strong>
  <p>
    Protobuf 3 does not serialise a sub-message whose fields are all default, so
    an empty <code>ext</code> variant would vanish on the wire and the file
    would render as a plain document. Pass real <code>width</code>/<code>height</code>
    for images and <code>duration</code> for audio and video; if you omit them
    the library substitutes a harmless <code>1</code> so the variant survives.
  </p>
</div>

<h3 id="upload-quota">Quota</h3>

<pre><code>limits = await client.get_upload_limits()
print(limits["upload_limit_bytes"], limits["permanent_max_bytes"])</code></pre>

<h3 id="encoding-note">What the payload actually looks like</h3>

<p>
  <code>documentMessage</code> has no wrappers on the id fields — this is the
  single most common source of broken uploads in other libraries:
</p>

<pre><code>{
  "documentMessage": {
    "fileId":     99887766,          # int64, NOT {"value": ...}
    "accessHash": 0,                 # int64, NOT {"value": ...}
    "fileSize":   184320,            # int32
    "name":       "report.pdf",
    "mimeType":   "application/pdf",
    "caption":    {"text": "Q4"},    # singular, not "captions"
    "ext":        {"documentExPhoto": {"w": 1280, "h": 960}}
  }
}</code></pre>

<p>
  Pinned by <code>tests/test_media.py</code>, which encodes and decodes the real
  descriptor rather than trusting a dict literal.
</p>

<h2 id="message-object">The <code>Message</code> object</h2>

<p>Incoming messages arrive wrapped in a <code>Message</code> with 57 public members. The useful ones:</p>

<div class="table-wrap">
<table>
<thead><tr><th>Member</th><th>Returns</th></tr></thead>
<tbody>
<tr><td><code>message.text</code></td><td>The plain text, or empty for media-only messages</td></tr>
<tr><td><code>message.id</code> / <code>message_id</code></td><td>The message id</td></tr>
<tr><td><code>message.sender_id</code></td><td>Author peer id</td></tr>
<tr><td><code>message.chat_id</code></td><td>Conversation peer id</td></tr>
<tr><td><code>message.is_outgoing</code></td><td>Sent by you</td></tr>
<tr><td><code>message.is_reply</code></td><td>Quotes another message</td></tr>
<tr><td><code>message.photo</code> / <code>document</code> / <code>video</code> / <code>voice</code> / <code>audio</code></td><td>Media accessors, or <code>None</code></td></tr>
<tr><td><code>message.buttons</code></td><td>Inline keyboard rows</td></tr>
<tr><td><code>message.command</code> / <code>command_args</code></td><td><code>"/start"</code> and the trailing arguments</td></tr>
<tr><td><code>message.content</code></td><td>The decoded structured body</td></tr>
</tbody>
</table>
</div>

<p>Actions:</p>

<pre><code>await message.reply("got it")
await message.answer("also works")          # alias for reply
await message.forward("555|1")
await message.copy("555|1")
await message.react("❤️")
await message.remove_reaction()
await message.pin()                          # pin in the chat
await message.download("/tmp/photo.jpg")</code></pre>

<h2 id="chat-helper">The <code>Chat</code> object</h2>

<pre><code>chat = await client.get_chat("987654321|2")

chat.title            # group name
chat.is_group         # True
await chat.send("hello everyone")
await chat.send_action("typing")
history = await chat.load_history(limit=50)</code></pre>

<h2 id="history">History and search</h2>

<pre><code>page = await client.get_history("987654321|2", limit=50)
for msg in page.get("messages", []):
    print(msg["id"], msg.get("text", "")[:40])

# paginate backwards
older = await client.get_history("987654321|2", limit=50, before=min_id)

await client.search_messages("987654321|2", "invoice", limit=20)
await client.search_users("sara", limit=10)</code></pre>

<h2 id="typing">Typing indicator</h2>

<pre><code>await client.send_typing("987654321|1")              # "typing"
await client.send_typing("987654321|1", "uploading")  # other actions</code></pre>
"""
