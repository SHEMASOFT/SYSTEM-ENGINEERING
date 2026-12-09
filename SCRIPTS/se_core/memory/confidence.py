"""Confidence normalization for memory identity (P3.1 Phase 1).

The record schema currently accepts any JSON number in ``[0, 1]``, including
``NaN`` and booleans-as-numbers because JSON Schema does not distinguish them
from Python's perspective. The fingerprint needs a single, explicit value, so
this module defines the normalization contract:

  - ``None`` becomes ``1.0`` (the schema default);
  - only native ``int`` and ``float`` are accepted (``bool`` is rejected first,
    because ``bool`` is a subclass of ``int``);
  - non-finite floats are rejected;
  - values outside ``[0.0, 1.0]`` are rejected;
  - ``-0.0`` is normalized to ``0.0``;
  - the result is always a ``float``;
  - enormous integers are rejected by range comparison without ever calling
    ``float()`` or formatting the integer, so no ``OverflowError`` or
    int-to-string digit-limit error can escape.
"""

from __future__ import annotations

import math
from typing import Any


class ConfidenceError(ValueError):
    """Raised when a confidence value is not acceptable for identity."""


def normalize_confidence(value: Any) -> float:
    """Return a canonical confidence float, or raise :class:`ConfidenceError`."""
    if value is None:
        return 1.0
    if isinstance(value, bool) or type(value) not in (int, float):
        raise ConfidenceError(
            "confidence must be a native int or float, got %s" % type(value).__name__
        )
    if type(value) is float and not math.isfinite(value):
        raise ConfidenceError("confidence must be finite")
    # Compare before converting: this is exact for Python ints and never
    # converts an out-of-range (possibly enormous) integer to float.
    if value < 0.0 or value > 1.0:
        raise ConfidenceError(
            "confidence must be within [0.0, 1.0], got %s" % type(value).__name__
        )
    result = float(value)
    if result == 0.0:
        # Collapse -0.0 (and 0) to the single canonical zero.
        return 0.0
    return result
