"""Page bodies, part C: API reference, protocol internals, limitations."""

from __future__ import annotations

from build_docs import Page

# ----------------------------------------------------------------------
API_CLIENT = """
<h1>Client reference</h1>
<p class="lead">
  One class, 84 public members. Grouped by job so you can find things without
  scrolling a 1,300-line file.
</p>

<h2 id="constructor">Constructor</h2>

<div class="api">
  <div class="api-head"><span class="name">Client</span>(credential=None, *, timeout=30.0, session_dir="sessions", session_name=None, device_title="bale xyz", websocket_uri="wss://next-ws.bale.ai/ws/", origin="https://web.bale.ai", auto_connect=False, bot_token=None, bot_api_url="https://tapi.bale.ai", phone_prompt=None, code_prompt=None, password_prompt=None, name_prompt=None)</div>
  <div class="api-body">
    <dl>
      <dt>credential</dt><dd>Session string (<code>id:jwt</code>), phone number, or bot token — detected automatically</dd>
      <dt>timeout</dt><dd>Seconds, applied to RPCs, the socket and HTTP</dd>
      <dt>session_dir</dt><dd>Where to persist sessions; <code>""</code> disables persistence</dd>
      <dt>session_name</dt><dd>Filename inside <code>session_dir</code></dd>
      <dt>device_title</dt><dd>Shown in Bale's active-sessions list</dd>
      <dt>websocket_uri</dt><dd>Override the RPC endpoint</dd>
      <dt>origin</dt><dd><code>Origin</code> header sent with the handshake</dd>
      <dt>auto_connect</dt><dd>Connect on construction (blocks; prefer <code>await start()</code>)</dd>
      <dt>bot_token</dt><dd>Explicit bot mode, ignoring <code>credential</code></dd>
      <dt>bot_api_url</dt><dd>Bot API base URL</dd>
      <dt>phone_prompt / code_prompt / password_prompt / name_prompt</dt><dd>Sync or async callables that supply interactive auth values</dd>
    </dl>
  </div>
</div>

<pre><code>client = Client(
    "256049633:eyJ…",
    timeout=45,
    session_dir="",          # ephemeral
    device_title="my bot runner",
)</code></pre>

<h2 id="lifecycle">Lifecycle</h2>

<div class="table-wrap">
<table>
<thead><tr><th>Member</th><th>Async</th><th>Purpose</th></tr></thead>
<tbody>
<tr><td><code>start()</code></td><td>✔</td><td>Authenticate if needed, open the socket, load <code>me</code>. Returns <code>self</code>.</td></tr>
<tr><td><code>connect()</code></td><td>✔</td><td>Same but returns <code>None</code></td></tr>
<tr><td><code>close()</code></td><td>✔</td><td>Close the socket, gRPC client and Bot API session. Idempotent.</td></tr>
<tr><td><code>__aenter__ / __aexit__</code></td><td>✔</td><td>Enables <code>async with Client(...)</code></td></tr>
<tr><td><code>run(task=None)</code></td><td>✔</td><td>Connect, optionally await one coroutine, then block</td></tr>
<tr><td><code>run_forever()</code></td><td>—</td><td>Blocking entry point (creates its own loop)</td></tr>
<tr><td><code>connected</code></td><td>—</td><td><code>bool</code></td></tr>
</tbody>
</table>
</div>

<h2 id="state">State</h2>

<div class="table-wrap">
<table>
<thead><tr><th>Attribute</th><th>Type</th></tr></thead>
<tbody>
<tr><td><code>user_id</code></td><td><code>int | None</code></td></tr>
<tr><td><code>me</code></td><td><code>dict</code> — the <code>GetMe</code> response</td></tr>
<tr><td><code>is_user</code> / <code>is_bot</code></td><td><code>bool</code></td></tr>
<tr><td><code>session</code></td><td><code>Session | None</code></td></tr>
<tr><td><code>bot</code></td><td><code>BotApi | None</code></td></tr>
<tr><td><code>dispatcher</code></td><td><code>Dispatcher</code></td></tr>
<tr><td><code>rpc</code></td><td><code>RpcClient</code> (after connect)</td></tr>
</tbody>
</table>
</div>

<pre><code>token = await client.export_session()      # "256049633:eyJ…"</code></pre>

<h2 id="messaging-api">Messaging</h2>

<div class="table-wrap">
<table>
<thead><tr><th>Method</th><th>Signature</th></tr></thead>
<tbody>
<tr><td><code>send_message</code></td><td>(chat_id, text, *, reply_to=None, silent=False, edit=False)</td></tr>
<tr><td><code>edit_message</code></td><td>(chat_id, message_id, text)</td></tr>
<tr><td><code>delete_messages</code></td><td>(chat_id, message_ids, *, revoke=True)</td></tr>
<tr><td><code>send_typing</code></td><td>(chat_id, action="typing")</td></tr>
<tr><td><code>get_chat</code></td><td>(chat_id) → dict</td></tr>
<tr><td><code>get_history</code></td><td>(chat_id, *, limit=50, before=None)</td></tr>
<tr><td><code>get_dialogs</code></td><td>(*, limit=100)</td></tr>
<tr><td><code>get_me</code></td><td>() → dict</td></tr>
</tbody>
</table>
</div>

<h2 id="media-api">Files &amp; media</h2>

<div class="table-wrap">
<table>
<thead><tr><th>Method</th><th>Signature</th></tr></thead>
<tbody>
<tr><td><code>upload_file</code></td><td>(path=None, *, data=None, name=None, mime_type=…, chat_id=None, kind="document", chunk_size=0, put=True)</td></tr>
<tr><td><code>send_file</code></td><td>(chat_id, path=None, *, data=None, name=None, mime_type=…, caption=None, kind="document", width=0, height=0, duration=0, reply_to=None, silent=False)</td></tr>
<tr><td><code>send_photo</code></td><td>(chat_id, photo, *, caption=None, **kwargs)</td></tr>
<tr><td><code>send_video</code></td><td>(chat_id, video, *, caption=None, **kwargs)</td></tr>
<tr><td><code>send_voice</code></td><td>(chat_id, voice, *, caption=None, **kwargs)</td></tr>
<tr><td><code>send_audio</code></td><td>(chat_id, audio, *, caption=None, **kwargs)</td></tr>
<tr><td><code>send_document</code></td><td>(chat_id, document, *, caption=None, name=None, mime_type=…)</td></tr>
<tr><td><code>download_file</code></td><td>(file_id, *, ciphertext=False) → bytes</td></tr>
<tr><td><code>get_file_url</code></td><td>(file_id, *, ciphertext=False) → str | None</td></tr>
<tr><td><code>get_upload_limits</code></td><td>() → dict</td></tr>
</tbody>
</table>
</div>

<h2 id="chats-api">Chats, groups, users</h2>

<pre><code>create_group(title, members=())
get_group_info(chat_id)
add_group_member(chat_id, user)
remove_group_member(chat_id, user)
search_users(query, *, limit=20)
search_messages(chat_id, query, *, limit=20)
resolve_username(username)</code></pre>

<h2 id="meet-api">Conferences &amp; Meet</h2>

<div class="table-wrap">
<table>
<thead><tr><th>Group</th><th>Methods</th></tr></thead>
<tbody>
<tr><td>Create</td><td><code>create_meet_link</code>, <code>create_conference</code>, <code>start_call</code>, <code>generate_call_link</code>, <code>set_call_link_title</code></td></tr>
<tr><td>Join</td><td><code>join_conference</code>, <code>join_call</code>, <code>leave_call</code>, <code>accept_call</code>, <code>receive_call</code>, <code>discard_call</code>, <code>ask_to_join_call</code>, <code>answer_join_request</code></td></tr>
<tr><td>Moderate</td><td><code>mute_participant</code>, <code>remove_from_call</code>, <code>raise_hand</code>, <code>lower_hand</code>, <code>take_call_action</code>, <code>send_call_reaction</code>, <code>update_call_layout</code>, <code>invite_to_call</code></td></tr>
<tr><td>Record / stream</td><td><code>start_call_recording</code>, <code>stop_call_recording</code>, <code>start_call_stream</code>, <code>delete_call_stream</code></td></tr>
<tr><td>Inspect</td><td><code>get_call</code>, <code>get_call_state</code>, <code>get_ongoing_calls</code>, <code>get_call_logs</code>, <code>delete_call_logs</code>, <code>get_call_link_details</code>, <code>submit_call_feedback</code>, <code>send_call_fanoos_event</code></td></tr>
</tbody>
</table>
</div>

<p><a href="conferences.html">Full guide with examples →</a></p>

<h2 id="events-api">Events</h2>

<pre><code>on_message(filter=None)          # decorator → Message
on_event(*event_classes)         # decorator
on_update(handler)               # raw dict frames

await next_update(timeout=None)
client.iter_updates()            # async generator
await next_event(timeout=None)
client.iter_events()             # async generator</code></pre>

<h2 id="rpc-api">RPC layer</h2>

<pre><code>await call(service, method, payload=None)     # → protobuf message
await invoke(service, method, payload=None)   # → snake_case dict
client.api(service)                           # → attribute proxy
client.rpc_stream(service, method, payload)   # async generator
await bot_call(method, **params)              # Bot API passthrough

methods()                                     # list[str] of 683 pairs
find(term)                                    # list[str] matches
describe(service, method)                     # str signature</code></pre>

<h2 id="full-list">Everything, alphabetically</h2>

<p><code>accept_call</code>, <code>add_group_member</code>, <code>answer_join_request</code>, <code>api</code>, <code>ask_to_join_call</code>, <code>bot</code>, <code>bot_call</code>, <code>call</code>, <code>close</code>, <code>connect</code>, <code>connected</code>, <code>create_conference</code>, <code>create_group</code>, <code>create_meet_link</code>, <code>delete_call_logs</code>, <code>delete_call_stream</code>, <code>delete_messages</code>, <code>describe</code>, <code>discard_call</code>, <code>download_file</code>, <code>export_session</code>, <code>find</code>, <code>generate_call_link</code>, <code>get_call</code>, <code>get_call_link_details</code>, <code>get_call_logs</code>, <code>get_call_state</code>, <code>get_chat</code>, <code>get_dialogs</code>, <code>get_file_url</code>, <code>get_group_info</code>, <code>get_history</code>, <code>get_me</code>, <code>get_ongoing_calls</code>, <code>get_upload_limits</code>, <code>invite_to_call</code>, <code>invoke</code>, <code>is_bot</code>, <code>is_user</code>, <code>iter_events</code>, <code>iter_updates</code>, <code>join_call</code>, <code>join_conference</code>, <code>leave_call</code>, <code>lower_hand</code>, <code>methods</code>, <code>mute_participant</code>, <code>next_event</code>, <code>next_update</code>, <code>on_event</code>, <code>on_message</code>, <code>on_update</code>, <code>raise_hand</code>, <code>receive_call</code>, <code>remove_from_call</code>, <code>remove_group_member</code>, <code>resolve_username</code>, <code>rpc_stream</code>, <code>run</code>, <code>run_forever</code>, <code>search_messages</code>, <code>search_users</code>, <code>send_audio</code>, <code>send_call_fanoos_event</code>, <code>send_call_reaction</code>, <code>send_document</code>, <code>send_file</code>, <code>send_message</code>, <code>send_photo</code>, <code>send_typing</code>, <code>send_video</code>, <code>send_voice</code>, <code>session</code>, <code>set_call_link_title</code>, <code>start</code>, <code>start_call</code>, <code>start_call_recording</code>, <code>start_call_stream</code>, <code>stop_call_recording</code>, <code>submit_call_feedback</code>, <code>take_call_action</code>, <code>update_call_layout</code>, <code>upload_file</code>.
"""


# ----------------------------------------------------------------------
API_TYPES = """
<h1>Types &amp; models</h1>
<p class="lead">
  Thin, readable wrappers over the decoded protocol dicts. Each one keeps the raw
  payload in <code>.raw</code>, so nothing is ever lost.
</p>

<h2 id="message">Message</h2>

<p>57 public members. The ones you will actually use:</p>

<div class="table-wrap">
<table>
<thead><tr><th>Member</th><th>Returns</th></tr></thead>
<tbody>
<tr><td><code>id</code> / <code>message_id</code></td><td>Message id</td></tr>
<tr><td><code>text</code></td><td>Plain text or <code>""</code></td></tr>
<tr><td><code>content</code></td><td>Structured body dict</td></tr>
<tr><td><code>chat</code> / <code>chat_id</code></td><td>Conversation</td></tr>
<tr><td><code>from_user</code> / <code>sender</code> / <code>sender_id</code></td><td>Author</td></tr>
<tr><td><code>is_outgoing</code> / <code>is_incoming</code></td><td>Direction</td></tr>
<tr><td><code>is_reply</code> / <code>reply_to_message</code></td><td>Quoting</td></tr>
<tr><td><code>photo</code>, <code>document</code>, <code>video</code>, <code>voice</code>, <code>audio</code>, <code>sticker</code>, <code>location</code>, <code>contact</code>, <code>poll</code></td><td>Typed media accessors or <code>None</code></td></tr>
<tr><td><code>media</code></td><td>Whatever media the message carries</td></tr>
<tr><td><code>buttons</code></td><td>Inline keyboard rows</td></tr>
<tr><td><code>command</code> / <code>command_args</code></td><td><code>"/start"</code>, <code>"foo bar"</code></td></tr>
<tr><td><code>matches</code></td><td>Regex groups when a pattern filter matched</td></tr>
<tr><td><code>reply_to_message_id</code></td><td>int</td></tr>
</tbody>
</table>
</div>

<pre><code>print(message.text)
print(message.is_outgoing)
print(message.command, message.command_args)
print(message.photo.width if message.photo else None)</code></pre>

<h3 id="message-actions">Actions</h3>

<div class="table-wrap">
<table>
<thead><tr><th>Method</th><th>Does</th></tr></thead>
<tbody>
<tr><td><code>answer(text)</code> / <code>reply(text)</code></td><td>Reply in the same chat</td></tr>
<tr><td><code>reply_photo</code>, <code>reply_document</code>, <code>reply_voice</code>, <code>reply_video</code>, <code>reply_audio</code>, <code>reply_sticker</code></td><td>Reply with media</td></tr>
<tr><td><code>edit_text(text)</code></td><td>Edit in place</td></tr>
<tr><td><code>delete()</code></td><td>Delete for everyone</td></tr>
<tr><td><code>forward(to_peer)</code> / <code>copy(to_peer)</code></td><td>Forward with or without an attribution header</td></tr>
<tr><td><code>react(emoji)</code> / <code>remove_reaction()</code></td><td>Reactions</td></tr>
<tr><td><code>pin()</code> / <code>unpin()</code> / <code>unpin_all()</code></td><td>Pinning</td></tr>
<tr><td><code>seen()</code></td><td>Mark read</td></tr>
<tr><td><code>download(path=None)</code></td><td>Save the attached file</td></tr>
<tr><td><code>click(button)</code></td><td>Trigger an inline button</td></tr>
<tr><td><code>load_history</code>, <code>clear_chat</code>, <code>delete_chat</code></td><td>Chat-level operations</td></tr>
<tr><td><code>report(reason)</code> / <code>get_fsm_context()</code></td><td>Reporting, FSM access</td></tr>
</tbody>
</table>
</div>

<h2 id="user">User</h2>

<pre><code>user.full_name
user.first_name / user.last_name
user.phone
user.mention()          # "@username" or a display name
user.is_self
await user.send_message("hi")
await user.block()
await user.unblock()</code></pre>

<h2 id="chat">Chat</h2>

<pre><code>chat.id                  # full peer string
chat.title / chat.full_name
chat.is_private / is_group / is_channel
chat.mention()
await chat.send("hi")
await chat.send_photo(...)
await chat.send_action("typing")
await chat.load_history(limit=50)
await chat.leave()</code></pre>

<h2 id="dialog">Dialog &amp; DialogsList</h2>

<pre><code>dialogs = await client.get_dialogs()
item = dialogs.find_by_id("987654321|2")
item = dialogs.find_by_username("bale_team")
print(item.title)</code></pre>

<h2 id="media">Media</h2>

<pre><code>if message.photo:
    print(message.photo.width, message.photo.height)
    await message.photo.download("/tmp/out.jpg")</code></pre>

<h2 id="peer">Peer</h2>

<pre><code>from balexyz import Peer

peer = Peer.parse("987654321|2")
peer.kind          # "group"
peer.is_group      # True
peer.to_dict()     # {"id": 987654321, "type": 2}</code></pre>

<h2 id="keyboards">Keyboards</h2>

<pre><code>from balexyz.keyboards import InlineKeyboardMarkup, InlineKeyboardButton

keyboard = InlineKeyboardMarkup()
keyboard.add(InlineKeyboardButton("Approve", callback_data="ok"))
keyboard.add(InlineKeyboardButton("Docs", url="https://example.com"))
keyboard.row(
    InlineKeyboardButton("1", callback_data="1"),
    InlineKeyboardButton("2", callback_data="2"),
)

doc = keyboard.to_dict()</code></pre>

<h2 id="serialization">Serialisation</h2>

<p>Every model inherits from <code>Serializable</code>:</p>

<pre><code>message.to_dict()
message.as_dict()      # alias
message.to_json()
message.as_json()</code></pre>
"""


# ----------------------------------------------------------------------
API_PROTOCOL = """
<h1>Protocol index</h1>
<p class="lead">
  The heart of the library: 683 request types and 683 response types built at
  import time from a single JSON description. No <code>protoc</code>, no
  generated Python checked into the repo.
</p>

<h2 id="shape">What the index contains</h2>

<pre><code>{
  "release": "web@5.5.1+169491",
  "services": {
    "bale.meet.v1.Meet": {
      "StartGroupCall": {
        "req": "m77108_local_3a9",
        "res": "m77108_local_3aP",
        "fields": [ ... ]
      }
    }
  },
  "codecs": { ... 1960 wire definitions ... },
  "aliases": { ... },
  "scalars": { ... }
}</code></pre>

<div class="table-wrap">
<table>
<thead><tr><th>Key</th><th>Meaning</th></tr></thead>
<tbody>
<tr><td><code>release</code></td><td>Web build the description came from</td></tr>
<tr><td><code>services</code></td><td>52 services → method → request/response type ids</td></tr>
<tr><td><code>codecs</code></td><td>1,960 message definitions with field numbers and types</td></tr>
<tr><td><code>aliases</code></td><td>Alternative service names seen in different bundles</td></tr>
<tr><td><code>scalars</code></td><td>Primitive type metadata</td></tr>
</tbody>
</table>
</div>

<h2 id="builder">How a type gets built</h2>

<ol class="steps">
<li><strong>Topological sort.</strong> The module dependency graph is a DAG (proved with an SCC check — no cycles). Types are registered in dependency order.</li>
<li><strong>Register once.</strong> <code>AddSerializedFile</code> silently <em>ignores</em> a second file with the same name. Early builds stalled at depth 3 because of this; ordering fixed it.</li>
<li><strong>Resolve references.</strong> Each field points at another generated type, so nested messages are real messages, not raw bytes.</li>
</ol>

<div class="success">
  <strong>Result.</strong>
  <p>
    5,520 typed fields, 1,960 codecs, and all 683 request/response pairs built in
    about <strong>0.08 s</strong>. Only 30 fields remain as raw
    <code>bytes</code> — and those really are <code>bytes</code> in the protocol.
  </p>
</div>

<h2 id="inspect">Inspecting the index</h2>

<pre><code>from balexyz import dynamic

level = dynamic.INDEX

len(level.services)             # 52
len(level.all_methods())        # 683

level.method_names("bale.meet.v1.Meet")     # 30 names, sorted
level.search("story")                       # [(service, method), ...]
level.canonical("Meet")                     # alias resolution</code></pre>

<h2 id="types">Getting message classes</h2>

<pre><code>Request = dynamic.request_type("bale.meet.v1.Meet", "StartGroupCall")
Response = dynamic.response_type("bale.meet.v1.Meet", "StartGroupCall")

for field in Request.DESCRIPTOR.fields:
    print(field.number, field.name, field.type)

req = Request()
req.video = False
req.mode = 2
print(req.SerializeToString().hex())</code></pre>

<h2 id="describe">Signatures</h2>

<pre><code>print(dynamic.describe("bale.meet.v1.Meet", "StartGroupCall"))</code></pre>

<pre><code>bale.meet.v1.Meet.StartGroupCall(peer: message, randomId: int64, video: bool,
  mode: int32, invitees: list[message])
  -> {groupCall: message, seq: int32}</code></pre>

<h2 id="naming">The camelCase story</h2>

<div class="warn">
  <strong>Field names in the descriptor are camelCase.</strong>
  <p>
    They come from the webpack AST, so <code>groupCall</code>, not
    <code>group_call</code>. Everything crossing into Python is normalised: the
    dicts you get from <code>to_dict()</code>, <code>invoke()</code> and every
    high-level method use snake_case at <em>all</em> nesting levels. When you
    build a payload you may use either spelling — <code>_fill</code> tries both.
  </p>
</div>

<pre><code>m = dynamic.response_type("bale.meet.v1.Meet", "GenerateCallLink")()
from balexyz.dynamic import _fill
_fill(m, {"group_call": {"id": 1, "link": "x"}, "link_expiration_period": 10800})

dynamic.to_dict(m)
# {"group_call": {"id": 1, "link": "x"}, "link_expiration_period": 10800}</code></pre>

<h2 id="rebuild">Rebuilding the index</h2>

<p>When Bale ships a new web build:</p>

<pre><code>python scripts/build_protocol_index.py</code></pre>

<p>
  The script reads <code>src/balexyz/proto/protocol.json</code> (the upstream
  description) and emits <code>index.json</code> plus the compact proto modules.
  Then verify nothing regressed:
</p>

<pre><code>python -m pytest tests/ -q
bale-xyz info</code></pre>

<div class="note">
  <strong>Why pin the version at all?</strong>
  <p>
    A protocol index that silently drifts produces wrong field numbers, which
    corrupts binary payloads in ways that look like server bugs. Pinning means a
    mismatch fails loudly — as an <code>UNIMPLEMENTED</code> RPC.
  </p>
</div>
"""


# ----------------------------------------------------------------------
ENUMS = """
<h1>Enums &amp; errors</h1>
<p class="lead">The small vocabulary of the library — and how failures surface.</p>

<h2 id="callmode">CallMode</h2>

<div class="table-wrap">
<table>
<thead><tr><th>Name</th><th>Value</th><th>Meaning</th></tr></thead>
<tbody>
<tr><td><code>CallMode.GROUP</code></td><td>2</td><td>Conference bound to a chat</td></tr>
<tr><td><code>CallMode.MULTI_PEER</code></td><td>3</td><td>Link-based room</td></tr>
<tr><td><code>CallMode.LIVE</code></td><td>4</td><td>Broadcast</td></tr>
</tbody>
</table>
</div>

<h2 id="recordquality">CallRecordQuality</h2>

<p>Accepted by <code>start_call_recording(quality=…)</code> as a name or raw int.</p>

<h2 id="chattype">ChatType</h2>

<div class="table-wrap">
<table>
<thead><tr><th>Name</th><th>Value</th><th>Helpers</th></tr></thead>
<tbody>
<tr><td><code>ChatType.USER</code></td><td>1</td><td><code>is_private</code></td></tr>
<tr><td><code>ChatType.GROUP</code></td><td>2</td><td><code>is_group</code></td></tr>
<tr><td><code>ChatType.CHANNEL</code></td><td>3</td><td><code>is_channel</code></td></tr>
<tr><td><code>ChatType.BOT</code></td><td>4</td><td>—</td></tr>
<tr><td><code>ChatType.SUPERGROUP</code></td><td>5</td><td><code>is_group</code></td></tr>
<tr><td><code>ChatType.THREAD</code></td><td>6</td><td>—</td></tr>
</tbody>
</table>
</div>

<h2 id="chataction">ChatAction</h2>

<p>Typing-style indicators: <code>typing</code>, <code>uploading_photo</code>, <code>recording_video</code>, and friends.</p>

<h2 id="errors">Exception hierarchy</h2>

<pre><code>BaleError                     # base for everything
├── ClientStateError          # used before connecting, or no session
├── SessionError              # session string / cookie extraction failed
├── TransportError            # socket or HTTP layer failed
└── RpcError                  # server said no
    ├── AuthError             # login rejected
    └── FloodWait             # rate limited (has .seconds)

BotApiError                   # separate: tapi.bale.ai returned ok=false</code></pre>

<div class="table-wrap">
<table>
<thead><tr><th>Exception</th><th>Attributes</th><th>Typical cause</th></tr></thead>
<tbody>
<tr><td><code>RpcError</code></td><td><code>code</code>, <code>message</code>, <code>reason</code>, <code>details</code></td><td>Any application-level failure</td></tr>
<tr><td><code>AuthError</code></td><td>same, plus the auth step</td><td>Wrong code, expired session, no JWT in the response</td></tr>
<tr><td><code>FloodWait</code></td><td><code>seconds</code></td><td>Too many requests — sleep and retry</td></tr>
<tr><td><code>BotApiError</code></td><td><code>code</code>, <code>description</code>, <code>method</code></td><td>Bot API <code>ok: false</code></td></tr>
<tr><td><code>ClientStateError</code></td><td>—</td><td>Calling RPC before <code>start()</code></td></tr>
</tbody>
</table>
</div>

<h2 id="catching">Catching correctly</h2>

<pre><code>from balexyz import BaleError, FloodWait, RpcError

try:
    await client.send_message("987654321|1", "hi")
except FloodWait as exc:
    await asyncio.sleep(exc.seconds)
    await client.send_message("987654321|1", "hi")
except RpcError as exc:
    log.warning("rpc failed: code=%s reason=%s", exc.code, exc.reason)
except BaleError:
    log.exception("transport or state problem")</code></pre>

<div class="tip">
  <strong>Order matters.</strong>
  <p>
    <code>FloodWait</code> and <code>AuthError</code> both subclass
    <code>RpcError</code>, so catch the specific ones first. Catching
    <code>BaleError</code> alone will also swallow programming mistakes like
    using a closed client.
  </p>
</div>
"""


# ----------------------------------------------------------------------
CLI = """
<h1>Command line</h1>
<p class="lead">
  A read-only explorer for the protocol that ships with the package. No
  credentials, no network.
</p>

<h2 id="commands">Commands</h2>

<div class="table-wrap">
<table>
<thead><tr><th>Command</th><th>Output</th></tr></thead>
<tbody>
<tr><td><code>bale-xyz info</code></td><td>Version, service and method counts, index release</td></tr>
<tr><td><code>bale-xyz services</code></td><td>Every service with its method count, descending</td></tr>
<tr><td><code>bale-xyz services --json</code></td><td>The same as JSON</td></tr>
<tr><td><code>bale-xyz methods</code></td><td>All 683 <code>service.method</code> pairs</td></tr>
<tr><td><code>bale-xyz methods -s SERVICE</code></td><td>One service only</td></tr>
<tr><td><code>bale-xyz search TERM…</code></td><td>Substring match over service and method names</td></tr>
<tr><td><code>bale-xyz describe SERVICE METHOD</code></td><td>Request/response signature</td></tr>
<tr><td><code>bale-xyz version</code></td><td>Just the version string</td></tr>
</tbody>
</table>
</div>

<h2 id="examples">Examples</h2>

<pre><code>$ bale-xyz info
bale-xyz 1.0.0
  services        : 52
  RPC methods     : 683
  wire codecs     : 1960
  index release   : web@5.5.1+169491</code></pre>

<pre><code>$ bale-xyz services | head -5
 123  bale.advertisement.v1.Advertisement
  50  bale.groups.v1.Groups
  43  bale.messaging.v2.Messaging
  36  bale.users.v1.Users
  30  bale.kifpool.v1.Kifpool</code></pre>

<pre><code>$ bale-xyz methods -s bale.meet.v1.Meet
bale.meet.v1.Meet (30 methods)
  AcceptCall
  AnswerCallJoinRequest
  AskToJoinCall
  ...</code></pre>

<pre><code>$ bale-xyz describe bale.meet.v1.Meet StartGroupCall
bale.meet.v1.Meet.StartGroupCall(peer: message, randomId: int64, video: bool,
  mode: int32, invitees: list[message])
  -> {groupCall: message, seq: int32}</code></pre>

<pre><code>$ bale-xyz search upload
ai.bale.server.Files.GetNasimFileUploadResume
ai.bale.server.Files.GetNasimFileUploadUrl
ai.bale.server.Files.GetUploadLimits</code></pre>

<h2 id="python-m">Without the entry point</h2>

<p>The same thing works as a module, if the script directory is not on <code>PATH</code>:</p>

<pre><code>python -m balexyz info
python -m balexyz search story</code></pre>
"""


# ----------------------------------------------------------------------
PROTOCOL = """
<h1>Wire protocol</h1>
<p class="lead">
  What actually goes over the socket. This is the page to read if you are
  debugging a frame, or writing a client in another language.
</p>

<h2 id="topology">Topology</h2>

<pre><code>RPC (protobuf over WebSocket)          Media (WebRTC)
wss://next-ws.bale.ai/ws/              wss://meet-&lt;node&gt;.ble.ir/rtc/v1
        │                                       │
        ├── handshake: access_token + headers   ├── access_token (LiveKit JWT)
        ├── request{index, service, method}     ├── join_request (SDP blob)
        └── response/update{index}              └── ICE, opus 48 kHz</code></pre>

<p>Two independent connections. The RPC socket manages membership and state; the RTC socket carries audio.</p>

<h2 id="handshake">WebSocket handshake</h2>

<pre><code>GET /ws/ HTTP/1.1
Host: next-ws.bale.ai
Origin: https://web.bale.ai
Upgrade: websocket
Sec-WebSocket-Key: …
Sec-WebSocket-Protocol: next-ws
access-token: &lt;jwt&gt;</code></pre>

<p>The token is the same JWT used for gRPC-web. A rejected token closes with code <code>4401</code> — that is the fastest way to tell "bad session" from "server down".</p>

<h2 id="envelope">Envelope</h2>

<p>Every frame is a <code>request.Request</code> or a <code>response.Response</code> oneof:</p>

<pre><code>message Request {
  oneof body {
    WsRequest  ws_request;
    WsResponse ws_response;
    WsUpdate   ws_update;
    …
  }
}

message WsRequest {
  int32  index       = 1;   // client-chosen, strictly increasing
  string service_name= 2;
  string method      = 3;
  bytes  payload     = 4;   // the actual protobuf message
  Metadata metadata  = 5;
}</code></pre>

<div class="table-wrap">
<table>
<thead><tr><th>Field</th><th>Rule</th></tr></thead>
<tbody>
<tr><td><code>index</code></td><td>Starts at 1 and increases. Responses echo it back, which is how one socket serves concurrent calls.</td></tr>
<tr><td><code>service_name</code></td><td>Fully qualified, e.g. <code>bale.meet.v1.Meet</code></td></tr>
<tr><td><code>payload</code></td><td>Opaque bytes to the envelope; the real message once decoded</td></tr>
<tr><td><code>metadata</code></td><td>12 <code>key_values</code>, all <code>string_value</code> — see below</td></tr>
</tbody>
</table>
</div>

<h2 id="metadata">Metadata — verified field by field</h2>

<div class="danger">
  <strong>Two mistakes here break the connection.</strong>
  <p>
    <code>browser_version</code> is a <em>string</em>
    (<code>"158.0.0.0"</code>), not a <code>fixed64</code>. And the six
    <code>mt_*</code> keys plus <code>language</code> are required by the current
    build. Earlier versions of this library sent an integer version and omitted
    those keys; the handshake still opened but the server behaved differently.
  </p>
</div>

<div class="table-wrap">
<table>
<thead><tr><th>#</th><th>Key</th><th>Captured value</th></tr></thead>
<tbody>
<tr><td>1</td><td><code>app_version</code></td><td><code>"189009"</code></td></tr>
<tr><td>2</td><td><code>browser_type</code></td><td><code>"1"</code></td></tr>
<tr><td>3</td><td><code>browser_version</code></td><td><code>"158.0.0.0"</code> ← string</td></tr>
<tr><td>4</td><td><code>os_type</code></td><td><code>"3"</code></td></tr>
<tr><td>5</td><td><code>session_id</code></td><td>epoch milliseconds</td></tr>
<tr><td>6</td><td><code>language</code></td><td><code>"fa"</code></td></tr>
<tr><td>7–12</td><td><code>mt_*</code></td><td>device/browser markers</td></tr>
</tbody>
</table>
</div>

<p>Key order is preserved. <code>tests/test_meet_capture.py</code> asserts equality against the captured bytes.</p>

<h2 id="framing">A real frame</h2>

<p>Creating a meeting link with <code>{"isPublic": true}</code>:</p>

<pre><code>index        = 22
service_name = "bale.meet.v1.Meet"
method       = "GenerateCallLink"
payload      = 08 01            ← field 1 (bool) = true</code></pre>

<pre><code># Reproduce it exactly
dynamic.encode("bale.meet.v1.Meet", "GenerateCallLink", {"isPublic": True}).hex()
# '0801'</code></pre>

<h2 id="join-call">The join sequence, from the capture</h2>

<ol class="steps">
<li><strong><code>JoinGroupCall</code></strong> — <code>{callId, name:{text}}</code> → <code>{groupCall:{id, room, token}, states:[]}</code></li>
<li><strong><code>GetWssURL</code></strong> — <code>{callId}</code> → <code>{url:"wss://meet-gwbm5.ble.ir"}</code></li>
<li><strong>WebRTC connect</strong> — LiveKit JWT claims:</li>
</ol>

<pre><code>{
  "sub": "256049633",
  "name": "xyz",
  "iss": "APIVLFKgSeHLgRb",
  "metadata": "{\\"user_id\\":256049633,\\"name\\":\\"xyz\\"}",
  "video": {
    "room": "375ddee9-ee36-4b0b-b313-1abbb71bc48c",
    "roomJoin": true,
    "canPublish": true,
    "canSubscribe": true
  }
}</code></pre>

<h2 id="int64">int64 and the nineteen-digit id</h2>

<div class="warn">
  <strong>Call ids are signed 64-bit integers.</strong>
  <p>
    <code>3989589941225409291</code> fits in int64 but not in int32 or in a JS
    number without care. On the wire it is a varint. <code>GenerateCallLink</code>
    takes it as a bare field; <code>SetLinkTitle</code> wraps it as
    <code>{value: …}</code>. Both are handled, and both are tested.
  </p>
</div>

<h2 id="grpc">gRPC-web</h2>

<p>Used before the socket is open: <code>StartPhoneAuth</code>, <code>ValidateCode</code>, uploads. Request framing is standard gRPC-web — a 5-byte prefix (compression flag + 4-byte big-endian length) then the message.</p>

<pre><code>Content-Type: application/grpc-web+proto
x-grpc-web: 1
x-user-agent: grpc-web-javascript/0.1</code></pre>

<p>The response is a length-prefixed body followed by a trailers frame carrying <code>grpc-status</code>.</p>
"""


# ----------------------------------------------------------------------
HAR = """
<h1>HAR verification</h1>
<p class="lead">
  How the conference payloads were proved correct — and how you can re-run the
  proof yourself.
</p>

<h2 id="method">Method</h2>

<p>
  A browser session was recorded to a <code>.har</code> file while creating a
  meeting and joining it. That file contains
  <strong>two WebSocket connections</strong> and
  <strong>105 binary frames</strong>, base64-encoded. Every frame was decoded
  with the library's own envelope schema, then each request was re-encoded from a
  Python dict and compared byte-for-byte.
</p>

<pre><code>200 HTTP requests
105 WebSocket frames
 31 unique RPC calls</code></pre>

<h2 id="results">Results</h2>

<div class="table-wrap">
<table>
<thead><tr><th>Method</th><th>Captured</th><th>Re-encoded</th><th>Match</th></tr></thead>
<tbody>
<tr><td><code>GenerateCallLink</code></td><td><code>0801</code></td><td><code>0801</code></td><td><span class="badge ok">identical</span></td></tr>
<tr><td><code>GetWssURL</code></td><td><code>088b96d9f19eddf7ae37</code></td><td>same</td><td><span class="badge ok">identical</span></td></tr>
<tr><td><code>JoinGroupCall</code></td><td><code>088b96d9f19eddf7ae3712050a0378797a</code></td><td>same</td><td><span class="badge ok">identical</span></td></tr>
<tr><td><code>SetLinkTitle</code></td><td><code>0a08d8b2d8b3d8b2d8b3120a088b96d9f19eddf7ae37</code></td><td>same</td><td><span class="badge ok">identical</span></td></tr>
<tr><td>Metadata (12 keys)</td><td>—</td><td>—</td><td><span class="badge ok">identical</span></td></tr>
</tbody>
</table>
</div>

<div class="note">
  <strong>Note on <code>SetLinkTitle</code>.</strong>
  <p>
    Its <code>callId</code> is wrapped as <code>{value: …}</code> while
    <code>GenerateCallLink</code>'s is bare. The captured bytes prove which is
    which — a good example of why byte comparison beats reading docs.
  </p>
</div>

<h2 id="bugs">Three real bugs the capture exposed</h2>

<h3>1. <code>browser_version</code> type</h3>
<p>
  Sent as <code>fixed64</code>, should have been <code>string</code>. Also six
  <code>mt_*</code> keys and <code>language</code> were missing entirely.
</p>

<h3>2. Mixed key casing</h3>
<p>
  <code>to_dict()</code> returned camelCase at the top level and snake_case
  deeper down. Consequence: <code>create_conference</code> looked up
  <code>call["id"]</code>, never found it, and <em>silently skipped</em> link
  generation. Fixed by normalising every level.
</p>

<h3>3. <code>startMultiPeerCall</code> is not a protocol method</h3>
<p>
  It lives in the JS bundle only. The real call is
  <code>StartGroupCall</code> with <code>mode=3</code>.
</p>

<h2 id="reproduce">Reproducing the checks</h2>

<pre><code>python -m pytest tests/test_meet_capture.py -v</code></pre>

<p>The fixture is a small JSON file with the raw hex, so the test needs no network and no HAR:</p>

<pre><code>tests/data/meet_har.json</code></pre>

<pre><code>{
  "GenerateCallLink": {
    "wire": "0801",
    "payload": {"isPublic": true},
    "response": "…",
    "expect": {"link": "https://meet.bale.ai/i/zfqw-52pog-g5o5",
               "call_id": 3989589941225409291}
  },
  "metadata_keys": ["app_version", "browser_type", …]
}</code></pre>

<h2 id="yourself">Capturing your own</h2>

<ol class="steps">
<li>Open <code>web.bale.ai</code>, open DevTools → Network, tick <em>Preserve log</em>.</li>
<li>Create a meeting, join it, leave it.</li>
<li>Right-click the request list → <em>Save all as HAR with content</em>.</li>
<li>Decode frames and compare against <code>dynamic.encode(...)</code>.</li>
</ol>

<div class="warn">
  <strong>Scrub the HAR before sharing it.</strong>
  <p>
    Captures contain your <code>access_token</code> JWT, user id, display name
    and LiveKit room token. Strip them before pasting a capture into an issue.
  </p>
</div>
"""


# ----------------------------------------------------------------------
LIMITATIONS = """
<h1>Limitations</h1>
<p class="lead">
  The honest list. Read this before relying on the library for anything that
  matters.
</p>

<h2 id="untested">Not tested with a real account</h2>

<div class="danger">
  <strong>The authenticated paths are verified by construction, not by a live session.</strong>
  <p>
    Development had no access to a logged-in account. What <em>was</em> proven:
    the WebSocket handshake reaches Bale and returns code <code>4401</code> for a
    bad token, gRPC-web returns a real <code>transactionHash</code>, and the Bot
    API returns a real <code>401</code>. What was <em>not</em> proven: a full
    login, an actual message being delivered, or two clients in a live call.
  </p>
</div>

<p>First things to run with your own credentials:</p>

<pre><code>client = Client("256049633:eyJ…")
await client.start()                        # 1. login works
print(await client.get_me())                # 2. identity
await client.send_message("me", "test")     # 3. delivery
print(await client.create_meet_link())      # 4. meetings
print(await client.get_ongoing_calls())     # 5. calls</code></pre>

<h2 id="coverage">Wrapper coverage</h2>

<div class="table-wrap">
<table>
<thead><tr><th>Layer</th><th>Count</th><th>Status</th></tr></thead>
<tbody>
<tr><td>Protocol RPCs</td><td>683</td><td><span class="badge ok">complete</span></td></tr>
<tr><td>Client-level methods</td><td>84</td><td><span class="badge info">partial</span></td></tr>
<tr><td>Meet methods</td><td>30 / 30</td><td><span class="badge ok">complete</span></td></tr>
<tr><td>Messaging</td><td>core only</td><td><span class="badge info">partial</span></td></tr>
<tr><td>Groups (50 RPCs)</td><td>4 wrapped</td><td><span class="badge info">partial</span></td></tr>
<tr><td>Stories, polls, wallet, bank, ads</td><td>0 wrapped</td><td><span class="badge">raw RPC only</span></td></tr>
</tbody>
</table>
</div>

<p>Missing wrappers are not missing capability — <code>client.call(...)</code> reaches all 683.</p>

<h2 id="index">Protocol drift</h2>

<p>
  The index is pinned to web build <code>5.5.1</code>. When Bale changes an
  endpoint, calls start failing with <code>UNIMPLEMENTED</code> or
  <code>INVALID_ARGUMENT</code>. Regenerate with
  <code>scripts/build_protocol_index.py</code>.
</p>

<h2 id="rtc">Media</h2>

<ul>
  <li><strong>Joining a room needs LiveKit.</strong> <code>join_conference</code> without <code>connect=True</code> performs metadata RPCs only.</li>
  <li><strong>No audio processing helpers.</strong> The library gives you a room object; capture, mixing and codecs are yours.</li>
  <li><strong>Video is opt-in but only lightly tested.</strong> Voice is the default for a reason.</li>
  <li><strong>Recording and streaming are RPCs, not local capture.</strong> They ask Bale's infrastructure to do the work.</li>
</ul>

<h2 id="media-uploads">Uploads</h2>

<ul>
  <li>The three-step flow is exposed, not hidden. There is no single "send file" RPC in Bale.</li>
  <li>Media dimensions are the caller's responsibility; the library substitutes <code>1</code> so the variant survives encoding, which is not the same as correct.</li>
  <li>Encrypted chats (<code>nasimEncryptedMessage</code>) are not handled — that needs the client-side key exchange.</li>
</ul>

<h2 id="browser-extract">Browser session extraction</h2>

<ul>
  <li>Chromium must be closed, or the profile copied, because the cookie database is locked.</li>
  <li>macOS Keychain-encrypted cookies are not decrypted.</li>
  <li>Firefox container tabs are treated as the default container.</li>
</ul>

<h2 id="scale">Operational notes</h2>

<div class="table-wrap">
<table>
<thead><tr><th>Area</th><th>Reality</th></tr></thead>
<tbody>
<tr><td>Update delivery</td><td>In-memory queue; if the process dies, unprocessed updates are lost</td></tr>
<tr><td>FSM storage</td><td><code>MemoryStorage</code> by default — not shared across workers</td></tr>
<tr><td>Reconnect</td><td>No automatic backoff loop; catch <code>TransportError</code> and reconnect yourself</td></tr>
<tr><td>Rate limits</td><td>Respect <code>FloodWait.seconds</code>; there is no client-side throttle</td></tr>
<tr><td>Threading</td><td>Async only. One client per event loop.</td></tr>
</tbody>
</table>
</div>

<h2 id="legal">Legal</h2>

<div class="warn">
  <strong>Unofficial client.</strong>
  <p>
    Not affiliated with or endorsed by Bale. Using it may conflict with Bale's
    terms of service, and automated accounts can be restricted. Test with an
    account you can afford to lose.
  </p>
</div>
"""


# ----------------------------------------------------------------------
CONTRIBUTING = """
<h1>Contributing</h1>
<p class="lead">Setup, conventions, and the two commands that must stay green.</p>

<h2 id="setup">Setup</h2>

<pre><code>git clone https://github.com/iliasync/bale-xyz.git
cd bale-xyz
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev,voice]"</code></pre>

<h2 id="commands">The two gates</h2>

<pre><code>python -m pytest tests/ -q      # 73 tests
bale-xyz info                   # protocol index loads</code></pre>

<h2 id="layout">Layout</h2>

<pre><code>src/balexyz/
├── dynamic.py          protocol index → protobuf classes
├── client.py           the 84-method surface
├── rpc.py              call / invoke / proxies
├── botapi.py           tapi.bale.ai
├── session.py          jwt strings + browser cookies
├── events.py           typed events
├── filters.py          filter algebra
├── fsm.py              state machines
├── helpers.py          payload builders
├── models.py           message/user/chat wrappers
├── types/              dataclass models
├── transports/         websocket.py, grpc.py
└── proto/              index.json + *_pb2.py

scripts/
├── build_protocol_index.py   regenerate from protocol.json
└── build_docs.py             this documentation site

docs/                   generated HTML (committed)
tests/                  73 tests
</code></pre>

<h2 id="conventions">Conventions</h2>

<ul>
  <li><strong>Snake_case everywhere in Python.</strong> Payload dicts may be built with either spelling, but anything returned to the caller is normalised.</li>
  <li><strong>No network in tests.</strong> Fake the transport, or use captured bytes.</li>
  <li><strong>Pin wire formats with real bytes.</strong> If you touch encoding, add a fixture from a capture — not a hand-written dict.</li>
  <li><strong>One concern per commit.</strong> Protocol regeneration goes in its own commit, so a regression is bisectable.</li>
  <li><strong>Type hints on public methods;</strong> <code>ruff</code> line length 100.</li>
</ul>

<h2 id="adding-method">Adding a wrapper</h2>

<ol class="steps">
<li>Find the RPC: <code>bale-xyz search topic</code>.</li>
<li>Read its signature: <code>bale-xyz describe SERVICE METHOD</code>.</li>
<li>Write the method on <code>Client</code>, returning <code>dynamic.to_dict(response)</code> or the response itself.</li>
<li>Test it with a stubbed <code>client.call</code> that records the payload.</li>
</ol>

<pre><code>async def my_new_thing(self, chat_id: str | int | Peer) -> dict[str, Any]:
    \"\"\"One-line summary of what the user gets.\"\"\"
    response = await self.call(
        "bale.some.v1.Service",
        "SomeMethod",
        {"peer": Peer.parse(chat_id).to_dict()},
    )
    return dynamic.to_dict(response)</code></pre>

<h2 id="docs">Rebuilding these docs</h2>

<p>Avoid pasting in formulas. Run:</p>

<pre><code>python scripts/build_docs.py</code></pre>

<p>The script scans every byte-identical HTML file it emits, so it also regenerates <code>assets/search-index.json</code>.</p>

<h2 id="prose">Writing style</h2>

<ul>
  <li>Short sentences. Concrete numbers.</li>
  <li>Say what is verified and what is not — the <a href="limitations.html">limitations page</a> exists for that reason.</li>
  <li>Every snippet should run as written, or say why it cannot.</li>
</ul>

<h2 id="license">License</h2>

<p>MIT. By contributing you agree your work is released under the same terms.</p>
"""


PAGES_C = [API_CLIENT, API_TYPES, API_PROTOCOL, ENUMS, CLI, PROTOCOL, HAR, LIMITATIONS, CONTRIBUTING]
