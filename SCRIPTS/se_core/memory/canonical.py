"""Canonical JSON primitives for memory identity (P3.1 Phase 1).

This module is intentionally isolated: it does not import the memory engine,
the CLI, the MCP server or any store-access helper. It only defines how a JSON
value becomes a stable byte sequence (and how that byte sequence is read back
without accepting ambiguous input).

The canonical form is:

  - sorted object keys;
  - compact separators (``,`` and ``:``), no whitespace;
  - ASCII-only output (non-ASCII characters are escaped);
  - no ``NaN``, ``Infinity`` or ``-Infinity`` constants;
  - array order and duplicate values preserved as-is;
  - no Unicode normalization (two visually similar strings stay distinct);
  - object keys must be strings, so ``1`` and ``"1"`` cannot collide;
  - int and float stay distinct (``1`` is not rewritten as ``1.0``).
"""

from __future__ import annotations

import json
from typing import Any, Dict, List, Set, Tuple


class CanonicalJSONError(ValueError):
    """Raised when a value cannot be represented as canonical JSON."""


def _pairs_to_dict(pairs: List[Tuple[str, Any]]) -> Dict[str, Any]:
    """``object_pairs_hook`` that rejects duplicate keys instead of last-wins."""
    result: Dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise CanonicalJSONError("duplicate JSON key: %r" % (key,))
        result[key] = value
    return result


def _reject_constant(token: str) -> Any:
    """``parse_constant`` hook: the canonical form has no non-finite numbers."""
    raise CanonicalJSONError("non-finite JSON constant is not canonical: %s" % token)


def _assert_json_keys(value: Any, stack: Set[int]) -> None:
    """Reject non-string object keys and circular containers before encoding.

    ``json.dumps`` silently coerces integer/boolean/None keys to strings, which
    would make ``{1: "x"}`` and ``{"1": "x"}`` produce the same bytes. For an
    identity primitive that is an unacceptable collision, so it is rejected.
    """
    if isinstance(value, dict):
        marker = id(value)
        if marker in stack:
            raise CanonicalJSONError("circular reference is not canonical")
        stack.add(marker)
        try:
            for key, item in value.items():
                if type(key) is not str:
                    raise CanonicalJSONError(
                        "canonical JSON object keys must be strings, got %s"
                        % type(key).__name__
                    )
                _assert_json_keys(item, stack)
        finally:
            stack.discard(marker)
    elif isinstance(value, (list, tuple)):
        marker = id(value)
        if marker in stack:
            raise CanonicalJSONError("circular reference is not canonical")
        stack.add(marker)
        try:
            for item in value:
                _assert_json_keys(item, stack)
        finally:
            stack.discard(marker)


def canonical_dumps(value: Any) -> str:
    """Return the canonical JSON encoding of ``value`` as a ``str``.

    Raises :class:`CanonicalJSONError` for duplicate-equivalent key collisions,
    non-finite floats, circular containers and values that are not JSON
    serializable.
    """
    _assert_json_keys(value, set())
    try:
        return json.dumps(
            value,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=True,
            allow_nan=False,
        )
    except (TypeError, ValueError) as exc:
        raise CanonicalJSONError(str(exc)) from exc


def canonical_loads(text: Any) -> Any:
    """Parse canonical JSON text, rejecting duplicate keys and non-finite values.

    Valid JSON that is not canonical (extra whitespace, unsorted keys, escaped
    vs literal Unicode) is accepted: this parser enforces the *ambiguous input*
    rules, while :func:`canonical_dumps` is what defines the canonical bytes.
    """
    try:
        return json.loads(
            text,
            object_pairs_hook=_pairs_to_dict,
            parse_constant=_reject_constant,
        )
    except CanonicalJSONError:
        raise
    except (TypeError, ValueError) as exc:
        raise CanonicalJSONError(str(exc)) from exc
