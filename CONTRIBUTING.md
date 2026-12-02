# Contributing to bale xyz

Thanks for taking the time. This document is short on purpose — the
[documentation site](docs/contributing.html) has the long version.

## Setup

```bash
git clone https://github.com/iloveforduck/bale-xyz.git
cd bale-xyz
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

## The two gates

```bash
python -m pytest tests/ -q       # 73 tests
python scripts/check_docs.py      # docs must match the code
```

Both must pass before a pull request can be merged. The second one is unusual
and worth explaining: it parses every documentation page and verifies that
each `client.something()` it mentions still exists, that internal links and
anchors resolve, and that the numbers quoted in the prose (683 RPCs, 52
services, the test count) are still accurate.

That means renaming a public method fails CI until the docs are updated —
which is the point.

## Conventions

- **Snake_case everywhere in Python.** Payload dicts may be built with either
  spelling; anything *returned* to the caller is normalised to snake_case.
- **No network in tests.** Fake the transport, or replay captured bytes.
- **Pin wire formats with real bytes.** If you touch encoding, add a fixture
  from a capture — not a hand-written dict literal. A dict literal only proves
  the library agrees with itself.
- **One concern per commit.** Protocol regeneration goes in its own commit so
  a regression stays bisectable.
- **Type hints on public methods.** `ruff` line length is 100.

## Adding a wrapper for an RPC

1. Find it: `bale-xyz search topic`
2. Read its signature: `bale-xyz describe SERVICE METHOD`
3. Write the method on `Client`, returning `dynamic.to_dict(response)`.
4. Test it with a stubbed `client.call` that records the payload.
5. Document it in the matching `scripts/docs_pages_*.py` file, then run
   `python scripts/build_docs.py`.

```python
async def my_new_thing(self, chat_id: str | int | Peer) -> dict[str, Any]:
    """One-line summary of what the user gets."""
    response = await self.call(
        "bale.some.v1.Service",
        "SomeMethod",
        {"peer": Peer.parse(chat_id).to_dict()},
    )
    return dynamic.to_dict(response)
```

## Regenerating the protocol index

Only when Bale ships a new web build:

```bash
python scripts/build_protocol_index.py
python -m pytest tests/ -q
bale-xyz info
```

The index is deterministic — the same input always produces the same output —
so a rebuild that produces a diff means the input changed.

## Writing style

- Short sentences. Concrete numbers.
- Say what is verified and what is not. The limitations page exists because
  that distinction matters.
- Every snippet should run as written, or say plainly why it cannot.

## Security

- Never commit a session string, JWT, or HAR capture. They grant full account
  access.
- If you report a bug involving credentials, scrub them first.

## License

MIT. By contributing you agree that your work is released under the same terms.
