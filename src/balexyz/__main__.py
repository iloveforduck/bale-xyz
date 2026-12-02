"""Command line interface for :mod:`balexyz`.

Everything here is offline: the protocol index is generated at import time, so
the CLI can answer questions about Bale's 683 RPCs without a token or a network
connection.

Usage::

    bale-xyz info
    bale-xyz services
    bale-xyz methods --service bale.meet.v1.Meet
    bale-xyz search conference
    bale-xyz describe bale.meet.v1.Meet StartGroupCall
    bale-xyz version
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence

from balexyz import __version__, dynamic


def _cmd_version(args: argparse.Namespace) -> int:
    print(f"bale-xyz {__version__}")
    return 0


def _cmd_info(args: argparse.Namespace) -> int:
    index = dynamic.INDEX
    total = sum(len(names) for names in index.services.values())
    print(f"bale-xyz {__version__}")
    print(f"  services        : {len(index.services)}")
    print(f"  RPC methods     : {total}")
    print(f"  wire codecs     : {len(index.codecs)}")
    print(f"  index release   : {index.data.get('release', 'unknown')}")
    return 0


def _cmd_services(args: argparse.Namespace) -> int:
    rows = sorted(
        ((len(names), service) for service, names in dynamic.INDEX.services.items()),
        reverse=True,
    )
    if args.json:
        print(json.dumps({svc: n for n, svc in rows}, indent=2))
        return 0
    width = max(len(svc) for _, svc in rows) if rows else 10
    for count, service in rows:
        print(f"{count:4d}  {service:<{width}}")
    print(f"\n{len(rows)} services, {sum(n for n, _ in rows)} methods")
    return 0


def _cmd_methods(args: argparse.Namespace) -> int:
    if args.service:
        service = dynamic.INDEX.canonical(args.service) or args.service
        names = dynamic.INDEX.method_names(service)
        if not names:
            print(f"unknown service: {args.service}", file=sys.stderr)
            return 1
        print(f"{service} ({len(names)} methods)")
        for name in names:
            print(f"  {name}")
        return 0

    for service, name in dynamic.INDEX.all_methods():
        print(f"{service}.{name}")
    return 0


def _cmd_search(args: argparse.Namespace) -> int:
    matches = dynamic.INDEX.search(" ".join(args.term))
    if not matches:
        print("no matches", file=sys.stderr)
        return 1
    for service, name in matches:
        print(f"{service}.{name}")
    return 0


def _cmd_describe(args: argparse.Namespace) -> int:
    print(dynamic.describe(args.service, args.method))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="bale-xyz",
        description="Offline explorer for the Bale protocol shipped with bale-xyz.",
    )
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("version", help="print the library version").set_defaults(func=_cmd_version)
    sub.add_parser("info", help="summary of the shipped protocol index").set_defaults(func=_cmd_info)

    p_services = sub.add_parser("services", help="list every RPC service")
    p_services.add_argument("--json", action="store_true", help="emit JSON")
    p_services.set_defaults(func=_cmd_services)

    p_methods = sub.add_parser("methods", help="list RPC methods")
    p_methods.add_argument("-s", "--service", help="restrict to one service")
    p_methods.set_defaults(func=_cmd_methods)

    p_search = sub.add_parser("search", help="search the RPC catalogue")
    p_search.add_argument("term", nargs="+")
    p_search.set_defaults(func=_cmd_search)

    p_describe = sub.add_parser("describe", help="show one method's signature")
    p_describe.add_argument("service")
    p_describe.add_argument("method")
    p_describe.set_defaults(func=_cmd_describe)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "func", None):
        parser.print_help()
        return 0
    return int(args.func(args))


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
