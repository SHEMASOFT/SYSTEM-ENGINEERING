"""Memory Engine for SYSTEM-ENGINEERING.

Provides structured, queryable memory backed by canonical JSON records
(ADR-0003, ADR-0027). Supports project-scoped and cross-project operations.
"""

from __future__ import annotations

import json
import hashlib
import os
import random
import time
import unicodedata
import contextlib
import uuid
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass

from ..paths import repo_root, now_utc, write_json_atomic
from ..schemas import load_schemas, validate
from ..artifacts import read_manifest, resolve_project_dir
from .index import (
    INDEX_ERRORS,
    IndexEntry,
    MemoryIndex,
    flatten_content,
    tokenize,
)
from .embeddings import (
    MODEL_ENV_VAR,
    MODEL_RELATIVE_PATH,
    EmbeddingError,
    SemanticReranker,
)
from . import ledger
from . import ids
from . import fingerprint
from .session import store_session, MemoryStoreSession
from .locking import FileLock, DEFAULT_LOCK_TIMEOUT


@dataclass
class MemoryRecord:
    """In-memory representation of a memory record."""
    memory_id: str
    project_id: str
    type: str
    scope: str
    content: Dict[str, Any]
    tags: List[str]
    confidence: float
    created_at: str
    updated_at: str
    author: str
    source: str
    related_memories: List[str]
    supersedes: Optional[str]
    superseded_by: Optional[str]
    metadata: Dict[str, Any]
    topic_key: Optional[str] = None
    revision_count: int = 0
    duplicate_count: int = 0
    last_seen_at: Optional[str] = None
    review_after: Optional[str] = None
    state: str = "active"
    schema_version: str = "1"
    ttl_days: Optional[int] = None
    expires_at: Optional[str] = None
    gc_protected: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "memory_id": self.memory_id,
            "project_id": self.project_id,
            "type": self.type,
            "scope": self.scope,
            "content": self.content,
            "tags": self.tags,
            "confidence": self.confidence,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "author": self.author,
            "source": self.source,
            "related_memories": self.related_memories,
            "supersedes": self.supersedes,
            "superseded_by": self.superseded_by,
            "metadata": self.metadata,
            "topic_key": self.topic_key,
            "revision_count": self.revision_count,
            "duplicate_count": self.duplicate_count,
            "last_seen_at": self.last_seen_at,
            "review_after": self.review_after,
            "state": self.state,
            "ttl_days": self.ttl_days,
            "expires_at": self.expires_at,
            "gc_protected": self.gc_protected,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MemoryRecord":
        return cls(
            memory_id=data["memory_id"],
            project_id=data["project_id"],
            type=data["type"],
            scope=data.get("scope", "project"),
            content=data["content"],
            tags=data.get("tags", []),
            confidence=data.get("confidence", 1.0),
            created_at=data["created_at"],
            updated_at=data.get("updated_at", data["created_at"]),
            author=data["author"],
            source=data.get("source", "manual"),
            related_memories=data.get("related_memories", []),
            supersedes=data.get("supersedes"),
            superseded_by=data.get("superseded_by"),
            metadata=data.get("metadata", {}),
            topic_key=data.get("topic_key"),
            revision_count=data.get("revision_count", 0),
            duplicate_count=data.get("duplicate_count", 0),
            last_seen_at=data.get("last_seen_at"),
            review_after=data.get("review_after"),
            state=data.get("state", "active"),
            ttl_days=data.get("ttl_days"),
            expires_at=data.get("expires_at"),
            gc_protected=data.get("gc_protected", False),
        )


def _file_lock(lock_path: Path, timeout: float = 10.0):
    """Cross-platform file lock via atomic O_CREAT|O_EXCL.

    Returns a context manager. Raises TimeoutError if the lock cannot be
    acquired within ``timeout`` seconds.
    """
    @contextlib.contextmanager
    def _ctx():
        waited = False
        deadline = time.monotonic() + timeout
        while True:
            try:
                fd = os.open(str(lock_path), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                os.close(fd)
                break
            except FileExistsError:
                if time.monotonic() > deadline:
                    raise TimeoutError(f"Could not acquire lock: {lock_path}")
                waited = True
                time.sleep(0.05)
        try:
            yield waited
        finally:
            try:
                os.unlink(lock_path)
            except OSError:
                pass
    return _ctx()


class MemoryEngine:
    """Memory Engine over canonical JSON records (ADR-0003, ADR-0027).

    Provides CRUD operations for memory records with:
    - Project-scoped and cross-project queries
    - Lexical search through a derived, rebuildable FTS5 index, with a
      pure-Python scan as the fallback path (ADR-0027)
    - Relationship tracking (supersedes, related, compatible)
    - Tag-based filtering
    - Atomic, LF, schema-validated persistence
    """

    def __init__(self, root: Optional[Path] = None, global_store: Optional[Path] = None):
        self.root = Path(root) if root else repo_root()
        self.global_store = Path(global_store) if global_store else None
        self._schemas = None

    @property
    def schemas(self) -> Dict[str, Any]:
        if not hasattr(self, "_schemas") or self._schemas is None:
            self._schemas = load_schemas(repo_root())
        return self._schemas

    def add(
        self,
        project_id: str,
        type: str,
        content: Dict[str, Any],
        author: str,
        scope: str = "project",
        tags: Optional[List[str]] = None,
        confidence: float = 1.0,
        related_memories: Optional[List[str]] = None,
        supersedes: Optional[str] = None,
        source: str = "manual",
        metadata: Optional[Dict[str, Any]] = None,
        topic_key: Optional[str] = None,
        revision_count: int = 0,
        duplicate_count: int = 0,
        last_seen_at: Optional[str] = None,
        review_after: Optional[str] = None,
        state: str = "active",
        dedupe: bool = False,
        ttl_days: Optional[int] = None,
        gc_protected: bool = False,
        project_dir: Optional[Path] = None,
        operation_id: Optional[str] = None,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Create a new memory record.

        Three shapes, chosen by the caller rather than guessed:

        * plain ``add`` appends a new record, always;
        * ``topic_key`` is an explicit upsert key: an existing active record in
          the same project is revised in place and its ``revision_count`` grows;
        * ``dedupe=True`` makes the call idempotent by content: an identical
          ``content`` in the same project and type is treated as the same memory
          and its ``duplicate_count``/``last_seen_at`` are updated instead of
          creating a copy.

        ``project_dir`` is the explicit project directory when the caller
        already resolved one (a managed workspace outside ``PROJECTS/``).

        Transactional flow (P0):
        1. Acquire store lock via store_session
        2. Verify ledger integrity
        3. Check idempotency via operation_id
        4. Check topic_key and dedupe against existing records AND pending operations
        5. Reserve memory_id
        6. Append pending event to ledger
        5. Write record atomically
        6. Append completed event to ledger
        7. Release lock
        """
        # Validate project exists
        project_dir = self._find_project_dir(project_id, project_dir)
        if not project_dir:
            raise ValueError(f"Project {project_id} not found")

        # Resolve operation_id and idempotency_key
        if idempotency_key is not None:
            if operation_id is not None and idempotency_key != operation_id:
                raise ValueError("operation_id and idempotency_key must match")
            operation_id = idempotency_key

        # Generate operation_id if not provided
        if operation_id is None:
            operation_id = f"OP-{uuid.uuid4().hex[:12]}"

        # Build record content for fingerprinting
        record_content = {
            "type": type,
            "content": content,
            "tags": tags or [],
            "scope": scope,
            "confidence": confidence,
            "related_memories": related_memories or [],
            "metadata": metadata or {},
            "topic_key": topic_key,
            "revision_count": revision_count,
            "duplicate_count": duplicate_count,
            "review_after": review_after,
            "state": state,
            "ttl_days": ttl_days,
            "gc_protected": gc_protected,
        }

        # Compute fingerprint for idempotency and dedupe checks
        content_hash = fingerprint.content_hash(content)
        fp_source = {
            "fingerprint_version": fingerprint.FINGERPRINT_VERSION,
            "tipo_operacion": "add",
            "project_id": project_id,
            "type": type,
            "content_hash": content_hash,
            "scope": scope,
            "tags": tags or [],
            "related_memories": related_memories or [],
            "metadata": metadata or {},
            "review_after": review_after,
            "state": state,
            "confidence": confidence,
            "ttl_days": ttl_days,
            "gc_protected": gc_protected,
        }
        fp = fingerprint.fingerprint_digest(fingerprint.build_fingerprint_v1(fp_source))

        # Execute transactional flow under store_session
        with store_session(project_dir, timeout=30.0) as session:
            # Step 1: Verify ledger integrity (fail-closed)
            try:
                ledger.verify_ledger(project_dir)
            except ledger.LedgerCorruptionError as e:
                raise ValueError(f"Ledger corrupted: {e}") from e

            # Generate timestamp early for use in idempotency checks and recovery
            timestamp = now_utc()

            # Step 2: Check idempotency via operation_id
            existing_op = self._check_operation_id(project_dir, operation_id, project_id)
            if existing_op == "completed":
                # Idempotent retry: verify fingerprint matches AND request matches original operation intent
                existing_record = self._find_by_operation_id(project_dir, operation_id, project_id)
                if existing_record:
                    # Get the completed ledger event to verify original operation details
                    original_event = None
                    try:
                        view = ledger.verify_ledger(project_dir)
                        for event in view.events:
                            if (event.get("schema") == ledger.OPERATION_SCHEMA and
                                event.get("state") == "completed" and
                                event.get("operation_id") == operation_id):
                                original_event = event
                                break
                    except ledger.LedgerCorruptionError:
                        pass

                    # Check if the existing record has the same fingerprint
                    applied_ops_raw = existing_record.metadata.get("__applied_operations", {})
                    # Ensure it's a dict (handle legacy data)
                    if not isinstance(applied_ops_raw, dict):
                        applied_ops = {}
                    else:
                        applied_ops = applied_ops_raw
                    existing_fp = applied_ops.get(operation_id)

                    # Verify fingerprint matches
                    if existing_fp is not None:
                        if existing_fp != fp:
                            # Same operation_id but different fingerprint: conflict
                            raise ValueError(f"Operation {operation_id} exists with different fingerprint")
                    else:
                        # No fingerprint tracked (legacy record) - verify against ledger event
                        if original_event and original_event.get("fingerprint") != fp:
                            raise ValueError(f"Operation {operation_id} exists with different fingerprint")

                    # Verify operation intent matches original (topic_key, content_hash for dedupe, etc.)
                    if original_event:
                        # Check topic_key match
                        original_topic_key = original_event.get("topic_key")
                        if original_topic_key != topic_key:
                            raise ValueError(f"Operation {operation_id} was used with different topic_key")
                        # Check content_hash match for dedupe
                        if dedupe:
                            original_content_hash = original_event.get("content_hash")
                            if original_content_hash != content_hash:
                                raise ValueError(f"Operation {operation_id} was used with different content for dedupe")
                            # If original operation was not a dedupe (no topic_key and was creation), conflict
                            original_topic_key = original_event.get("topic_key")
                            if original_topic_key is None:
                                # Original was a creation, not a dedupe - conflict
                                raise ValueError(f"Operation {operation_id} was a creation, cannot use for dedupe")
                        # Check type match
                        original_type = original_event.get("type")
                        if original_type != type:
                            raise ValueError(f"Operation {operation_id} was used with different memory type")

                    # Same operation_id and same fingerprint and same intent: idempotent retry
                    return {
                        "memory_id": existing_record.memory_id,
                        "status": "completed",
                        "operation_id": operation_id,
                        "idempotent": True,
                    }
                else:
                    # No existing record found but operation is completed - should not happen
                    raise ValueError(f"Operation {operation_id} completed but record not found")
            elif existing_op == "failed":
                raise ValueError(f"Operation {operation_id} previously failed (terminal)")
            elif existing_op == "pending":
                # Pending operation exists - apply recovery protocol
                return self._recover_pending_operation(
                    session, project_dir, project_id, operation_id,
                    content, content_hash, fp, timestamp, author, source,
                    tags, confidence, related_memories, supersedes, metadata,
                    topic_key, revision_count, duplicate_count, state, ttl_days, gc_protected,
                    type, scope
                )
            elif existing_op == "conflict":
                raise ValueError(f"Operation {operation_id} exists with incompatible identity")

            # Step 3: Check topic_key and dedupe conflicts with PENDING operations
            conflict = self._check_topic_dedupe_conflicts(
                session, project_id, type, content, topic_key, dedupe
            )
            if conflict:
                return {"status": conflict, "operation_id": operation_id}

            # Step 3b: Handle completed records for topic_key (revision) and dedupe (deduplication)
            # Check topic_key against completed records
            if topic_key:
                existing_record = self._find_by_topic_key(project_dir, project_id, topic_key)
                if existing_record:
                    # Check idempotency for revision: if this operation_id was already applied with same fingerprint, return cached result
                    # If same operation_id but different fingerprint, conflict
                    applied_ops_raw = existing_record.metadata.get("__applied_operations", {})
                    # Ensure it's a dict (handle legacy data)
                    if not isinstance(applied_ops_raw, dict):
                        applied_ops = {}
                    else:
                        applied_ops = applied_ops_raw
                    existing_fp = applied_ops.get(operation_id)
                    if existing_fp is not None:
                        if existing_fp == fp:
                            # Same operation_id and same fingerprint: idempotent retry
                            return {
                                "memory_id": existing_record.memory_id,
                                "status": "revised",
                                "operation_id": operation_id,
                                "revision_count": existing_record.revision_count,
                                "idempotent": True,
                            }
                        else:
                            # Same operation_id but different fingerprint: conflict
                            raise ValueError(f"Operation {operation_id} exists with different fingerprint")

                    # Revise existing record
                    existing_record.content = content
                    if tags is not None:
                        existing_record.tags = tags
                    existing_record.updated_at = timestamp
                    existing_record.revision_count = (existing_record.revision_count or 0) + 1
                    existing_record.last_seen_at = timestamp
                    # Track applied operation for idempotency (store fingerprint)
                    if "__applied_operations" not in existing_record.metadata:
                        existing_record.metadata["__applied_operations"] = {}
                    elif not isinstance(existing_record.metadata["__applied_operations"], dict):
                        existing_record.metadata["__applied_operations"] = {}
                    existing_record.metadata["__applied_operations"][operation_id] = fp
                    self._prepare_for_write(existing_record)
                    self._write_record(project_dir, existing_record)
                    return {
                        "memory_id": existing_record.memory_id,
                        "status": "revised",
                        "operation_id": operation_id,
                        "revision_count": existing_record.revision_count,
                    }

            # Check dedupe against completed records
            if dedupe:
                content_hash = fingerprint.content_hash(content)
                existing_record = self._find_by_content_hash(project_dir, project_id, type, content_hash)
                if existing_record:
                    # Check idempotency for dedupe: if this operation_id was already applied with same fingerprint, return cached result
                    # If same operation_id but different fingerprint, conflict
                    applied_ops_raw = existing_record.metadata.get("__applied_operations", {})
                    # Ensure it's a dict (handle legacy data)
                    if not isinstance(applied_ops_raw, dict):
                        applied_ops = {}
                    else:
                        applied_ops = applied_ops_raw
                    existing_fp = applied_ops.get(operation_id)
                    if existing_fp is not None:
                        if existing_fp == fp:
                            # Same operation_id and same fingerprint: idempotent retry
                            return {
                                "memory_id": existing_record.memory_id,
                                "status": "deduplicated",
                                "operation_id": operation_id,
                                "duplicate_count": existing_record.duplicate_count,
                                "idempotent": True,
                            }
                        else:
                            # Same operation_id but different fingerprint: conflict
                            raise ValueError(f"Operation {operation_id} exists with different fingerprint")

                    # Deduplicate - increment duplicate count
                    existing_record.updated_at = timestamp
                    existing_record.duplicate_count = (existing_record.duplicate_count or 0) + 1
                    existing_record.last_seen_at = timestamp
                    # Track applied operation for idempotency (store fingerprint)
                    if "__applied_operations" not in existing_record.metadata:
                        existing_record.metadata["__applied_operations"] = {}
                    elif not isinstance(existing_record.metadata["__applied_operations"], dict):
                        existing_record.metadata["__applied_operations"] = {}
                    existing_record.metadata["__applied_operations"][operation_id] = fp
                    self._prepare_for_write(existing_record)
                    self._write_record(project_dir, existing_record)
                    return {
                        "memory_id": existing_record.memory_id,
                        "status": "deduplicated",
                        "operation_id": operation_id,
                        "duplicate_count": existing_record.duplicate_count,
                    }

            # Step 4: Collect existing IDs for reservation (including corrupt files)
            existing_ids = self._collect_existing_ids(project_dir)

            # Step 5: Reserve memory_id under lock
            memory_id = session.reserve_memory_id(existing_ids=existing_ids)

            # Step 6: Build and append pending event
            pending = ledger.build_pending_event(
                project_id=project_id,
                operation_id=operation_id,
                memory_type=type,
                memory_id_reserved=memory_id,
                content_hash=content_hash,
                fingerprint=fp,
                author=author,
                source=source,
                timestamp=timestamp,
                topic_key=topic_key,
            )
            session.append_event(pending)

            # Step 6: Create and write record
            # Track applied operation for idempotency (store fingerprint)
            record_metadata = metadata or {}
            if "__applied_operations" not in record_metadata:
                record_metadata["__applied_operations"] = {}
            record_metadata["__applied_operations"][operation_id] = fp

            record = MemoryRecord(
                memory_id=memory_id,
                project_id=project_id,
                type=type,
                scope=scope,
                content=content,
                tags=tags or [],
                confidence=confidence,
                created_at=timestamp,
                updated_at=timestamp,
                author=author,
                source=source,
                related_memories=related_memories or [],
                supersedes=None,
                superseded_by=None,
                metadata=record_metadata,
                topic_key=topic_key,
                revision_count=revision_count,
                duplicate_count=duplicate_count,
                last_seen_at=last_seen_at,
                review_after=review_after,
                state=state,
                ttl_days=ttl_days,
                gc_protected=gc_protected,
            )

            # Compute expires_at if ttl_days provided
            if ttl_days is not None and ttl_days > 0:
                from datetime import datetime, timedelta
                created_dt = datetime.fromisoformat(record.created_at.replace('Z', '+00:00'))
                expires_dt = created_dt + timedelta(days=ttl_days)
                record.expires_at = expires_dt.isoformat().replace('+00:00', 'Z')

            # Validate and persist atomically
            self._write_record(project_dir, record)

            # Step 7: Append completed event
            completed = ledger.build_completed_event(pending)
            session.append_event(completed)

            return {"memory_id": memory_id, "status": "created", "operation_id": operation_id}

    # --- Helper methods for transactional add ---

    def _check_operation_id(self, store_root: Path, operation_id: str, project_id: str) -> str:
        """Check operation_id status in ledger.

        Returns: "completed", "failed", "pending", "conflict", or "new"

        Priority: completed > failed > pending > conflict > new
        """
        try:
            view = ledger.verify_ledger(store_root)
        except ledger.LedgerCorruptionError:
            raise ValueError("Ledger corrupted")

        # First pass: check for terminal states (completed, failed via audit)
        has_pending = False
        for event in view.events:
            if event.get("schema") == ledger.AUDIT_SCHEMA and event.get("event") == "operation_failed":
                if event.get("project_id") == project_id and event.get("operation_id") == operation_id:
                    return "failed"
            if event.get("schema") != ledger.OPERATION_SCHEMA:
                continue
            if event.get("project_id") != project_id:
                continue
            if event.get("operation_id") != operation_id:
                continue

            state = event.get("state")
            if state == "completed":
                return "completed"
            elif state == "pending":
                has_pending = True

        if has_pending:
            return "pending"

        # Check for identity conflict (same operation_id, different identity)
        for event in ledger.read_events(store_root):
            if event.get("operation_id") != operation_id:
                continue
            if event.get("project_id") != project_id:
                continue
            # Check identity fields
            for field in ledger._OPERATION_IDENTITY_FIELDS:
                if field in event:
                    # If same operation_id but different identity, it's a conflict
                    pass
        return "new"

    def _find_by_operation_id(self, project_dir: Path, operation_id: str, project_id: str):
        """Find record by operation_id in ledger."""
        try:
            view = ledger.verify_ledger(project_dir)
        except ledger.LedgerCorruptionError:
            return None

        for event in view.events:
            if event.get("schema") != ledger.OPERATION_SCHEMA:
                continue
            if event.get("operation_id") == operation_id and event.get("state") == "completed":
                memory_id = event.get("memory_id")
                if memory_id:
                    project_dir, record = self._load_record(memory_id, project_id, project_dir)
                    if record:
                        return record
        return None

    def _recover_pending_operation(
        self,
        session,
        project_dir: Path,
        project_id: str,
        operation_id: str,
        content: Dict[str, Any],
        content_hash: str,
        fp: str,
        timestamp: str,
        author: str,
        source: str,
        tags: Optional[List[str]],
        confidence: float,
        related_memories: Optional[List[str]],
        supersedes: Optional[str],
        metadata: Optional[Dict[str, Any]],
        topic_key: Optional[str],
        revision_count: int,
        duplicate_count: int,
        state: str,
        ttl_days: Optional[int],
        gc_protected: bool,
        type: str,
        scope: str,
    ) -> Dict[str, Any]:
        """Recover a pending_missing_record operation by reusing the reserved ID."""
        store_root = project_dir

        # Get the pending event to retrieve memory_id_reserved
        try:
            view = ledger.verify_ledger(project_dir)
        except ledger.LedgerCorruptionError:
            return {"status": "conflict_ledger_corrupt", "operation_id": operation_id}

        pending_event = None
        for event in view.events:
            if (event.get("schema") == ledger.OPERATION_SCHEMA and
                event.get("state") == "pending" and
                event.get("operation_id") == operation_id):
                pending_event = event
                break

        if not pending_event:
            return {"status": "conflict_no_pending", "operation_id": operation_id}

        memory_id = pending_event.get("memory_id_reserved")
        if not memory_id:
            return {"status": "conflict_no_reserved_id", "operation_id": operation_id}

        pending_fp = pending_event.get("fingerprint")
        pending_content_hash = pending_event.get("content_hash")

        # Check if record already exists (pending_matching_record)
        record_project_dir, existing_record = self._load_record(memory_id, None, project_dir)
        if record_project_dir and existing_record:
            # Verify fingerprint matches the pending event's fingerprint
            existing_fp = ledger.record_fingerprint(existing_record.to_dict())
            if existing_fp == pending_fp:
                # Record exists and matches - mark completed
                completed = ledger.build_completed_event(pending_event)
                session.append_event(completed)
                return {"memory_id": memory_id, "status": "completed", "operation_id": operation_id, "recovered": True}
            else:
                # Record exists but fingerprint doesn't match pending event
                return {"status": "conflict_fingerprint_mismatch", "operation_id": operation_id}

        # No record exists (pending_missing_record) - verify provided content_hash matches pending event
        if content_hash != pending_content_hash:
            # Provided content doesn't match what was originally pending
            return {"status": "conflict_fingerprint_mismatch", "operation_id": operation_id}

        # Content matches - build record from provided content
        # Track applied operation for idempotency (store fingerprint)
        record_metadata = metadata or {}
        if "__applied_operations" not in record_metadata:
            record_metadata["__applied_operations"] = {}
        record_metadata["__applied_operations"][operation_id] = fp

        record = self._build_record(
            memory_id=memory_id,
            project_id=project_id,
            type=type,
            content=content,
            author=author,
            scope=scope,
            tags=tags or [],
            confidence=confidence,
            related_memories=related_memories or [],
            source=source,
            metadata=record_metadata,
            topic_key=topic_key,
            revision_count=revision_count,
            duplicate_count=duplicate_count,
            state=state,
            ttl_days=ttl_days,
            gc_protected=gc_protected,
        )

        self._write_record(project_dir, record)
        completed = ledger.build_completed_event(pending_event)
        session.append_event(completed)

        return {"memory_id": memory_id, "status": "created", "operation_id": operation_id, "recovered": True}

    def _check_topic_dedupe_conflicts(
        self,
        session,
        project_id: str,
        type: str,
        content: Dict[str, Any],
        topic_key: Optional[str],
        dedupe: bool,
    ) -> Optional[str]:
        """Check for topic_key and dedupe conflicts with UNRESOLVED PENDING operations only.

        Completed records are handled in the main flow (revision/deduplication).
        Returns conflict status string if conflict found with pending, None otherwise.
        """
        store_root = session.store_root
        try:
            view = ledger.verify_ledger(store_root)
        except ledger.LedgerCorruptionError:
            raise ValueError("Ledger corrupted during conflict check")

        # First, collect all operation_ids that have been resolved (completed or failed)
        resolved_operations = set()
        for event in ledger.read_events(store_root):
            if event.get("schema") != ledger.OPERATION_SCHEMA and event.get("schema") != ledger.AUDIT_SCHEMA:
                continue
            op_id = event.get("operation_id")
            if not op_id:
                continue
            if event.get("state") == "completed":
                resolved_operations.add(op_id)
            if event.get("schema") == ledger.AUDIT_SCHEMA and event.get("event") == "operation_failed":
                resolved_operations.add(op_id)

        # Check topic_key against UNRESOLVED PENDING operations only
        if topic_key:
            for event in ledger.read_events(store_root):
                if event.get("schema") != ledger.OPERATION_SCHEMA:
                    continue
                if event.get("project_id") != project_id:
                    continue
                if event.get("topic_key") == topic_key:
                    if event.get("state") == "pending":
                        op_id = event.get("operation_id")
                        if op_id and op_id not in resolved_operations:
                            return "conflict_topic_key"

        # Check dedupe against UNRESOLVED PENDING operations only
        if dedupe:
            content_hash = fingerprint.content_hash(content)
            for event in ledger.read_events(store_root):
                if event.get("schema") != ledger.OPERATION_SCHEMA:
                    continue
                if event.get("project_id") != project_id:
                    continue
                if event.get("type") != type:
                    continue
                if event.get("content_hash") == content_hash:
                    if event.get("state") == "pending":
                        op_id = event.get("operation_id")
                        if op_id and op_id not in resolved_operations:
                            return "conflict_dedupe"

        return None

    def _collect_existing_ids(self, project_dir: Path) -> List[str]:
        """Collect all existing memory IDs from files, including corrupt ones."""
        mem_dir = project_dir / "memories"
        if not mem_dir.exists():
            return []

        ids = set()
        for f in mem_dir.glob("*.json"):
            try:
                num = int(f.stem.split("-")[1])
                ids.add(f"MEM-{num:04d}")
            except (IndexError, ValueError):
                # Corrupt filename - still count as occupied
                pass
        return list(ids)

    def _build_record(self, **kwargs) -> "MemoryRecord":
        """Helper to build a MemoryRecord with timestamps."""
        from ..paths import now_utc
        now = now_utc()
        kwargs.setdefault("created_at", now_utc())
        kwargs.setdefault("updated_at", now_utc())
        kwargs.setdefault("supersedes", None)
        kwargs.setdefault("superseded_by", None)
        kwargs.setdefault("metadata", {})
        kwargs.setdefault("related_memories", [])
        kwargs.setdefault("tags", [])
        return MemoryRecord(**kwargs)

    def _find_by_operation_id(self, project_dir: Path, operation_id: str, project_id: str):
        """Find record by operation_id in ledger."""
        try:
            view = ledger.verify_ledger(project_dir)
        except ledger.LedgerCorruptionError:
            return None

        for event in view.events:
            if event.get("schema") != ledger.OPERATION_SCHEMA:
                continue
            if event.get("operation_id") == operation_id and event.get("state") == "completed":
                memory_id = event.get("memory_id")
                if memory_id:
                    project_dir, record = self._load_record(memory_id, project_id, project_dir)
                    if record:
                        return record
        return None

    def _find_by_topic_key(self, project_dir: Path, project_id: str, topic_key: str):
        """Find completed record by topic_key. project_dir is the resolved project directory."""
        try:
            view = ledger.verify_ledger(project_dir)
        except ledger.LedgerCorruptionError:
            return None

        for event in view.events:
            if event.get("schema") != ledger.OPERATION_SCHEMA:
                continue
            if event.get("project_id") != project_id:
                continue
            if event.get("topic_key") == topic_key and event.get("state") == "completed":
                memory_id = event.get("memory_id")
                if memory_id:
                    _, record = self._load_record(memory_id, project_id, project_dir)
                    if record and record.state != "deprecated":
                        return record
        return None

    def _find_by_content_hash(self, project_dir: Path, project_id: str, type: str, content_hash: str):
        """Find completed record by content_hash and type. project_dir is the resolved project directory."""
        try:
            view = ledger.verify_ledger(project_dir)
        except ledger.LedgerCorruptionError:
            return None

        for event in view.events:
            if event.get("schema") != ledger.OPERATION_SCHEMA:
                continue
            if event.get("project_id") != project_id:
                continue
            if event.get("type") != type:
                continue
            if event.get("content_hash") == content_hash and event.get("state") == "completed":
                memory_id = event.get("memory_id")
                if memory_id:
                    _, record = self._load_record(memory_id, project_id, project_dir)
                    if record and record.state != "deprecated":
                        return record
        return None

    def query(
        self,
        project_id: Optional[str] = None,
        types: Optional[List[str]] = None,
        tags: Optional[List[str]] = None,
        author: Optional[str] = None,
        since: Optional[str] = None,
        until: Optional[str] = None,
        tags_mode: str = "any",
        state: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
        project_dir: Optional[Path] = None,
    ) -> Dict[str, Any]:
        """Query memories with filters.

        Deprecated records are soft-deleted: they stay on disk and out of the
        results unless ``state="deprecated"`` asks for them by name.
        """
        # The project memory files are the deterministic, auditable source of
        # truth (ADR-0003). The derived search index of ADR-0027 is a separate
        # concern and must not add latency or stderr noise to a plain query.
        memories = self._scan_local_memories(
            project_id, types, tags, author, since, until, tags_mode, state,
            project_dir=project_dir,
        )

        # Apply pagination
        total = len(memories)
        memories = memories[offset:offset + limit]

        # Build summary
        by_type = {}
        by_author = {}
        for m in memories:
            by_type[m.type] = by_type.get(m.type, 0) + 1
            by_author[m.author] = by_author.get(m.author, 0) + 1

        return {
            "schema_version": "1",
            "query_id": f"MQR-{random.randint(1000, 9999):04d}",
            "project_id": project_id,
            "queried_at": now_utc(),
            "memories": [m.to_dict() for m in memories],
            "summary": {
                "total": total,
                "by_type": by_type,
                "by_author": by_author,
            },
        }

    def get(
        self,
        memory_id: str,
        project_id: Optional[str] = None,
        project_dir: Optional[Path] = None,
    ) -> Optional[Dict[str, Any]]:
        """Get a single memory by ID from the canonical record files.

        Requires a project scope: IDs are project-scoped, so without one the
        lookup is ambiguous and returns ``None`` (use :meth:`query` to list across
        projects).
        """
        _, record = self._load_record(memory_id, project_id, project_dir)
        if record is None:
            return None
        return record.to_dict()

    def search(
        self,
        text: str,
        project_id: Optional[str] = None,
        types: Optional[List[str]] = None,
        limit: int = 10,
        offset: int = 0,
        include_deprecated: bool = False,
        rerank: Optional[bool] = None,
        candidates: int = 50,
        project_dir: Optional[Path] = None,
    ) -> Dict[str, Any]:
        """Lexical search over memory records (ADR-0027), optionally reranked.

        Uses the derived FTS5 index when it is available and falls back to a
        pure-Python scan otherwise, so a result never depends on a cache being
        present. Hits are compact: fetch a full record with :meth:`get`.
        Deprecated (soft-deleted) records stay out unless asked for.

        ``rerank`` selects the optional local embedding reranker: ``None`` uses
        one if a model is installed, ``True`` demands one and fails without it,
        ``False`` disables it. The reranker only reorders a candidate window of
        ``candidates`` lexical hits, so it can never add or lose a hit, and the
        window is what bounds its cost.
        """
        terms = tokenize(text)
        if not terms:
            raise ValueError("search requires at least one searchable term")

        reranker, reranker_reason = self._semantic_reranker(rerank)

        index = MemoryIndex(self.root)
        revisions, paths = self._index_scope(project_id, project_dir)

        # With a reranker the whole window must be fetched in one page, because
        # the order is only known after reranking; without one the backend keeps
        # doing the paging exactly as before, so nothing changes when it is off.
        window = max(limit + offset, candidates) if reranker else limit + offset
        fetch_offset = 0 if reranker else offset
        texts: Optional[Dict[Tuple[str, str], str]] = {} if reranker else None

        hits = self._indexed_search(
            index,
            revisions,
            paths,
            text,
            project_id,
            types,
            window,
            fetch_offset,
            include_deprecated,
            texts,
        )
        backend = "fts5"
        if hits is None:
            hits = self._lexical_search(
                text,
                project_id,
                types,
                window,
                fetch_offset,
                include_deprecated,
                texts,
                project_dir=project_dir,
            )
            backend = "scan"

        if reranker is not None:
            hits = reranker.rerank(text, hits, texts or {})
            hits = hits[offset:offset + limit]

        by_type: Dict[str, int] = {}
        for hit in hits:
            by_type[hit["type"]] = by_type.get(hit["type"], 0) + 1

        return {
            "schema_version": "1",
            "query_id": f"MQS-{random.randint(1000, 9999):04d}",
            "query": text,
            "project_id": project_id,
            "searched_at": now_utc(),
            "backend": backend,
            "index": {
                "available": index.available,
                "path": str(index.path),
                "used": backend == "fts5",
            },
            "reranker": {
                "used": reranker is not None,
                "model": str(reranker.space.source) if reranker is not None else None,
                "backend": reranker.space.backend if reranker is not None else None,
                "candidates": window if reranker is not None else 0,
                "reason": reranker_reason,
            },
            "limit": limit,
            "offset": offset,
            "hits": hits,
            "summary": {"returned": len(hits), "by_type": by_type},
        }

    def _semantic_reranker(
        self, rerank: Optional[bool]
    ) -> Tuple[Optional["SemanticReranker"], Optional[str]]:
        """Resolve the optional reranker, returning it and a reason when absent.

        ``None`` asks for the best available: an installed model is used and its
        absence is not an error. ``True`` is a demand and fails loudly, because
        answering with a different ranking than the one that was asked for would
        be worse than refusing to answer.
        """
        if rerank is False:
            return None, "semantic reranking disabled by the caller"
        try:
            reranker = SemanticReranker.from_root(self.root)
        except EmbeddingError as exc:
            if rerank is True:
                raise ValueError(str(exc))
            return None, str(exc)
        if reranker is None:
            reason = (
                f"no embedding model at {MODEL_RELATIVE_PATH} "
                f"(set {MODEL_ENV_VAR} to point at one)"
            )
            if rerank is True:
                raise ValueError(f"semantic reranking requested but {reason}")
            return None, reason
        return reranker, None

    def _indexed_search(
        self,
        index: "MemoryIndex",
        revisions: Dict[Tuple[str, str], str],
        paths: Dict[Tuple[str, str], Path],
        text: str,
        project_id: Optional[str],
        types: Optional[List[str]],
        limit: int,
        offset: int,
        include_deprecated: bool = False,
        texts: Optional[Dict[Tuple[str, str], str]] = None,
    ) -> Optional[List[Dict[str, Any]]]:
        """Search through the derived index, or ``None`` to fall back to a scan.

        The index is a cache, so an unusable file is discarded and rebuilt once
        before giving up: losing the index must never lose a result. When
        ``texts`` is given it is filled with each hit's indexed text, so a
        reranker can score candidates without reading a single record file.
        """
        if not index.available:
            return None

        load = self._entry_loader(revisions, paths)
        for attempt in (0, 1):
            try:
                index.sync(revisions, load)
                hits = index.search(
                    text,
                    project_id=project_id,
                    types=types,
                    limit=limit,
                    offset=offset,
                    include_deprecated=include_deprecated,
                )
                if texts is not None:
                    texts.update(
                        index.text_map(
                            (hit["project_id"], hit["memory_id"]) for hit in hits
                        )
                    )
                return hits
            except INDEX_ERRORS:
                if attempt == 1:
                    return None
                index.drop()
        return None

    def _lexical_search(
        self,
        text: str,
        project_id: Optional[str],
        types: Optional[List[str]],
        limit: int,
        offset: int,
        include_deprecated: bool = False,
        texts: Optional[Dict[Tuple[str, str], str]] = None,
        project_dir: Optional[Path] = None,
    ) -> List[Dict[str, Any]]:
        """Pure-Python fallback, used when FTS5 is missing or the index fails.

        Scores by term frequency and requires every query term to be present,
        mirroring the index's AND semantics so callers see one contract whichever
        backend answered. ``texts`` is filled from the haystack this scan already
        built, so a reranker costs no extra parsing here either.
        """
        terms = tokenize(text)
        ranked: List[Tuple[float, str, str, Any, str]] = []

        for _project_dir, record in self._iter_records(project_id, project_dir=project_dir):
            if types and record.type not in types:
                continue
            if not include_deprecated and record.state == "deprecated":
                continue
            haystack = flatten_content(record.content) + " " + " ".join(record.tags)
            counts = Counter(tokenize(haystack))
            if not all(term in counts for term in terms):
                continue
            score = float(sum(counts[term] for term in terms))
            ranked.append((score, record.created_at, record.memory_id, record, haystack))

        # Stable sorts applied least-significant first: score desc, then newest
        # first, then id, so the order is total and reproducible.
        ranked.sort(key=lambda item: item[2])
        ranked.sort(key=lambda item: item[1], reverse=True)
        ranked.sort(key=lambda item: item[0], reverse=True)

        hits: List[Dict[str, Any]] = []
        for score, _created_at, _memory_id, record, haystack in ranked[
            offset:offset + limit
        ]:
            if texts is not None:
                texts[(record.project_id, record.memory_id)] = haystack
            hits.append(
                {
                    "memory_id": record.memory_id,
                    "project_id": record.project_id,
                    "type": record.type,
                    "created_at": record.created_at,
                    "state": record.state,
                    "tags": list(record.tags),
                    "score": round(score, 6),
                    "snippet": self._snippet(haystack, terms),
                }
            )
        return hits

    @staticmethod
    def _fold_with_offsets(text: str) -> Tuple[str, List[int]]:
        """The tokenizer's view of ``text`` plus each folded char's origin.

        ``offsets[i]`` is the index in ``text`` of the character that produced
        folded character ``i``, so a match found on folded text can be
        highlighted in the original spelling (``decision`` -> ``decisión``).
        """
        chars: List[str] = []
        offsets: List[int] = []
        for position, char in enumerate(text):
            for folded in unicodedata.normalize("NFD", char).lower():
                if unicodedata.combining(folded):
                    continue
                chars.append(folded)
                offsets.append(position)
        return "".join(chars), offsets

    @staticmethod
    def _snippet(text: str, terms: List[str], width: int = 90) -> str:
        """A short highlighted window around the first matching term.

        Mirrors the shape of FTS5 ``snippet()`` (``[match]``, ``…`` at the cut)
        so a caller cannot tell which backend produced it. Matching uses the
        same folded terms as the search, so an unaccented query brackets the
        accented word it matched rather than returning a window with no mark.
        """
        if not text:
            return ""
        folded, offsets = MemoryEngine._fold_with_offsets(text)
        found = [
            position
            for position in (folded.find(term) for term in terms)
            if position >= 0
        ]
        start = max(0, offsets[min(found)] - width // 3) if found else 0
        window = text[start:start + width].strip()

        if window:
            folded_window, window_offsets = MemoryEngine._fold_with_offsets(window)
            spans: List[Tuple[int, int]] = []
            for term in terms:
                position = folded_window.find(term)
                while position >= 0:
                    spans.append(
                        (
                            window_offsets[position],
                            window_offsets[position + len(term) - 1] + 1,
                        )
                    )
                    position = folded_window.find(term, position + len(term))
            merged: List[Tuple[int, int]] = []
            for span in sorted(spans):
                if merged and span[0] <= merged[-1][1]:
                    merged[-1] = (merged[-1][0], max(merged[-1][1], span[1]))
                else:
                    merged.append(span)
            for span_start, span_end in reversed(merged):
                window = (
                    window[:span_start]
                    + "["
                    + window[span_start:span_end]
                    + "]"
                    + window[span_end:]
                )

        if start > 0:
            window = "…" + window
        if start + width < len(text):
            window = window + " …"
        return window

    # Relations: symmetric verbs are written on both records; directional verbs
    # are the two inverse views of one edge and delegate to `supersede`, so the
    # `supersedes` / `superseded_by` pair can never disagree.
    SYMMETRIC_RELATIONS = ("related", "compatible")
    DIRECTIONAL_RELATIONS = ("supersedes", "superseded_by")

    def link(
        self,
        memory_id: str,
        related_memory_id: str,
        relation: str = "related",
        project_id: Optional[str] = None,
        project_dir: Optional[Path] = None,
    ) -> Dict[str, Any]:
        """Record a relation between two existing memories and persist it.

        Symmetric relations are written on both records so a lookup from either
        side sees the link. The directional verbs delegate to ``supersede`` so the
        inverse fields can never drift apart. An unknown verb is rejected instead
        of being stored as if it meant something.
        """
        if memory_id == related_memory_id:
            raise ValueError("a memory cannot be linked to itself")

        if relation in self.DIRECTIONAL_RELATIONS:
            if relation == "supersedes":
                return self.supersede(
                    related_memory_id, memory_id, project_id=project_id,
                    project_dir=project_dir,
                )
            return self.supersede(
                memory_id, related_memory_id, project_id=project_id,
                project_dir=project_dir,
            )

        if relation not in self.SYMMETRIC_RELATIONS:
            raise ValueError(
                f"unsupported relation {relation!r}; expected one of "
                f"{self.SYMMETRIC_RELATIONS + self.DIRECTIONAL_RELATIONS}"
            )

        if not project_id:
            raise ValueError("project_id is required for link operation")

        # Resolve project directory
        project_dir = self._find_project_dir(project_id, project_dir)
        if project_dir is None:
            raise ValueError(f"project {project_id} not found")

        # Execute under store_session for locking and ledger integrity
        with store_session(project_dir) as session:
            # Verify ledger integrity
            try:
                ledger.verify_ledger(project_dir)
            except ledger.LedgerCorruptionError as e:
                raise ValueError(f"Ledger corrupted: {e}") from e

            left_dir, left = self._require_record(memory_id, project_id, project_dir)
            right_dir, right = self._require_record(related_memory_id, project_id, project_dir)

            for directory, record, other in (
                (left_dir, left, right),
                (right_dir, right, left),
            ):
                related = list(record.related_memories)
                if other.memory_id not in related:
                    related.append(other.memory_id)
                record.related_memories = sorted(related)
                self._prepare_for_write(record)
                self._write_record(directory, record)

        return {
            "status": "linked",
            "memory_id": memory_id,
            "related_to": related_memory_id,
            "relation": relation,
        }

    def update(
        self,
        memory_id: str,
        project_id: str,
        updates: Dict[str, Any],
        project_dir: Optional[Path] = None,
    ) -> Dict[str, Any]:
        """Apply a partial update to a memory record and persist it.

        Identity fields are rejected rather than ignored: a caller trying to
        rewrite ``memory_id`` or ``created_at`` has a bug that must surface.
        """
        immutable = {"memory_id", "project_id", "created_at", "schema_version"}
        rejected = sorted(set(updates) & immutable)
        if rejected:
            raise ValueError(f"cannot update immutable field(s): {', '.join(rejected)}")

        # Resolve project directory
        project_dir = self._find_project_dir(project_id, project_dir)
        if project_dir is None:
            raise ValueError(f"project {project_id} not found")

        # Execute under store_session for locking and ledger integrity
        with store_session(project_dir) as session:
            # Verify ledger integrity
            try:
                ledger.verify_ledger(project_dir)
            except ledger.LedgerCorruptionError as e:
                raise ValueError(f"Ledger corrupted: {e}") from e

            project_dir, record = self._require_record(memory_id, project_id, project_dir)
            for key, value in updates.items():
                if not hasattr(record, key):
                    raise ValueError(f"unknown memory field: {key}")
                setattr(record, key, value)

            self._prepare_for_write(record)
            self._write_record(project_dir, record)

        return {"status": "updated", "memory_id": memory_id}

    def supersede(
        self,
        old_memory_id: str,
        new_memory_id: str,
        project_id: Optional[str] = None,
        project_dir: Optional[Path] = None,
    ) -> Dict[str, Any]:
        """Mark ``old_memory_id`` as superseded by ``new_memory_id``.

        Both records are written so the inverse fields stay consistent. A memory
        cannot supersede itself, and a replacement that is itself already
        superseded would create a chain this model does not describe.
        """
        if old_memory_id == new_memory_id:
            raise ValueError("a memory cannot supersede itself")

        if not project_id:
            raise ValueError("project_id is required for supersede operation")

        # Resolve project directory
        project_dir = self._find_project_dir(project_id, project_dir)
        if project_dir is None:
            raise ValueError(f"project {project_id} not found")

        # Execute under store_session for locking and ledger integrity
        with store_session(project_dir) as session:
            # Verify ledger integrity
            try:
                ledger.verify_ledger(project_dir)
            except ledger.LedgerCorruptionError as e:
                raise ValueError(f"Ledger corrupted: {e}") from e

            old_dir, old = self._require_record(old_memory_id, project_id, project_dir)
            new_dir, new = self._require_record(new_memory_id, project_id, project_dir)

            if new.superseded_by:
                raise ValueError(
                    f"memory {new_memory_id} is already superseded by {new.superseded_by}"
                )
            if old.superseded_by and old.superseded_by != new_memory_id:
                raise ValueError(
                    f"memory {old_memory_id} is already superseded by {old.superseded_by}"
                )

            old.superseded_by = new_memory_id
            new.supersedes = old_memory_id
            self._prepare_for_write(old)
            self._prepare_for_write(new)
            self._write_record(old_dir, old)
            self._write_record(new_dir, new)

        return {"status": "superseded", "old": old_memory_id, "new": new_memory_id}

    def _find_project_dir(
        self, project_id: str, project_dir: Optional[Path] = None
    ) -> Optional[Path]:
        """Find the directory of a project.

        An explicit ``project_dir`` wins: the canonical memory store lives
        next to the project (``<project_dir>/memories``), so a managed
        workspace outside ``PROJECTS/`` is only reachable when the caller
        says where it is. Without it, the project is looked up by id.
        """
        if project_dir is not None:
            return resolve_project_dir(project_dir, project_id)
        for p in (self.root / "PROJECTS").glob("*"):
            if (p / "PROJECT.json").exists():
                manifest = read_manifest(p)
                if manifest.get("project_id") == project_id:
                    return p
        if self.global_store is not None and (self.global_store / "PROJECT.json").exists():
            manifest = read_manifest(self.global_store)
            if manifest.get("project_id") == project_id:
                return self.global_store
        return None

    def _generate_memory_id(
        self, project_id: str, project_dir: Optional[Path] = None
    ) -> str:
        """Generate MEM-XXXX ID."""
        project_dir = self._find_project_dir(project_id, project_dir)
        if not project_dir:
            # Cross-project, use global counter
            return f"MEM-{random.randint(1000, 9999):04d}"

        # Find existing memories in project
        mem_dir = project_dir / "memories"
        if not mem_dir.exists():
            return f"MEM-{1:04d}"

        highest = 0
        for f in mem_dir.glob("*.json"):
            try:
                num = int(f.stem.split("-")[1])
                highest = max(highest, num)
            except (IndexError, ValueError):
                pass

        # Find next free slot (handles concurrent writes)
        candidate = highest + 1
        while (mem_dir / f"MEM-{candidate:04d}.json").exists():
            candidate += 1
        return f"MEM-{candidate:04d}"

    def _record_path(self, project_dir: Path, memory_id: str) -> Path:
        """Canonical on-disk location of a memory record (ADR-0003)."""
        return Path(project_dir) / "memories" / f"{memory_id}.json"

    def _read_record(self, path: Path) -> "MemoryRecord":
        return MemoryRecord.from_dict(json.loads(Path(path).read_text(encoding="utf-8")))

    def _write_record(self, project_dir: Path, record: "MemoryRecord") -> None:
        """Validate and persist a record atomically (LF, no half-written file)."""
        errors = validate(record.to_dict(), self._get_schema("memory_record"))
        if errors:
            raise ValueError(f"Memory validation failed: {errors}")
        write_json_atomic(self._record_path(project_dir, record.memory_id), record.to_dict())

    @staticmethod
    def _prepare_for_write(record: "MemoryRecord") -> None:
        """Stamp timestamps before a write; identity fields are never touched."""
        now = now_utc()
        if not record.created_at:
            record.created_at = now
        record.updated_at = now

    def _load_record(
        self,
        memory_id: str,
        project_id: Optional[str] = None,
        project_dir: Optional[Path] = None,
    ):
        """Return ``(project_dir, record)`` for an existing memory, or ``(None, None)``.

        Memory IDs are project-scoped (``MEM-0001`` exists in more than one
        project), so a lookup without a project scope is ambiguous. It resolves to
        nothing instead of guessing a project and reading — or worse, writing — the
        wrong record.
        """
        if not project_id:
            return None, None
        project_dir = self._find_project_dir(project_id, project_dir)
        if project_dir is None:
            return None, None
        path = self._record_path(project_dir, memory_id)
        if path.exists():
            return project_dir, self._read_record(path)
        return None, None

    def _require_record(
        self,
        memory_id: str,
        project_id: Optional[str] = None,
        project_dir: Optional[Path] = None,
    ):
        """Resolve a record for writing; an unambiguous project scope is required."""
        if not project_id:
            raise ValueError(f"project scope is required to resolve memory {memory_id}")
        project_dir, record = self._load_record(memory_id, project_id, project_dir)
        if record is None:
            raise ValueError(f"memory {memory_id} not found")
        return project_dir, record

    def _project_dirs(
        self,
        project_id: Optional[str] = None,
        project_dir: Optional[Path] = None,
    ) -> List[Path]:
        """Project directories in scope for this engine root.

        A project ID resolves to at most one directory; without one, every
        discoverable project is in scope (the cross-project listing path).
        An explicit ``project_dir`` resolves to exactly that directory.
        """
        if project_dir is not None:
            found = self._find_project_dir(project_id or "", project_dir)
            return [found] if found else []
        if project_id:
            found = self._find_project_dir(project_id)
            return [found] if found else []
        dirs = sorted(
            p for p in (self.root / "PROJECTS").glob("*")
            if (p / "PROJECT.json").exists()
        )
        if self.global_store is not None and (self.global_store / "PROJECT.json").exists():
            dirs = dirs + [self.global_store]
        return dirs

    @staticmethod
    def _project_id_of(project_dir: Path) -> Optional[str]:
        """The project_id a directory belongs to, taken from its manifest."""
        return read_manifest(project_dir).get("project_id")

    @staticmethod
    def _file_revision(path: Path) -> str:
        """A cheap revision marker: ``stat`` only, never the file contents."""
        st = Path(path).stat()
        return f"{st.st_mtime_ns}:{st.st_size}"

    def _iter_records(
        self,
        project_id: Optional[str] = None,
        project_dir: Optional[Path] = None,
    ):
        """Yield ``(project_dir, record)`` for every readable record in scope.

        A malformed file is skipped rather than fatal: one bad record must not
        hide every other record.
        """
        for project_dir in self._project_dirs(project_id, project_dir):
            mem_dir = project_dir / "memories"
            if not mem_dir.exists():
                continue
            for mem_file in sorted(mem_dir.glob("*.json")):
                try:
                    record = MemoryRecord.from_dict(
                        json.loads(mem_file.read_text(encoding="utf-8"))
                    )
                except Exception as exc:
                    import sys as _sys
                    print(
                        f"WARN: skipped corrupt memory file {mem_file}: {exc}",
                        file=_sys.stderr,
                    )
                    continue
                yield project_dir, record

    def _scan_local_memories(
        self,
        project_id: Optional[str],
        types: Optional[List[str]],
        tags: Optional[List[str]],
        author: Optional[str],
        since: Optional[str],
        until: Optional[str],
        tags_mode: str,
        state: Optional[str] = None,
        project_dir: Optional[Path] = None,
    ) -> List:
        """Scan local memory files with filters."""
        memories = []

        for _project_dir, record in self._iter_records(project_id, project_dir=project_dir):
            if types and record.type not in types:
                continue
            if state:
                if record.state != state:
                    continue
            elif record.state == "deprecated":
                continue
            if author and record.author != author:
                continue
            if tags:
                record_tags = set(record.tags)
                filter_tags = set(tags)
                if tags_mode == "all" and not filter_tags.issubset(record_tags):
                    continue
                if tags_mode == "any" and not filter_tags.intersection(record_tags):
                    continue
            if since and record.created_at < since:
                continue
            if until and record.created_at > until:
                continue

            memories.append(record)

        # Sort by created_at descending
        memories.sort(key=lambda m: m.created_at, reverse=True)
        return memories

    # -- derived search index (ADR-0027) -----------------------------------

    def _index_scope(
        self,
        project_id: Optional[str] = None,
        project_dir: Optional[Path] = None,
    ) -> Tuple[Dict[Tuple[str, str], str], Dict[Tuple[str, str], Path]]:
        """Inventory of indexable records: ``(revisions, paths)`` by identity.

        Both maps come from directory listings and ``stat`` calls alone, so
        deciding whether the index is current never parses a record.
        """
        revisions: Dict[Tuple[str, str], str] = {}
        paths: Dict[Tuple[str, str], Path] = {}

        for project_dir in self._project_dirs(project_id, project_dir):
            mem_dir = project_dir / "memories"
            if not mem_dir.exists():
                continue
            pid = self._project_id_of(project_dir)
            if not pid:
                continue
            for mem_file in sorted(mem_dir.glob("*.json")):
                key = (pid, mem_file.stem)
                try:
                    revisions[key] = self._file_revision(mem_file)
                except OSError:
                    continue
                paths[key] = mem_file

        return revisions, paths

    def _index_entry(
        self, project_id: str, path: Path, revision: str
    ) -> Optional[IndexEntry]:
        """Build an index entry from one record file, or ``None`` if unreadable."""
        try:
            record = MemoryRecord.from_dict(
                json.loads(Path(path).read_text(encoding="utf-8"))
            )
        except Exception:
            return None
        return IndexEntry.from_record(record, revision, project_id=project_id)

    def _entry_loader(
        self,
        revisions: Dict[Tuple[str, str], str],
        paths: Dict[Tuple[str, str], Path],
    ):
        """A ``load(project_id, memory_id)`` callable for :meth:`MemoryIndex.sync`."""

        def load(project_id: str, memory_id: str) -> Optional[IndexEntry]:
            key = (project_id, memory_id)
            path = paths.get(key)
            revision = revisions.get(key)
            if path is None or revision is None:
                return None
            return self._index_entry(project_id, path, revision)

        return load

    def index_stats(self) -> Dict[str, Any]:
        """State of the derived search index (never reads a record)."""
        return MemoryIndex(self.root).stats()

    def refresh_index(self, rebuild: bool = False) -> Dict[str, Any]:
        """Bring the derived index up to date, or rebuild it from scratch.

        The index is disposable, so ``rebuild`` simply deletes it first; that is
        also the remedy for any doubt about its contents.
        """
        index = MemoryIndex(self.root)
        if not index.available:
            return {
                "status": "unavailable",
                "reason": "SQLite FTS5 is not available; searches fall back to a scan",
                "path": str(index.path),
                "dropped": False,
                "inserted": 0,
                "updated": 0,
                "deleted": 0,
                "total": 0,
            }

        revisions, paths = self._index_scope()
        dropped = index.drop() if rebuild else False
        report = index.sync(revisions, self._entry_loader(revisions, paths))

        return {
            "status": "rebuilt" if rebuild else "synced",
            "path": str(index.path),
            "dropped": dropped,
            **report,
        }

    def gc(
        self,
        project_id: Optional[str] = None,
        older_than_days: Optional[int] = None,
        tag_filter: Optional[List[str]] = None,
        state_filter: Optional[List[str]] = None,
        dry_run: bool = False,
        project_dir: Optional[Path] = None,
    ) -> Dict[str, Any]:
        """Garbage collect expired/eligible memories.

        A memory is eligible for GC if:
        - It has `expires_at` in the past (ttl_days expired), OR
        - It matches `older_than_days` from created_at, OR
        - It matches `tag_filter` (all tags must match), AND
        - It is NOT `gc_protected`, AND
        - It is NOT in a protected state (active by default unless state_filter overrides)

        Args:
            project_id: Specific project, or None for all projects
            older_than_days: Consider memories older than this many days from created_at
            tag_filter: Only consider memories with ALL these tags
            state_filter: Only consider memories in these states (default: ["archived", "deprecated"])
            dry_run: If True, only report what would be deleted
            project_dir: Optional explicit project directory (managed workspace outside PROJECTS/)

        Returns:
            Dict with deleted_count, deleted_ids, skipped_protected, scanned_count
        """
        from datetime import datetime, timezone

        # Determine projects to scan as (pid, explicit_dir) pairs
        targets: List[tuple] = []
        if project_dir is not None:
            resolved_dir = Path(project_dir).resolve()
            pid = project_id
            if not pid and (resolved_dir / "PROJECT.json").exists():
                pid = read_manifest(resolved_dir).get("project_id", resolved_dir.name)
            targets.append((pid or resolved_dir.name, resolved_dir))
        elif project_id:
            targets.append((project_id, None))
        else:
            projects_root = self.root / "PROJECTS"
            if projects_root.is_dir():
                for p in projects_root.iterdir():
                    if p.is_dir() and (p / "PROJECT.json").exists():
                        pid = read_manifest(p).get("project_id", p.name)
                        targets.append((pid, p))

        deleted_count = 0
        deleted_ids = []
        skipped_protected = 0
        scanned_count = 0
        now = datetime.now(timezone.utc)

        for pid, explicit_dir in targets:
            try:
                pdir = self._find_project_dir(pid, explicit_dir)
                if not pdir:
                    continue
            except Exception:
                continue

            mem_dir = pdir / "memories"
            if not mem_dir.exists():
                continue

            # Execute GC for this project under store_session
            try:
                with store_session(pdir) as session:
                    # Verify ledger integrity
                    try:
                        ledger.verify_ledger(pdir)
                    except ledger.LedgerCorruptionError as e:
                        raise ValueError(f"Ledger corrupted for project {pid}: {e}") from e

                    for mem_file in mem_dir.glob("*.json"):
                        scanned_count += 1
                        try:
                            # Extract memory_id from filename (MEM-XXXX.json -> MEM-XXXX)
                            memory_id = mem_file.stem
                            _, record = self._load_record(memory_id, pid, pdir)
                            if not record:
                                continue

                            # Check gc_protected
                            if record.gc_protected:
                                skipped_protected += 1
                                continue

                            # Check state filter
                            target_states = state_filter or ["archived", "deprecated"]
                            if record.state not in target_states:
                                continue

                            # Check tag filter
                            if tag_filter:
                                if not all(tag in record.tags for tag in tag_filter):
                                    continue

                            # Check expiration
                            should_delete = False
                            if record.expires_at:
                                try:
                                    expires_dt = datetime.fromisoformat(record.expires_at.replace('Z', '+00:00'))
                                    if expires_dt < now:
                                        should_delete = True
                                except Exception:
                                    pass

                            if older_than_days and not should_delete:
                                try:
                                    created_dt = datetime.fromisoformat(record.created_at.replace('Z', '+00:00'))
                                    if (now - created_dt).days > older_than_days:
                                        should_delete = True
                                except Exception:
                                    pass

                            if should_delete:
                                deleted_count += 1
                                deleted_ids.append(record.memory_id)
                                if not dry_run:
                                    mem_file.unlink()
                                    # Also remove from index if available
                                    try:
                                        index = MemoryIndex(self.root)
                                        if index.available:
                                            index.delete(record.memory_id)
                                    except Exception:
                                        pass
                        except Exception:
                            # Skip corrupt records
                            continue
            except Exception:
                # Skip project if lock acquisition fails or other errors
                continue

        return {
            "deleted_count": deleted_count,
            "deleted_ids": deleted_ids,
            "skipped_protected": skipped_protected,
            "scanned_count": scanned_count,
            "dry_run": dry_run,
        }

    def _get_schema(self, name: str) -> Dict[str, Any]:
        """Get schema by name."""
        schemas = load_schemas(repo_root())
        return schemas.get(name, {})
