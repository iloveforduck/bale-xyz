"""Generate the dynamic protocol layer from ``protocol.json``.

The generator reads the protocol AST captured from the official Bale Web client
and emits ``balanced_protocol.json`` (a compact, runtime-friendly index) plus
``_index.py`` describing every service method and every codec.

Runtime does *not* need this script: it consumes the generated index and
reconstructs ad-hoc protobuf descriptors through :mod:`balexyz.dynamic`.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "src" / "balexyz" / "proto" / "protocol.json"
TARGET = ROOT / "src" / "balexyz" / "proto" / "index.json"

_SCALARS = {
    "double": 1,
    "float": 2,
    "int64": 3,
    "uint64": 4,
    "int32": 5,
    "fixed64": 6,
    "fixed32": 7,
    "bool": 8,
    "string": 9,
    "bytes": 12,
    "uint32": 13,
    "sfixed32": 15,
    "sfixed64": 16,
    "sint32": 17,
    "sint64": 18,
}

_COMPAT_ALIASES = {
    "Int64Value": "Int64Value",
    "Int32Value": "Int32Value",
    "StringValue": "StringValue",
    "BoolValue": "BoolValue",
    "DoubleValue": "DoubleValue",
    "BytesValue": "BytesValue",
}


def _short_key(reference: str) -> str:
    module, _, local = reference.partition(":")
    local = local.partition(":")[2]
    return f"{module}{local}"


def main() -> None:
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    codecs = data["codecs"]

    aliases: dict[str, str] = {}
    canonical: dict[str, str] = {}
    codec_index: dict[str, list[dict]] = {}
    seen_short: dict[str, str] = {}
    for key, codec in codecs.items():
        aliases[key] = key  # full id always resolves to itself
        short = _short_key(key)
        canonical[key] = key  # always key codecs by their full id
        seen_short.setdefault(short, key)
        fields = []
        for field in codec.get("fields") or []:
            entry = {
                "n": field["number"],
                "name": field["name"],
                "t": field["type"],
                "r": bool(field.get("repeated")),
                "m": bool(field.get("map")),
            }
            if field.get("reference"):
                entry["ref"] = field["reference"]
            if field.get("type") == "enum" and field.get("enum_values"):
                entry["e"] = field["enum_values"]
            fields.append(entry)
        codec_index[canonical[key]] = fields

    services: dict[str, dict[str, dict]] = {}
    for method in data["methods"]:
        service = method["service"]
        req_fields = [
            {
                "n": f["number"],
                "name": f["name"],
                "t": f["type"],
                **({"ref": f["reference"]} if f["reference"] else {}),
                **({"r": True} if f.get("repeated") else {}),
                **({"m": True} if f.get("map") else {}),
            }
            for f in (method.get("request_fields") or [])
        ]
        resp_fields = [
            {
                "n": f["number"],
                "name": f["name"],
                "t": f["type"],
                **({"ref": f["reference"]} if f["reference"] else {}),
                **({"r": True} if f.get("repeated") else {}),
                **({"m": True} if f.get("map") else {}),
            }
            for f in (method.get("response_fields") or [])
        ]
        services.setdefault(service, {})[method["method"]] = {
            "req": canonical.get(method.get("request_codec") or "", ""),
            "resp": canonical.get(method.get("response_codec") or "", ""),
            "req_stream": bool(method.get("request_stream")),
            "resp_stream": bool(method.get("response_stream")),
            "req_fields": req_fields,
            "resp_fields": resp_fields,
        }


    payload = {
        "release": data["releases"][0],
        "services": services,
        "codecs": codec_index,
        "aliases": aliases,
        "scalars": _SCALARS,
    }
    TARGET.write_text(
        json.dumps(payload, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    print(
        f"wrote {TARGET} ({TARGET.stat().st_size // 1024} KiB): "
        f"{len(services)} services, "
        f"{sum(len(v) for v in services.values())} methods, "
        f"{len(codec_index)} codecs"
    )


if __name__ == "__main__":
    main()
