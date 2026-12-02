"""Create voice/video conferences without making network calls.

Run:  PYTHONPATH=src python examples/conference.py
"""
import asyncio

from balexyz import Client, dynamic


async def main() -> None:
    client = Client("123456789:AAFakeTokenForTestingPurposes_abcd")
    seen: list[tuple[str, str, dict]] = []

    async def fake_call(service, method, payload=None):
        seen.append((service, method, dict(payload or {})))
        return dynamic.response_type(service, method)()

    client.call = fake_call  # type: ignore[method-assign]

    for label, kwargs in [
        ("group voice ", {"voice": True}),
        ("group video ", {"voice": False}),
        ("multi-peer  ", {"mode": "multi_peer"}),
        ("live stream ", {"mode": "live"}),
    ]:
        await client.create_conference("987654321|2", **kwargs)
        _, method, payload = seen[-1]
        print(f"{label} -> {method}  video={payload['video']}  mode={payload['mode']}")

    await client.start_call("555|1", voice=True)
    _, method, payload = seen[-1]
    print(f"private voice-> {method}  video={payload['video']}")

    await client.close()


asyncio.run(main())
