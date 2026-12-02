"""Everything you can do with a Bale Meet call, with zero network access.

Run:  PYTHONPATH=src python examples/meet.py

Each high-level ``Client`` method is shown next to the raw RPC it emits, so you
can see exactly what goes on the wire.
"""
import asyncio

from balexyz import Client, dynamic
from balexyz.dynamic import _fill

CALL_ID = 3989589941225409291


def reply(service: str, method: str, payload: dict):
    message = dynamic.response_type(service, method)()
    _fill(message, payload)
    return message


async def main() -> None:
    client = Client("42:eyJhbGciOiJIUzI1NiJ9.payload.sig", session_dir="")
    sent: list[tuple[str, dict]] = []

    async def fake_call(service, method, payload=None):
        sent.append((method, dict(payload or {})))
        if method == "GenerateCallLink":
            return reply(service, method, {
                "group_call": {"id": CALL_ID, "link": "https://meet.bale.ai/i/zfqw-52pog-g5o5", "mode": 3},
                "link_expiration_period": 10800,
            })
        if method == "StartGroupCall":
            return reply(service, method, {"group_call": {"id": CALL_ID, "room": "room-abc"}, "seq": 1})
        if method == "OnGoingCalls":
            return reply(service, method, {"call_logs": []})
        return dynamic.response_type(service, method)()

    client.call = fake_call  # type: ignore[method-assign]

    printed = 0

    def show(label: str, start: int | None = None) -> None:
        """Print RPCs emitted since the previous call to ``show``."""
        nonlocal printed
        begin = printed if start is None else start
        for method, payload in sent[begin:]:
            clean = {k: v for k, v in payload.items() if k != "randomId"}
            print(f"{label:28s} -> {method}({clean})")
        printed = len(sent)

    print("── create a shareable Meet link (the browser's create button) ──")
    mark = len(sent)
    meeting = await client.create_meet_link(title="Team sync", is_public=True)
    show("create_meet_link", mark)
    print(f"{'':28s}    link: {meeting['link']}")
    print(f"{'':28s}    expires in {meeting['expires_in'] // 3600}h\n")

    print("── or a conference bound to a group ──")
    await client.create_conference("987654321|2", voice=True)
    show("create_conference(voice)")
    await client.create_conference("987654321|2", voice=False)
    show("create_conference(video)")
    await client.create_conference("987654321|2", mode="multi_peer")
    show("create_conference(multi)")
    print()

    print("── moderate a live call ──")
    await client.mute_participant(CALL_ID, "111|1", muted=True)
    show("mute_participant")
    await client.raise_hand(CALL_ID, "identity-42")
    show("raise_hand")
    await client.send_call_reaction(CALL_ID, "❤️")
    show("send_call_reaction")
    await client.remove_from_call(CALL_ID, "spammer", block=True)
    show("remove_from_call")
    await client.answer_join_request(CALL_ID, "req-7", allow=True)
    show("answer_join_request")
    print()

    print("── record & stream ──")
    await client.start_call_recording(CALL_ID, quality="high")
    show("start_call_recording")
    await client.stop_call_recording(CALL_ID)
    show("stop_call_recording")
    print()

    print("── history ──")
    await client.delete_call_logs([CALL_ID])
    show("delete_call_logs")

    await client.close()


asyncio.run(main())
