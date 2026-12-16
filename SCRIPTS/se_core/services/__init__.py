"""Modular service layer decoupled from CLI parsing (AEO Phase 3 / REQ-0018 / GAP-0035)."""

from .command_catalog import audit_command_catalog
from .orchestration_service import (
    execute_workflow,
    inspect_project_orchestration,
    plan_and_compile,
)

__all__ = [
    "audit_command_catalog",
    "execute_workflow",
    "inspect_project_orchestration",
    "plan_and_compile",
]
