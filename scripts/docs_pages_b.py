"""Page bodies, part B: chats, conferences, bots, events, FSM, raw RPC."""

from __future__ import annotations

from build_docs import Page

# ----------------------------------------------------------------------
CHATS = """
<h1>Chats, groups and users</h1>
<p class="lead">
  Listing dialogs, reading history, and the handful of group-management RPCs that
  have convenience wrappers. Everything else is one
  <a href="raw-rpc.html">raw call</a> away.
</p>

<h2 id="dialogs">Dialogs</h2>

<pre><code>page = await client.get_dialogs(limit=100)

for dialog in page.get("dialogs", []):
    print(dialog["peer"], dialog.get("title"))</code></pre>

<p>Each entry carries the peer, the last message, unread counters and pin state.</p>

<h2 id="chat-object">A single chat</h2>

<pre><code>chat = await client.get_chat("987654321|2")

chat.title
chat.is_private / chat.is_group / chat.is_channel
chat.full_name
chat.mention()                # "@..." for usernames
await chat.send("hello")
await chat.send_action("typing")
await chat.load_history(limit=50)
await chat.leave()</code></pre>

<div class="api">
  <div class="api-head"><span class="kw">async</span> <span class="name">get_chat</span>(chat_id) → dict</div>
  <div class="api-body"><p>Resolves any peer form into a chat record. Returns the decoded <code>bale.groups</code> / <code>bale.users</code> response as a dict.</p></div>
</div>

<h2 id="history">History</h2>

<pre><code>page = await client.get_history("987654321|2", limit=50)

for msg in page.get("messages", []):
    print(msg.get("id"), msg.get("text", "")[:60])

# older pages: pass the smallest id you already have
older = await client.get_history("987654321|2", limit=50, before=minimum_id)</code></pre>

<div class="note">
  <strong>Keys are snake_case.</strong>
  <p>
    Every dict returned by <code>get_history</code>, <code>get_chat</code> and
    friends is normalised to snake_case at every nesting level. This is
    deliberate: the recovered protocol AST uses webpack's camelCase, and mixing
    the two spellings silently broke link generation in early builds.
  </p>
</div>

<h2 id="groups">Groups</h2>

<div class="table-wrap">
<table>
<thead><tr><th>Method</th><th>Does</th></tr></thead>
<tbody>
<tr><td><code>create_group(title, members=())</code></td><td>Creates a group, optionally seeding members</td></tr>
<tr><td><code>get_group_info(chat_id)</code></td><td>Full group record: members, permissions, invite link</td></tr>
<tr><td><code>add_group_member(chat_id, user)</code></td><td>Adds one member</td></tr>
<tr><td><code>remove_group_member(chat_id, user)</code></td><td>Kicks one member</td></tr>
</tbody>
</table>
</div>

<pre><code>group = await client.create_group("Deploy alerts", members=["111|1", "222|1"])
info = await client.get_group_info("987654321|2")
await client.add_group_member("987654321|2", "333|1")
await client.remove_group_member("987654321|2", "333|1")</code></pre>

<p>
  The full <code>bale.groups.v1.Groups</code> service has <strong>50</strong>
  methods (title editing, invite links, permissions, banning, admin rights…).
  List them with:
</p>

<pre><code>bale-xyz methods -s bale.groups.v1.Groups</code></pre>

<h2 id="users">Users</h2>

<pre><code>me = await client.get_me()

found = await client.search_users("sara", limit=10)
for user in found.get("users", []):
    print(user["id"], user.get("firstName") or user.get("first_name"))</code></pre>

<p>A <code>User</code> object exposes <code>full_name</code>, <code>mention()</code>, <code>phone</code>, <code>is_self</code>, and the actions <code>send_message</code>, <code>block</code>, <code>unblock</code>.</p>

<h2 id="search">Search</h2>

<pre><code>await client.search_messages("987654321|2", "invoice", limit=20)
await client.search_users("+98912", limit=5)
await client.resolve_username("@bale_team")</code></pre>

<h2 id="self">Your own account</h2>

<pre><code>client.user_id      # int
client.me           # dict from GetMe
client.is_user      # True for sessions
client.is_bot       # True for bot tokens
await client.send_message("me", "saved message")</code></pre>
"""


# ----------------------------------------------------------------------
CONFERENCES = """
<h1>Conferences &amp; Meet</h1>
<p class="lead">
  All <strong>30</strong> <code>bale.meet.v1.Meet</code> RPCs have a typed
  wrapper. Voice is the default; video is opt-in. Payloads for the four core
  calls are verified byte-for-byte against a real browser capture.
</p>

<div class="success">
  <strong>Audio first, by design.</strong>
  <p>
    <code>create_conference(..., voice=True)</code> sends
    <code>StartGroupCall</code> with <code>video=False</code>. That is what the
    web client does for a voice room — the camera stays off and no video track
    is published.
  </p>
</div>

<h2 id="vocabulary">Three different things people call "a call"</h2>

<div class="table-wrap">
<table>
<thead><tr><th>Thing</th><th>Entry point</th><th>Lifetime</th><th>Participants</th></tr></thead>
<tbody>
<tr><td><strong>Meet link</strong></td><td><code>create_meet_link()</code></td><td>Persistent room with a URL</td><td>Anyone with the link</td></tr>
<tr><td><strong>Group conference</strong></td><td><code>create_conference(peer)</code></td><td>Bound to a chat</td><td>Chat members</td></tr>
<tr><td><strong>Private call</strong></td><td><code>start_call(peer)</code></td><td>One-to-one, rings</td><td>Two</td></tr>
</tbody>
</table>
</div>

<h2 id="meet-link">Create a Meet link</h2>

<p>This is the browser's "create call" button, reproduced exactly:</p>

<pre><code>meeting = await client.create_meet_link(
    title="Team sync",     # optional; triggers SetLinkTitle
    is_public=True,        # anyone with the URL can join
    voice=True,            # audio-only room
)

meeting["link"]                  # https://meet.bale.ai/i/zfqw-52pog-g5o5
meeting["expires_in"]            # 10800 seconds → 3 hours
meeting["group_call"]["id"]      # 3989589941225409291
meeting["group_call"]["mode"]    # 3 → multi-peer</code></pre>

<div class="api">
  <div class="api-head"><span class="kw">async</span> <span class="name">create_meet_link</span>(*, title=None, is_public=True, voice=True)</div>
  <div class="api-body">
    <dl>
      <dt>emits</dt><dd><code>GenerateCallLink</code> → <code>SetLinkTitle</code> (only if a title is given)</dd>
      <dt>returns</dt><dd><code>{link, expires_in, group_call}</code></dd>
    </dl>
  </div>
</div>

<h2 id="group-call">Group conference</h2>

<pre><code>result = await client.create_conference(
    "987654321|2",       # the group peer
    voice=True,          # False → video
    mode="group",        # "group" | "multi_peer" | "live"
    public=False,
    title=None,
    invitees=(),
)

call = result["group_call"]
print(call["id"], call["room"], call["voice"])</code></pre>

<div class="table-wrap">
<table>
<thead><tr><th><code>mode</code></th><th>Int</th><th>Browser equivalent</th><th><code>video</code></th></tr></thead>
<tbody>
<tr><td><code>"group"</code></td><td>2</td><td>Group voice/video room</td><td><code>False</code> → audio</td></tr>
<tr><td><code>"multi_peer"</code></td><td>3</td><td><code>startMultiPeerCall</code> in the JS bundle</td><td><code>False</code> → audio</td></tr>
<tr><td><code>"live"</code></td><td>4</td><td>Live broadcast</td><td><code>False</code></td></tr>
</tbody>
</table>
</div>

<div class="note">
  <strong>About <code>startMultiPeerCall</code>.</strong>
  <p>
    That identifier exists in the web bundle but <em>not</em> in the protocol. It
    is a client-side helper that ends up calling
    <code>StartGroupCall</code> with <code>mode=3</code>. bale xyz maps it to
    <code>mode="multi_peer"</code> rather than inventing a method.
  </p>
</div>

<h2 id="join">Join, and actually connect</h2>

<p>Joining is two separate systems — an RPC for membership, then a WebRTC connection:</p>

<pre><code>conn = await client.join_conference(
    call_id,
    name="Alice",
    connect=False,        # just the RPC, returns a token
)

conn.room             # livekit room name
conn.token            # JWT for the media server
conn.permissions.can_publish

# now attach the media transport
room = await conn.connect()      # needs pip install "bale-xyz[voice]"</code></pre>

<ol class="steps">
<li><strong>RPC:<code> JoinGroupCall</code></strong> — payload <code>{callId, name:{text}}</code>. The response carries <code>groupCall.token</code>, a LiveKit JWT whose claims include <code>room</code>, <code>canPublish</code>, <code>canSubscribe</code> and <code>sub</code> (your user id).</li>
<li><strong>Resolve the media server:</strong> <code>GetWssURL</code> with the call id returns the node URL, e.g. <code>wss://meet-gwbm5.ble.ir</code>.</li>
<li><strong>WebRTC</strong> — connect to <code>wss://&lt;node&gt;/rtc/v1?access_token=…&amp;join_request=…</code>, negotiate SDP, exchange ICE.</li>
</ol>

<h2 id="private">Private one-to-one calls</h2>

<pre><code>await client.start_call("555|1", voice=True)     # ringing
await client.receive_call(call_id)               # mark as ringing on your side
await client.accept_call(call_id)                # answer
await client.discard_call(call_id)               # hang up</code></pre>

<h2 id="moderation">Moderate a live room</h2>

<pre><code>await client.mute_participant(call_id, "111|1", muted=True)
await client.remove_from_call(call_id, identity="spammer", block=True)
await client.raise_hand(call_id, "identity-42")
await client.lower_hand(call_id, "identity-42")
await client.send_call_reaction(call_id, "❤️")
await client.update_call_layout(call_id, "grid")

# approval flow for locked rooms
await client.ask_to_join_call(call_id, name="Bob")
await client.answer_join_request(call_id, requester="req-7", allow=True)</code></pre>

<h2 id="record">Record, stream, inspect</h2>

<pre><code>await client.start_call_recording(call_id, quality="high")
await client.stop_call_recording(call_id)

key = await client.start_call_stream("555|1", rtmp_server="rtmp://live/…")
await client.delete_call_stream("555|1")

await client.get_call("987654321|2")     # active call for a chat, or None
await client.get_ongoing_calls()         # every live call on the account
await client.get_call_logs(limit=20)
await client.delete_call_logs([call_id])
await client.get_call_state(call_id)
await client.submit_call_feedback(call_id, rate=5, opinion="clear audio")</code></pre>

<h2 id="links">Call links</h2>

<pre><code>link = await client.generate_call_link(call_id, public=True, title="Standup")
await client.set_call_link_title(call_id, "Renamed", link=link["link"])
details = await client.get_call_link_details(link["link"])</code></pre>

<div class="warn">
  <strong>A rough edge worth knowing.</strong>
  <p>
    <code>GenerateCallLink</code> takes <code>callId</code> as a bare int64, but
    <code>SetLinkTitle</code> expects <code>callId: {value: …}</code>. This
    asymmetry is in the protocol, not a bug in the library — both are handled,
    and <code>tests/test_meet_capture.py</code> pins the difference.
  </p>
</div>

<h2 id="coverage">Coverage table</h2>

<div class="table-wrap">
<table>
<thead><tr><th>RPC</th><th>Client method</th><th>HAR-verified</th></tr></thead>
<tbody>
<tr><td><code>StartGroupCall</code></td><td><code>create_conference</code></td><td>schema</td></tr>
<tr><td><code>GenerateCallLink</code></td><td><code>create_meet_link</code></td><td><span class="badge ok">bytes</span></td></tr>
<tr><td><code>SetLinkTitle</code></td><td><code>set_call_link_title</code></td><td>schema</td></tr>
<tr><td><code>GetWssURL</code></td><td><code>join_conference</code></td><td><span class="badge ok">bytes</span></td></tr>
<tr><td><code>JoinGroupCall</code></td><td><code>join_conference</code></td><td><span class="badge ok">bytes</span></td></tr>
<tr><td><code>GetOngoingCalls</code></td><td><code>get_ongoing_calls</code></td><td>response</td></tr>
<tr><td><code>GetCallLogs</code></td><td><code>get_call_logs</code></td><td>response</td></tr>
<tr><td colspan="3"><em>… the remaining 23 are wrapped and listed by <code>bale-xyz methods -s bale.meet.v1.Meet</code></em></td></tr>
</tbody>
</table>
</div>

<p><a href="har-verification.html">How the bytes were verified →</a></p>

<h2 id="escape">Escape hatch</h2>

<pre><code>await client.call("bale.meet.v1.Meet", "GetCallState", {"callId": 123})</code></pre>
"""


# ----------------------------------------------------------------------
BOTS = """
<h1>Bot API</h1>
<p class="lead">
  Pass a bot token and <code>Client</code> switches to
  <code>https://tapi.bale.ai</code> — Telegram-shaped JSON, no WebSocket. The
  <code>BotApi</code> class is also usable on its own.
</p>

<h2 id="detect">Automatic detection</h2>

<pre><code>from balexyz import Client

bot = Client("123456789:AAH4x-veryLongTokenValueHere")
await bot.start()

print(bot.is_bot)          # True
print(bot.is_user)         # False</code></pre>

<p>
  The token shape is <code>\\d+:[A-Za-z0-9_-]{20,}</code>. Anything else is
  treated as a user credential. You can also be explicit:
</p>

<pre><code>client = Client(bot_token="123456789:AAH…")
client = Client("ignored", bot_token="123456789:AAH…")   # bot wins</code></pre>

<h2 id="standalone">Standalone <code>BotApi</code></h2>

<pre><code>from balexyz import BotApi

bot = BotApi("123456789:AAH…")
me = await bot.get_me()

await bot.call("sendMessage", chat_id="987654321|1", text="hello")
await bot.close()</code></pre>

<h2 id="methods">Methods</h2>

<div class="table-wrap">
<table>
<thead><tr><th>Method</th><th>Notes</th></tr></thead>
<tbody>
<tr><td><code>get_me()</code></td><td>Bot identity</td></tr>
<tr><td><code>send_message(chat_id, text, **params)</code></td><td>Extra params pass through verbatim</td></tr>
<tr><td><code>edit_message_text(chat_id, message_id, text, **params)</code></td><td></td></tr>
<tr><td><code>delete_message(chat_id, message_id)</code></td><td></td></tr>
<tr><td><code>send_photo</code> / <code>send_video</code> / <code>send_document</code> / <code>send_voice</code> / <code>send_audio</code></td><td>Accepts a file id, URL, or upload</td></tr>
<tr><td><code>send_location(chat_id, latitude, longitude)</code></td><td></td></tr>
<tr><td><code>send_chat_action(chat_id, action)</code></td><td>typing, uploading_photo…</td></tr>
<tr><td><code>get_chat(chat_id)</code></td><td></td></tr>
<tr><td><code>get_updates(offset=None, timeout=None, limit=None)</code></td><td>Long polling</td></tr>
<tr><td><code>iter_updates()</code></td><td>Async generator wrapper</td></tr>
<tr><td><code>set_webhook</code> / <code>delete_webhook</code> / <code>get_webhook_info</code></td><td></td></tr>
<tr><td><code>answer_callback_query</code></td><td></td></tr>
<tr><td><code>set_my_commands</code></td><td>Command menu</td></tr>
<tr><td><code>call(method, **params)</code></td><td>Anything not wrapped</td></tr>
</tbody>
</table>
</div>

<h2 id="polling">Long polling</h2>

<pre><code>import asyncio

async def main():
    bot = BotApi("123456789:AAH…")
    offset = None

    while True:
        updates = await bot.get_updates(offset=offset, timeout=30)
        for update in updates.get("result", []):
            offset = update["update_id"] + 1
            message = update.get("message") or {}
            if message.get("text") == "/start":
                await bot.send_message(message["chat"]["id"], "welcome")

asyncio.run(main())</code></pre>

<h2 id="webhook">Webhook</h2>

<pre><code>await bot.set_webhook(url="https://example.com/bale", secret_token="s3cret")
info = await bot.get_webhook_info()
print(info["url"], info["pending_update_count"])
await bot.delete_webhook()</code></pre>

<h2 id="errors">Errors</h2>

<pre><code>from balexyz import BotApiError

try:
    await bot.send_message("bad", "x")
except BotApiError as exc:
    print(exc.code, exc.description, exc.method)   # 400 … "sendMessage"</code></pre>

<h2 id="verify">What is verified here</h2>

<div class="note">
  <strong>Endpoint and error path are live-tested.</strong>
  <p>
    Requests reach <code>tapi.bale.ai</code> and come back with the expected
    <code>401</code> for an invalid token, which confirms the URL shape, headers
    and JSON envelope. Successful bot calls require a real token.
  </p>
</div>
"""


# ----------------------------------------------------------------------
EVENTS = """
<h1>Events &amp; dispatcher</h1>
<p class="lead">
  Two decorator styles on purpose — Telethon's
  <code>@client.on_event(NewMessage)</code> and Pyrogram's
  <code>@client.on_message(filters.command("start"))</code>. Handlers may be sync
  or async.
</p>

<h2 id="decorators">The three decorators</h2>

<div class="api">
  <div class="api-head"><span class="name">on_message</span>(filter=None)</div>
  <div class="api-body"><p>Register a handler for <code>NewMessage</code>. The callback receives a <code>Message</code>.</p></div>
</div>

<div class="api">
  <div class="api-head"><span class="kw">async</span> <span class="name">on_event</span>(*event_classes)</div>
  <div class="api-body"><p>Register a handler for one or more event classes, such as <code>Reaction</code> or <code>ChatAction</code>.</p></div>
</div>

<div class="api">
  <div class="api-head"><span class="name">on_update</span>(handler)</div>
  <div class="api-body"><p>Raw <code>ws_update</code> frames as dicts — no decoding, maximum fidelity.</p></div>
</div>

<pre><code>from balexyz import Client, NewMessage, filters

client = Client("256049633:eyJ…")


@client.on_message()
async def everything(message):
    print(message.text)


@client.on_message(filters.command("start"))
async def start(message):
    await message.reply("hello!")


@client.on_message(filters.command("ping"))
async def ping(message):
    await message.reply("pong")


@client.on_message(filters.regex(r"^order #(\\d+)$"))
async def order(message):
    print("order id:", message.matches[1])


@client.on_update
def raw(update: dict):
    print("raw frame", update.get("update"))


await client.run_forever()</code></pre>

<h2 id="filters">Filters</h2>

<div class="table-wrap">
<table>
<thead><tr><th>Filter</th><th>Matches</th></tr></thead>
<tbody>
<tr><td><code>filters.command("start")</code></td><td><code>/start</code> and <code>/start@bot</code></td></tr>
<tr><td><code>filters.regex(pattern)</code></td><td>Regex on <code>message.text</code>; groups in <code>message.matches</code></td></tr>
<tr><td><code>filters.text</code></td><td>Has non-empty text</td></tr>
<tr><td><code>filters.private</code> / <code>group</code> / <code>channel</code></td><td>Chat type</td></tr>
<tr><td><code>filters.incoming</code> / <code>outgoing</code></td><td>Direction</td></tr>
<tr><td><code>filters.photo</code> / <code>document</code> / <code>voice</code> …</td><td>Media type</td></tr>
<tr><td><code>filters.chat(id)</code> / <code>from_user(id)</code></td><td>Scoping</td></tr>
<tr><td><code>filters.all</code></td><td>Everything (default)</td></tr>
<tr><td><code>f1 &amp; f2</code>, <code>f1 | f2</code>, <code>~f1</code></td><td>And, or, not</td></tr>
</tbody>
</table>
</div>

<pre><code>from balexyz import filters

@client.on_message(filters.private &amp; filters.text)
async def dm(message): ...

@client.on_message(filters.chat("987654321|2") &amp; filters.command("deploy"))
async def deploy(message): ...

@client.on_message(filters.photo | filters.video,)
async def media(message): ...

@client.on_message(~filters.outgoing)
async def only_incoming(message): ...</code></pre>

<h2 id="event-types">Event types</h2>

<div class="table-wrap">
<table>
<thead><tr><th>Class</th><th>Fires when</th><th>Useful members</th></tr></thead>
<tbody>
<tr><td><code>NewMessage</code></td><td>A message arrives or is sent</td><td><code>text</code>, <code>reply()</code>, <code>delete()</code>, <code>react()</code>, <code>get_fsm_context()</code></td></tr>
<tr><td><code>MessageEdited</code></td><td>Content changes</td><td><code>message</code></td></tr>
<tr><td><code>MessageSent</code></td><td>Delivery confirmation for your own send</td><td><code>raw</code></td></tr>
<tr><td><code>MessageDeleted</code></td><td>A message is removed</td><td><code>raw</code></td></tr>
<tr><td><code>MessageRead</code></td><td>Read receipts</td><td><code>is_inbox</code></td></tr>
<tr><td><code>Reaction</code></td><td>Someone reacts</td><td><code>raw</code></td></tr>
<tr><td><code>ChatAction</code></td><td>Join / leave / kick / title change</td><td><code>user_joined()</code>, <code>user_left()</code>, <code>user_kicked()</code>, <code>reply()</code></td></tr>
<tr><td><code>CallbackQuery</code></td><td>Inline button pressed</td><td><code>data_str</code>, <code>answer()</code>, <code>edit()</code></td></tr>
<tr><td><code>UserTyping</code></td><td>Typing state</td><td><code>is_typing</code></td></tr>
<tr><td><code>UserUpdate</code></td><td>Online / offline / profile change</td><td><code>is_online</code>, <code>is_offline</code></td></tr>
<tr><td><code>JoinRequest</code></td><td>Someone asks to join a group</td><td><code>approve()</code>, <code>decline()</code></td></tr>
<tr><td><code>Raw</code></td><td>Anything the library does not model yet</td><td><code>kind</code>, <code>data</code></td></tr>
</tbody>
</table>
</div>

<pre><code>from balexyz.events import CallbackQuery, ChatAction

@client.on_event(CallbackQuery)
async def button(event):
    if event.data_str == "confirm":
        await event.answer("done")
        await event.edit("confirmed ✅")

@client.on_event(ChatAction)
async def membership(event):
    if event.user_joined():
        await event.reply("welcome!")</code></pre>

<h2 id="pulling">Pulling instead of pushing</h2>

<p>Useful when you want a manual loop:</p>

<pre><code># raw frames
frame = await client.next_update(timeout=10)

async for frame in client.iter_updates():
    print(frame)

# typed events
event = await client.next_event(timeout=10)
async for event in client.iter_events():
    print(type(event).__name__)</code></pre>

<h2 id="lifecycle">Running</h2>

<pre><code># await a single coroutine after connecting
async def work(client):
    await client.send_message("me", "started")

await client.run(work)

# or block like Telethon
client.run_forever()</code></pre>

<div class="warn">
  <strong>Handler errors are isolated.</strong>
  <p>
    If a handler raises, the exception is logged through
    <code>logging.getLogger("balexyz.client")</code> and handed to the
    <code>Dispatcher</code>'s error handlers, which are called as
    <code>(error, client)</code>. With no error handler registered the exception
    propagates out of the update task. Add one to alert on it:
  </p>
  <pre><code>client.dispatcher.add_error_handler(lambda error, client: print("failed:", error))</code></pre>
</div>
"""


# ----------------------------------------------------------------------
FSM = """
<h1>FSM &amp; state machines</h1>
<p class="lead">
  A small, dependency-free finite-state machine for multi-step conversations —
  wizards, onboarding, forms.
</p>

<h2 id="concepts">Three pieces</h2>

<div class="table-wrap">
<table>
<thead><tr><th>Piece</th><th>Role</th></tr></thead>
<tbody>
<tr><td><code>StatesGroup</code></td><td>Declares the states as class attributes</td></tr>
<tr><td><code>State</code></td><td>One named state inside a group</td></tr>
<tr><td><code>FSMContext</code></td><td>Per-user state + free-form data, backed by a storage</td></tr>
</tbody>
</table>
</div>

<pre><code>from balexyz.fsm import State, StatesGroup


class Order(StatesGroup):
    waiting_item = State()
    waiting_address = State()
    confirm = State()</code></pre>

<h2 id="flow">A complete wizard</h2>

<pre><code>from balexyz import Client, filters
from balexyz.fsm import State, StatesGroup

client = Client("256049633:eyJ…")


class Order(StatesGroup):
    item = State()
    address = State()


@client.on_message(filters.command("order"))
async def begin(message):
    ctx = message.get_fsm_context()
    await ctx.set_state(Order.item)
    await message.reply("Which item?")


@client.on_message(filters.text)
async def step(message):
    ctx = message.get_fsm_context()
    state = await ctx.get_state()

    if state == Order.item.state:
        await ctx.update_data(item=message.text)
        await ctx.set_state(Order.address)
        await message.reply("Shipping address?")

    elif state == Order.address.state:
        await ctx.update_data(address=message.text)
        data = await ctx.get_data()
        await ctx.finish()
        await message.reply(f"Ordered {data['item']} to {data['address']}")</code></pre>

<h2 id="context">Context methods</h2>

<div class="api">
  <div class="api-head"><span class="name">FSMContext</span> — set_state, get_state, set_data, get_data, update_data, clear</div>
  <div class="api-body">
    <dl>
      <dt>set_state(state)</dt><dd>Store a state (pass <code>None</code> to reset)</dd>
      <dt>get_state()</dt><dd>The current state string, or <code>None</code></dd>
      <dt>set_data(**kw)</dt><dd>Replace the whole data blob</dd>
      <dt>get_data()</dt><dd>Read the blob as a dict</dd>
      <dt>update_data(**kw)</dt><dd>Merge keys into the blob</dd>
      <dt>clear()</dt><dd>Reset both state and data</dd>
    </dl>
  </div>
</div>

<h2 id="storage">Storage</h2>

<p>Defaults to <code>MemoryStorage</code>, which is lost on restart. For anything real, bring your own:</p>

<pre><code>from balexyz.fsm import MemoryStorage

storage = MemoryStorage()

class RedisStorage:
    async def get_state(self, key): ...
    async def set_state(self, key, state): ...
    async def get_data(self, key): ...
    async def set_data(self, key, data): ...
    async def finish(self, key): ...</code></pre>

<div class="note">
  <strong>Memory storage is fine for one process.</strong>
  <p>
    If you run several workers, each will have its own view of the
    conversation. Implement the five-method storage interface above against
    Redis or Postgres before you scale out.
  </p>
</div>

<h2 id="caveat">Two things to watch</h2>

<ul>
  <li><strong>Filter overlap.</strong> A catch-all <code>filters.text</code> handler will also see <code>/order</code>. Guard with <code>if state is None: return</code> at the top of your step handler.</li>
  <li><strong>Groups are per user.</strong> The context key is derived from sender id, so a group chat with ten people keeps ten independent conversations.</li>
</ul>
"""


# ----------------------------------------------------------------------
RAW_RPC = """
<h1>Raw RPC escape hatch</h1>
<p class="lead">
  <strong>83</strong> methods have convenience wrappers. The other
  <strong>600</strong> are reachable through one function that still gives you
  typed encoding and a parsed response.
</p>

<h2 id="call">The one function you need</h2>

<div class="api">
  <div class="api-head"><span class="kw">async</span> <span class="name">call</span>(service, method, payload=None) → protobuf message</div>
  <div class="api-body">
    <p>
      Looks up the request type, fills it from your dict, sends it over the
      multiplexed WebSocket, then parses the response into the response type.
    </p>
    <pre><code>result = await client.call(
    "bale.poll.v1.Poll",
    "GetPollResults",
    {"pollId": 123},
)

print(result.describe())
print(dynamic.to_dict(result))</code></pre>
  </div>
</div>

<h2 id="discover">Finding the method you need</h2>

<pre><code># every pair, 683 of them
for pair in client.methods()[:5]:
    print(pair)

# substring search
print(client.find("poll"))
print(client.find("story"))

# the full signature
print(client.describe("bale.poll.v1.Poll", "CreatePoll"))</code></pre>

<p>Or from the shell, without Python:</p>

<pre><code>bale-xyz search poll
bale-xyz methods -s bale.poll.v1.Poll
bale-xyz describe bale.story.v1.Story CreateStory</code></pre>

<h2 id="api-object">Typed proxies</h2>

<p><code>client.api</code> is a helper that returns a service proxy for a dotted name, so you get attribute access and editor completion instead of string pairs:</p>

<pre><code>polls = client.api("bale.poll.v1.Poll")

print(polls.GetPollResults)                 # the proxy is introspectable
result = await polls.GetPollResults({"pollId": 123})</code></pre>

<p>The proxy resolves names case-insensitively, so <code>getpollresults</code> also works. Snake_case is <em>not</em> translated — use the exact CamelCase spelling for clarity:</p>

<pre><code>await client.api("bale.users.v1.Users").GetMe({})</code></pre>

<h2 id="invoke">Raw dicts instead of messages</h2>

<pre><code>data = await client.invoke("bale.users.v1.Users", "GetMe", {})
print(data["users"][0]["id"])      # plain snake_case dict</code></pre>

<h2 id="streaming">Streaming</h2>

<pre><code>async for chunk in client.rpc_stream("bale.messaging.v2.Messaging", "SomeStreaming", {}):
    print(chunk)</code></pre>

<h2 id="encoding">Manual encoding</h2>

<p>
  Sometimes you want the bytes without a connection — for tests, for
  comparison against a capture, or to build a fixture:
</p>

<pre><code>from balexyz import dynamic

raw = dynamic.encode("bale.meet.v1.Meet", "GenerateCallLink", {"isPublic": True})
print(raw.hex())          # 0801

back = dynamic.decode("bale.meet.v1.Meet", "GenerateCallLink", bytes.fromhex("0801"))
print(dynamic.to_dict(back))   # {"is_public": True}</code></pre>

<div class="table-wrap">
<table>
<thead><tr><th>Helper</th><th>Purpose</th></tr></thead>
<tbody>
<tr><td><code>dynamic.encode(service, method, dict)</code></td><td>Request message → bytes</td></tr>
<tr><td><code>dynamic.decode(service, method, bytes)</code></td><td>Bytes → request message</td></tr>
<tr><td><code>dynamic.request_type(service, method)</code></td><td>The generated message class</td></tr>
<tr><td><code>dynamic.response_type(service, method)</code></td><td>Same for the response</td></tr>
<tr><td><code>dynamic.describe(service, method)</code></td><td>Human-readable signature</td></tr>
<tr><td><code>dynamic.to_dict(message)</code></td><td>Message → snake_case dict</td></tr>
<tr><td><code>dynamic.named_type("request.Metadata")</code></td><td>Envelope types by name</td></tr>
</tbody>
</table>
</div>

<h2 id="errors">Handling RPC errors</h2>

<pre><code>from balexyz import RpcError, FloodWait

try:
    await client.call("bale.groups.v1.Groups", "GetGroup", {"groupId": 1})
except FloodWait as exc:
    await asyncio.sleep(exc.seconds)
except RpcError as exc:
    print(exc.code, exc.message, exc.reason)</code></pre>

<h2 id="credentials">Server-fetched values</h2>

<p>
  Some payloads need an <code>access_hash</code> or <code>fileId</code> that only
  the server knows. Fetch the entity first, then reuse its fields:
</p>

<pre><code>chat = await client.get_group_info("987654321|2")
peer = {"id": chat["group"]["id"], "type": 2,
        "accessHash": chat["group"].get("accessHash", 0)}</code></pre>
"""


PAGES_B = [CHATS, CONFERENCES, BOTS, EVENTS, FSM, RAW_RPC]
