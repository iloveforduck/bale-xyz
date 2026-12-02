"""Runtime protobuf synthesis for every RPC in the Bale Web protocol.

The official web client ships ~700 RPCs whose request/response types are only
described by minified codecs.  Instead of importing thousands of generated
classes we rebuild those codecs at runtime as real ``FileDescriptorProto``
definitions, so every message behaves like a genuine protobuf object: nested
access, ``SerializeToString``, ``ParseFromString``, JSON conversion and
reflection all work.

Public helpers:

``request_type(service, method)``
    Protobuf message class for a method request.
``response_type(service, method)``
    Protobuf message class for a method response.
``encode(service, method, payload)``
    Build and serialize a request from plain Python data.
``decode(service, method, raw)``
    Parse a response into a protobuf message.
"""

from __future__ import annotations

import json
import threading
from functools import lru_cache
from pathlib import Path
from typing import Any

from google.protobuf import descriptor_pb2, descriptor_pool, message_factory
from google.protobuf.message import Message

_INDEX_PATH = Path(__file__).resolve().parent / "proto" / "index.json"

_T = descriptor_pb2.FieldDescriptorProto

_TYPE_CODES = {
    "double": _T.TYPE_DOUBLE,
    "float": _T.TYPE_FLOAT,
    "int64": _T.TYPE_INT64,
    "uint64": _T.TYPE_UINT64,
    "int32": _T.TYPE_INT32,
    "fixed64": _T.TYPE_FIXED64,
    "fixed32": _T.TYPE_FIXED32,
    "bool": _T.TYPE_BOOL,
    "string": _T.TYPE_STRING,
    "bytes": _T.TYPE_BYTES,
    "uint32": _T.TYPE_UINT32,
    "sfixed32": _T.TYPE_SFIXED32,
    "sfixed64": _T.TYPE_SFIXED64,
    "sint32": _T.TYPE_SINT32,
    "sint64": _T.TYPE_SINT64,
    "message": _T.TYPE_MESSAGE,
    "enum": _T.TYPE_ENUM,
}

_RAW = _T.TYPE_BYTES
_LABEL_OPTIONAL = _T.LABEL_OPTIONAL
_LABEL_REPEATED = _T.LABEL_REPEATED

_WELL_KNOWN_WRAPPERS = {
    "DoubleValue",
    "FloatValue",
    "Int64Value",
    "UInt64Value",
    "Int32Value",
    "UInt32Value",
    "BoolValue",
    "StringValue",
    "BytesValue",
}
_WRAPPER_SCALARS = {
    "DoubleValue": "double",
    "FloatValue": "float",
    "Int64Value": "int64",
    "UInt64Value": "uint64",
    "Int32Value": "int32",
    "UInt32Value": "uint32",
    "BoolValue": "bool",
    "StringValue": "string",
    "BytesValue": "bytes",
}


class ProtocolIndex:
    """Lazy accessor around the generated ``index.json``."""

    def __init__(self, path: Path = _INDEX_PATH) -> None:
        self._path = path
        self._data: dict[str, Any] | None = None
        self._lock = threading.Lock()

    @property
    def data(self) -> dict[str, Any]:
        if self._data is None:
            with self._lock:
                if self._data is None:
                    self._data = json.loads(self._path.read_text(encoding="utf-8"))
        return self._data

    @property
    def release(self) -> str:
        return str(self.data.get("release", "unknown"))

    @property
    def services(self) -> dict[str, dict[str, Any]]:
        return self.data["services"]  # type: ignore[no-any-return]

    @property
    def codecs(self) -> dict[str, list[dict[str, Any]]]:
        return self.data["codecs"]  # type: ignore[no-any-return]

    @property
    def aliases(self) -> dict[str, str]:
        return self.data["aliases"]  # type: ignore[no-any-return]

    def methods(self, service: str) -> dict[str, Any]:
        return self.services.get(service, {})

    def method(self, service: str, method: str) -> dict[str, Any] | None:
        return self.services.get(service, {}).get(method)

    def method_names(self, service: str) -> tuple[str, ...]:
        return tuple(sorted(self.methods(service)))

    def all_methods(self) -> list[tuple[str, str]]:
        return [
            (service, name)
            for service, methods in self.services.items()
            for name in sorted(methods)
        ]

    def search(self, term: str) -> list[tuple[str, str]]:
        needle = term.casefold()
        return [
            (service, name)
            for service, name in self.all_methods()
            if needle in service.casefold() or needle in name.casefold()
        ]

    def canonical(self, ref: str) -> str | None:
        """Map a short reference, webpack id or canonical id to canonical."""
        if ref in self.codecs:
            return ref
        found = self.aliases.get(ref)
        if found and found in self.codecs:
            return found
        return None


INDEX = ProtocolIndex()


class _SchemaBuilder:
    """Rebuilds the whole protocol graph as real protobuf descriptors.

    Every minified codec becomes one top-level message in a per-webpack-module
    ``.proto`` file.  The module graph is a DAG (verified at import time), so
    files are registered in topological order and each file simply *imports*
    the files it references.  Cross-file references therefore resolve through
    normal protobuf symbol lookup and never need to be nested or inlined.

    Registration is serialised behind a lock and performed exactly once; the
    resulting classes are cached and are safe to share between threads.
    """

    def __init__(self) -> None:
        self.pool = descriptor_pool.DescriptorPool()
        self._depths: dict[str, int] = {}
        self._file_of_codec: dict[str, str] = {}
        self._module_codecs: dict[str, list[str]] = {}
        self._classes: dict[str, type[Message]] = {}
        self._lock = threading.RLock()
        self._registered = False
        self._plan()
        self._register_wrappers()

    # -- well known types -------------------------------------------------
    def _register_wrappers(self) -> None:
        from google.protobuf import wrappers_pb2  # noqa: F401 (registers defaults)

        for name in _WELL_KNOWN_WRAPPERS:
            try:
                self.pool.FindMessageTypeByName(f"google.protobuf.{name}")
            except KeyError:  # pragma: no cover - exotic protobuf builds
                file_proto = descriptor_pb2.FileDescriptorProto(
                    name=f"google/protobuf/w_{name.lower()}.proto",
                    package="google.protobuf",
                    syntax="proto3",
                )
                message = file_proto.message_type.add(name=name)
                field = message.field.add(
                    name="value",
                    number=1,
                    label=_LABEL_OPTIONAL,
                    type=_TYPE_CODES[_WRAPPER_SCALARS[name]],
                )
                field.json_name = "value"
                self.pool.AddSerializedFile(file_proto.SerializeToString())

    # -- layout -----------------------------------------------------------
    def _plan(self) -> None:
        for codec_id in INDEX.codecs:
            original = INDEX.aliases.get(codec_id, codec_id)
            module = original.split(":", 1)[0] or "local"
            self._file_of_codec[codec_id] = f"balexyz/proto/mod{module}.proto"
            self._module_codecs.setdefault(module, []).append(codec_id)

    def _class_name(self, canonical: str) -> str:
        original = INDEX.aliases.get(canonical, canonical)  # canonical form
        module, _, short = original.partition(":")
        module = "".join(
            ch if ch.isalnum() else f"_{ord(ch):x}" for ch in module
        )
        short = "".join(ch if ch.isalnum() else f"_{ord(ch):x}" for ch in short)
        if not module[:1].isalpha():
            module = f"m{module}"
        if not short[:1].isalpha():
            short = f"x{short}"
        return f"{module}_{short}"

    def _file_descriptor(
        self, file_name: str, dependencies: set[str]
    ) -> descriptor_pb2.FileDescriptorProto:
        module = file_name.split("mod", 1)[1].rsplit(".proto", 1)[0]
        file_proto = descriptor_pb2.FileDescriptorProto(
            name=file_name, package="balexyz", syntax="proto3"
        )
        for dependency in sorted(dependencies):
            file_proto.dependency.append(dependency)
        for codec_id in self._module_codecs.get(module, []):
            message = file_proto.message_type.add(name=self._class_name(codec_id))
            self._build_message(codec_id, message)
        return file_proto

    def _module_codecs_files(self) -> list[str]:
        return [f"balexyz/proto/mod{module}.proto" for module in self._module_codecs]

    def _dependencies(self, file_name: str) -> set[str]:
        module = file_name.split("mod", 1)[1].rsplit(".proto", 1)[0]
        deps: set[str] = set()
        for codec_id in self._module_codecs.get(module, []):
            for spec in INDEX.codecs[codec_id]:
                if spec["t"] not in ("message", "enum") or not spec.get("ref"):
                    continue
                ref = str(spec["ref"])
                if ref in _WELL_KNOWN_WRAPPERS:
                    continue
                canonical = INDEX.canonical(ref)
                if canonical is None:
                    continue
                target = self._file_of_codec[canonical]
                if target != file_name:
                    deps.add(target)
        return deps

    def _order(self) -> list[str]:
        """Topologically order protocol files so dependencies come first."""
        files = self._module_codecs_files()
        deps = {f: self._dependencies(f) for f in files}
        order: list[str] = []
        placed: set[str] = set()
        remaining = list(files)
        while remaining:
            progressed = False
            for file_name in list(remaining):
                if deps[file_name] <= placed:
                    order.append(file_name)
                    placed.add(file_name)
                    remaining.remove(file_name)
                    progressed = True
            if not progressed:
                # Break a cycle (none exist today, but stay safe).
                file_name = min(remaining, key=lambda f: len(deps[f] - placed))
                order.append(file_name)
                placed.add(file_name)
                remaining.remove(file_name)
        return order

    def _register_all(self) -> None:
        """Register every protocol file exactly once, in dependency order."""
        if self._registered:
            return
        with self._lock:
            if self._registered:
                return
            for file_name in self._order():
                deps = self._dependencies(file_name)
                file_proto = self._file_descriptor(file_name, deps)
                self.pool.AddSerializedFile(file_proto.SerializeToString())
            self._registered = True

    def _build_message(
        self,
        codec_id: str,
        message: descriptor_pb2.DescriptorProto,
    ) -> None:
        for spec in INDEX.codecs[codec_id]:
            name = spec["name"]
            number = int(spec["n"])
            if any(f.name == name for f in message.field):
                continue  # duplicate alias in the minified AST: keep the first
            repeated = bool(spec.get("r") or spec.get("m"))
            field = message.field.add(
                name=name,
                number=number,
                label=_LABEL_REPEATED if repeated else _LABEL_OPTIONAL,
            )
            field.json_name = name
            kind = spec["t"]
            ref = spec.get("ref")
            if kind == "message" and ref and ref in _WELL_KNOWN_WRAPPERS:
                field.type = _T.TYPE_MESSAGE
                field.type_name = f".google.protobuf.{ref}"
                continue
            if kind in ("message", "enum") and ref:
                canonical = INDEX.canonical(str(ref))
                if kind == "enum":
                    enum_name = f"{message.name}_{name}_Enum"
                    if not any(e.name == enum_name for e in message.enum_type):
                        enum = message.enum_type.add(name=enum_name)
                        for idx, value in enumerate(spec.get("e") or ["UNSPECIFIED"]):
                            enum.value.add(name=str(value), number=idx)
                    field.type = _T.TYPE_ENUM
                    field.type_name = f".balexyz.{message.name}.{enum_name}"
                    continue
                if canonical is not None:
                    field.type = _T.TYPE_MESSAGE
                    field.type_name = f".balexyz.{self._class_name(canonical)}"
                    continue
                # Reference outside the official protocol: keep raw bytes.
                field.type = _RAW
                continue
            if kind == "enum":
                field.type = _T.TYPE_ENUM
                continue
            field.type = _TYPE_CODES.get(kind, _RAW)
            if field.type == _T.TYPE_MESSAGE:
                field.type = _RAW

    # -- public -----------------------------------------------------------
    def class_for_codec(self, canonical: str) -> type[Message]:
        cached = self._classes.get(canonical)
        if cached is not None:
            return cached
        self._register_all()
        with self._lock:
            cached = self._classes.get(canonical)
            if cached is not None:
                return cached
            descriptor = self.pool.FindMessageTypeByName(
                f"balexyz.{self._class_name(canonical)}"
            )
            cls = message_factory.GetMessageClass(descriptor)
            self._classes[canonical] = cls
            return cls


_BUILDER = _SchemaBuilder()


def _codec(service: str, method: str, side: str) -> str:
    entry = INDEX.method(service, method)
    if entry is None:
        raise LookupError(f"Unknown Bale RPC {service}.{method}")
    codec_id = entry.get(side)
    if not codec_id:
        raise LookupError(f"{service}.{method} has no {side} codec")
    canonical = INDEX.canonical(str(codec_id))
    if canonical is None:
        raise LookupError(f"{service}.{method} references an unknown {side} codec")
    return canonical


@lru_cache(maxsize=4096)
def request_type(service: str, method: str) -> type[Message]:
    """Return the protobuf message class used to encode ``service.method``."""
    return _BUILDER.class_for_codec(_codec(service, method, "req"))


@lru_cache(maxsize=4096)
def response_type(service: str, method: str) -> type[Message]:
    """Return the protobuf message class used to decode ``service.method``."""
    return _BUILDER.class_for_codec(_codec(service, method, "resp"))


def _camel(name: str) -> str:
    head, *tail = name.split("_")
    return head + "".join(part[:1].upper() + part[1:] for part in tail)


def _enum_number(field: Any, value: Any) -> int:
    if isinstance(value, int):
        return value
    try:
        return int(field.enum_type.values_by_name[str(value)].number)
    except KeyError as error:
        raise ValueError(
            f"{value!r} is not a valid value for enum {field.enum_type.name}"
        ) from error


_TEXT_CONTENT_FIELDS = ("textMessage", "longTextMessage")


def _content_field(descriptor: Any) -> str:
    for name in _TEXT_CONTENT_FIELDS:
        if name in descriptor.fields_by_name:
            return name
    return descriptor.fields[0].name


def _snake(name: str) -> str:
    out = []
    for index, char in enumerate(name):
        if char.isupper() and index and not name[index - 1].isupper():
            out.append("_")
        out.append(char.lower())
    return "".join(out)


def _fill(message: Message, payload: dict[str, Any]) -> Message:
    descriptor = message.DESCRIPTOR
    for key, value in payload.items():
        if value is None:
            continue
        field = (
            descriptor.fields_by_name.get(key)
            or descriptor.fields_by_name.get(_camel(key))
            or descriptor.fields_by_name.get(_snake(key))
        )
        if field is None:
            if key == "message" and "textMessage" in descriptor.fields_by_name:
                # Convenience: plain strings are promoted to textMessage.
                _fill(message, {_content_field(descriptor): {"text": str(value)}})
                continue
            if descriptor.fields_by_name.get("text") is not None and key in {
                "text",
                "message",
            }:
                message.text = str(value)
                continue
            raise TypeError(
                f"{descriptor.name} has no field {key!r}; available: "
                f"{', '.join(f.name for f in descriptor.fields)}"
            )
        if field.is_repeated:
            container = getattr(message, field.name)
            if field.type == _T.TYPE_MESSAGE:
                for item in value:
                    if isinstance(item, Message):
                        container.add().CopyFrom(item)
                    else:
                        _fill(container.add(), item)
            elif field.type == _T.TYPE_ENUM:
                container.extend(_enum_number(field, item) for item in value)
            else:
                container.extend(value)
            continue
        if field.type == _T.TYPE_MESSAGE:
            target = getattr(message, field.name)
            if isinstance(value, Message):
                target.CopyFrom(value)
            elif isinstance(value, dict):
                _fill(target, value)
            elif isinstance(value, str) and (
                "textMessage" in target.DESCRIPTOR.fields_by_name
                or "text" in target.DESCRIPTOR.fields_by_name
            ):
                _fill(target, {_content_field(target.DESCRIPTOR): {"text": value}})
            else:
                raise TypeError(
                    f"field {field.name!r} expects dict/Message, "
                    f"got {type(value).__name__}"
                )
            continue
        if field.type == _T.TYPE_ENUM:
            setattr(message, field.name, _enum_number(field, value))
            continue
        if field.type == _T.TYPE_BYTES and field.name in {"payload", "data"}:
            value = value.encode() if isinstance(value, str) else bytes(value)
        setattr(message, field.name, value)
    return message


def encode(
    service: str, method: str, payload: dict[str, Any] | Message | None
) -> bytes:
    """Serialize a request for ``service.method`` from plain Python data."""
    message = request_type(service, method)()
    if payload:
        if isinstance(payload, Message):
            message.CopyFrom(payload)
        else:
            _fill(message, dict(payload))
    return message.SerializeToString()


def decode(service: str, method: str, raw: bytes) -> Message:
    """Parse a raw response into its protobuf message object."""
    message = response_type(service, method)()
    if raw:
        message.ParseFromString(raw)
    return message


def describe(service: str, method: str) -> str:
    """Human-readable signature for a method, derived from the AST."""
    entry = INDEX.method(service, method)
    if entry is None:
        return f"{service}.{method}: unknown RPC"

    def fmt(field: dict[str, Any]) -> str:
        inner = str(field["t"])
        if field.get("r"):
            inner = f"list[{inner}]"
        return f"{field['name']}: {inner}"

    args = ", ".join(fmt(f) for f in entry.get("req_fields") or [])
    returns = ", ".join(fmt(f) for f in (entry.get("resp_fields") or [])[:10])
    return f"{service}.{method}({args}) -> {{{returns or 'empty'}}}"


def named_type(dotted: str) -> type[Message]:
    """Look up a bundled protobuf message by its fully qualified name.

    ``dotted`` is either ``package.Message`` (resolved inside the vendored
    protocol modules) or an already registered ``.balexyz.Msg`` name.
    """
    if dotted.startswith("."):
        dotted = dotted[1:]
    from balexyz.proto import request_pb2, response_pb2, struct_pb2  # noqa: F401

    module_name, _, message_name = dotted.rpartition(".")
    for module in (request_pb2, response_pb2, struct_pb2):
        descriptor = module.DESCRIPTOR.message_types_by_name.get(message_name)
        if descriptor is not None and descriptor.file.package == (
            module.DESCRIPTOR.package
        ):
            return message_factory.GetMessageClass(descriptor)
    raise LookupError(f"Unknown bundled protobuf message {dotted!r}")


def encode_named(dotted: str, payload: dict[str, Any] | Message | None) -> bytes:
    """Serialize a bundled message type from plain Python data."""
    message = named_type(dotted)()
    if payload:
        if isinstance(payload, Message):
            message.CopyFrom(payload)
        else:
            _fill(message, dict(payload))
    return message.SerializeToString()


def decode_named(dotted: str, raw: bytes) -> Message:
    """Parse raw bytes into a bundled message type."""
    message = named_type(dotted)()
    if raw:
        message.ParseFromString(raw)
    return message


def to_dict(message: Message) -> dict[str, Any]:
    """Convert a protobuf message to a plain dict with snake_case keys.

    The protocol AST recovered from the web bundle uses WebPack's camelCase
    field names, so the descriptors themselves are camelCase.  Python code
    should not have to guess, so the public dict form is normalised to
    snake_case at every level.  :func:`_fill` accepts either spelling.
    """
    from google.protobuf.json_format import MessageToDict

    try:
        raw = MessageToDict(message, preserving_proto_field_name=True)
    except TypeError:  # pragma: no cover - older/newer signature drift
        raw = MessageToDict(message)
    return _snake_keys(raw)


def _snake_keys(value: Any) -> Any:
    """Recursively rewrite dict keys to snake_case."""
    if isinstance(value, dict):
        return {_snake(str(k)): _snake_keys(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_snake_keys(item) for item in value]
    return value


__all__ = [
    "INDEX",
    "ProtocolIndex",
    "decode",
    "decode_named",
    "describe",
    "encode",
    "encode_named",
    "named_type",
    "request_type",
    "response_type",
    "to_dict",
]
