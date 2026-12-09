"""Validation helpers for the versioned memory operation/audit schemas (P3.1 Phase 1).

JSON Schema covers structure, types, required fields and state-dependent field
presence. One consistency rule cannot be expressed in standard JSON Schema:
for a completed operation, ``memory_id`` must equal ``memory_id_reserved``.
:func:`validate_operation_v1` adds that check on top of the schema errors.

This module validates data only; it does not write a ledger, reserve IDs, lock
records or recover anything.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, List

from ..schemas import validate


def validate_operation_v1(instance: Any, schema: dict) -> List[str]:
    """Return schema errors, plus the completed-operation identity consistency error."""
    errors = validate(instance, schema)
    if errors or not isinstance(instance, Mapping):
        return errors
    if instance.get("state") == "completed":
        if instance.get("memory_id") != instance.get("memory_id_reserved"):
            errors.append(
                "memory_id: completed operation must equal memory_id_reserved"
            )
    return errors


def validate_audit_v1(instance: Any, schema: dict) -> List[str]:
    """Return schema errors for an ``audit.v1`` instance (no content is allowed)."""
    return validate(instance, schema)
