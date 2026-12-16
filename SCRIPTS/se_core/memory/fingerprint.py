"""Memory identity primitives: content hash and fingerprint v1 (P3.1 Phase 1).

The fingerprint is the subset of a memory record that defines its identity for
deduplication. It is built from exactly the fields in :data:`INCLUDED_FIELDS`
and deliberately excludes audit/provenance and storage bookkeeping fields in
:data:`EXCLUDED_FIELDS` (``author`` and ``source`` included): two requests that
differ only in how they were produced or stored must share a fingerprint.

Phase 1.1 hardening (audit findings F-01, F-02, F-03, F-06):

  - the builder rejects any source key outside the contract, so a misspelling is
    an error instead of a silently dropped field;
  - ``type``, ``scope`` and ``state`` are validated against the enums declared by
    ``SCHEMAS/memory/record.schema.json`` (the canonical vocabulary source), so
    the primitive never invents values and never duplicates the vocabulary;
  - :func:`fingerprint_digest` re-applies the exact normalization used by
    :func:`build_fingerprint_v1` (version, ``tipo_operacion``, enums, confidence)
    before hashing. A hand-built fingerprint whose numeric representation differs
    (``confidence`` as ``int`` ``0`` vs ``float`` ``0.0``) therefore hashes to the
    same digest as one produced by the builder.

``tipo_operacion`` is explicit in the fingerprint so a future write operation
cannot reuse v1 semantics silently; v1 supports ``add`` only.
"""

from __future__ import annotations

import hashlib
import re
from collections.abc import Mapping
from typing import Any, Dict

from ..paths import load_json, repo_root
from .canonical import CanonicalJSONError, canonical_dumps
from .confidence import ConfidenceError, normalize_confidence


FINGERPRINT_VERSION = 1

INCLUDED_FIELDS = (
    "fingerprint_version",
    "tipo_operacion",
    "project_id",
    "type",
    "content_hash",
    "scope",
    "tags",
    "related_memories",
    "metadata",
    "review_after",
    "state",
    "confidence",
    "ttl_days",
    "gc_protected",
    "revision_count",
    "duplicate_count",
    "last_seen_at",
)

EXCLUDED_FIELDS = (
    "author",
    "source",
    "memory_id",
    "schema_version",
    "created_at",
    "updated_at",
    "expires_at",
    "supersedes",
    "superseded_by",
    "topic_key",
)

# Every key a caller may legitimately pass into the builder: the identity fields
# plus the audit/storage fields that are intentionally excluded from the
# fingerprint. Anything else is a typo or an unsupported field and is rejected
# instead of being silently ignored. Raw ``content`` is not accepted: it must be
# hashed into ``content_hash`` first, so the builder cannot consume two competing
# representations of the same body.
_KNOWN_SOURCE_FIELDS = frozenset(INCLUDED_FIELDS) | frozenset(EXCLUDED_FIELDS)

_RECORD_SCHEMA_REL = ("SCHEMAS", "memory", "record.schema.json")
_HEX64 = re.compile(r"^[0-9a-f]{64}$")
_SUPPORTED_TIPO_OPERACION = "add"
_ENUM_CACHE: Dict[str, frozenset] = {}


class FingerprintError(ValueError):
    """Raised when a fingerprint cannot be built from the supplied source."""


def _vocabulary(property_name: str) -> frozenset:
    """Return the canonical enum for a record property.

    The enums are read from ``record.schema.json`` (the single source of truth)
    and cached, so the primitive never hardcodes or drifts from the vocabulary.
    """
    cached = _ENUM_CACHE.get(property_name)
    if cached is None:
        schema = load_json(repo_root().joinpath(*_RECORD_SCHEMA_REL))
        cached = frozenset(schema["properties"][property_name]["enum"])
        _ENUM_CACHE[property_name] = cached
    return cached


def _validate_enum(value: str, property_name: str) -> None:
    allowed = _vocabulary(property_name)
    if value not in allowed:
        raise FingerprintError(
            "%s %r is not a valid value; expected one of: %s"
            % (property_name, value, ", ".join(sorted(allowed)))
        )


def content_hash(value: Any) -> str:
    """Return the SHA-256 hex digest of the canonical JSON encoding of ``value``."""
    payload = canonical_dumps(value).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _required_non_empty_str(source: Mapping[str, Any], field: str) -> str:
    value = source.get(field)
    if not isinstance(value, str) or not value:
        raise FingerprintError("%s must be a non-empty string" % field)
    return value


def _optional_str(
    source: Mapping[str, Any], field: str, default: str, *, allow_none: bool = False
):
    if field not in source:
        return default
    value = source[field]
    if value is None and allow_none:
        return None
    if not isinstance(value, str):
        raise FingerprintError("%s must be a string" % field)
    return value


def _string_list(
    source: Mapping[str, Any], field: str
) -> list:
    value = source.get(field, [])
    if not isinstance(value, list):
        raise FingerprintError("%s must be a list of strings" % field)
    if any(not isinstance(item, str) for item in value):
        raise FingerprintError("%s must contain only strings" % field)
    return list(value)


def _optional_int(
    source: Mapping[str, Any], field: str, default, *, minimum: int, allow_none: bool
):
    if field not in source:
        return default
    value = source[field]
    if value is None and allow_none:
        return None
    if isinstance(value, bool) or type(value) is not int:
        raise FingerprintError("%s must be an integer" % field)
    if value < minimum:
        raise FingerprintError("%s must be >= %d" % (field, minimum))
    return value


def _non_negative_int(source: Mapping[str, Any], field: str) -> int:
    value = source.get(field, 0)
    if isinstance(value, bool) or type(value) is not int:
        raise FingerprintError("%s must be an integer" % field)
    if value < 0:
        raise FingerprintError("%s must be >= 0" % field)
    return value


def _canonical_fingerprint(source: Mapping[str, Any]) -> Dict[str, Any]:
    """Validate ``source`` and return the canonical v1 fingerprint object.

    This is the single normalization path shared by :func:`build_fingerprint_v1`
    and :func:`fingerprint_digest`, so construction and verification agree by
    construction.
    """
    if not isinstance(source, Mapping):
        raise FingerprintError("fingerprint source must be a mapping")

    unknown = sorted(str(key) for key in source if key not in _KNOWN_SOURCE_FIELDS)
    if unknown:
        raise FingerprintError(
            "unknown fingerprint source field(s): %s" % ", ".join(unknown)
        )

    version = source.get("fingerprint_version", FINGERPRINT_VERSION)
    if type(version) is not int or version != FINGERPRINT_VERSION:
        raise FingerprintError("fingerprint_version must be %d" % FINGERPRINT_VERSION)

    tipo_operacion = source.get("tipo_operacion", _SUPPORTED_TIPO_OPERACION)
    if tipo_operacion != _SUPPORTED_TIPO_OPERACION:
        raise FingerprintError(
            "fingerprint v1 supports only tipo_operacion=%r"
            % _SUPPORTED_TIPO_OPERACION
        )

    project_id = _required_non_empty_str(source, "project_id")
    memory_type = _required_non_empty_str(source, "type")
    _validate_enum(memory_type, "type")
    content_digest = _required_non_empty_str(source, "content_hash")
    if not _HEX64.fullmatch(content_digest):
        raise FingerprintError(
            "content_hash must be 64 lowercase hexadecimal characters"
        )

    scope = _optional_str(source, "scope", "project")
    _validate_enum(scope, "scope")
    state = _optional_str(source, "state", "active")
    _validate_enum(state, "state")
    tags = _string_list(source, "tags")
    related_memories = _string_list(source, "related_memories")
    review_after = _optional_str(source, "review_after", None, allow_none=True)
    last_seen_at = _optional_str(source, "last_seen_at", None, allow_none=True)

    metadata = source.get("metadata", {})
    if not isinstance(metadata, Mapping):
        raise FingerprintError("metadata must be a mapping")
    metadata = {k: v for k, v in metadata.items() if k != "__applied_operations"}
    try:
        canonical_dumps(metadata)
    except CanonicalJSONError as exc:
        raise FingerprintError("metadata is not canonical JSON: %s" % exc) from exc

    try:
        confidence = normalize_confidence(source.get("confidence"))
    except ConfidenceError as exc:
        raise FingerprintError(str(exc)) from exc

    gc_protected = source.get("gc_protected", False)
    if type(gc_protected) is not bool:
        raise FingerprintError("gc_protected must be a boolean")

    return {
        "fingerprint_version": FINGERPRINT_VERSION,
        "tipo_operacion": tipo_operacion,
        "project_id": project_id,
        "type": memory_type,
        "content_hash": content_digest,
        "scope": scope,
        "tags": tags,
        "related_memories": related_memories,
        "metadata": metadata,
        "review_after": review_after,
        "state": state,
        "confidence": confidence,
        "ttl_days": _optional_int(
            source, "ttl_days", None, minimum=1, allow_none=True
        ),
        "gc_protected": gc_protected,
        "revision_count": _non_negative_int(source, "revision_count"),
        "duplicate_count": _non_negative_int(source, "duplicate_count"),
        "last_seen_at": last_seen_at,
    }


def build_fingerprint_v1(source: Mapping[str, Any]) -> Dict[str, Any]:
    """Build the v1 fingerprint object from a record-like mapping.

    ``project_id``, ``type`` and ``content_hash`` are required. Missing optional
    fields take the same defaults as ``record.schema.json`` (``scope=project``,
    ``state=active``, ``confidence=1.0``, empty tags/relations/metadata,
    ``revision_count=0``, ``duplicate_count=0``, ``gc_protected=false``).

    Unknown source keys, ``tipo_operacion`` other than ``add`` and ``type``/
    ``scope``/``state`` values outside the record schema enums are rejected.
    """
    return _canonical_fingerprint(source)


def fingerprint_digest(fingerprint: Mapping[str, Any]) -> str:
    """Return the SHA-256 hex digest of a fingerprint v1 object.

    The object must contain exactly :data:`INCLUDED_FIELDS`. It is re-normalized
    with the same rules used by :func:`build_fingerprint_v1` (exact version,
    ``tipo_operacion == add``, canonical enums, normalized confidence) before it
    is hashed, so a hand-built fingerprint whose numeric representation differs
    (``confidence`` as ``int`` ``0`` vs ``float`` ``0.0``, or ``-0.0``) hashes to
    the same digest. Missing/extra fields and out-of-contract values are rejected.
    """
    if not isinstance(fingerprint, Mapping):
        raise FingerprintError("fingerprint must be a mapping")
    missing = [field for field in INCLUDED_FIELDS if field not in fingerprint]
    extra = [field for field in fingerprint if field not in INCLUDED_FIELDS]
    if missing or extra:
        raise FingerprintError(
            "fingerprint fields do not match v1 (missing=%r, extra=%r)"
            % (missing, extra)
        )
    return content_hash(_canonical_fingerprint(dict(fingerprint)))
