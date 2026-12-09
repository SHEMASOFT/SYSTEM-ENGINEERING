"""Hermetic tests for the P3.1 Phase 1 memory identity primitives.

Covered contract:

  - canonical JSON: sorted keys, compact ASCII output, strict reads;
  - confidence normalization (``None``, native numbers, ``-0.0``, limits);
  - ``content_hash`` and fingerprint v1, including excluded audit fields;
  - ``operation.v1`` / ``audit.v1`` schemas and the completed-operation
    identity consistency check.

Hermetic by construction: every assertion calls pure functions or a temporary
directory. No engine, CLI, MCP server, real store or network is used.
"""

from __future__ import annotations

import hashlib
import math
import os
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import support  # noqa: E402

from se_core.memory.canonical import (  # noqa: E402
    CanonicalJSONError,
    canonical_dumps,
    canonical_loads,
)
from se_core.memory.confidence import (  # noqa: E402
    ConfidenceError,
    normalize_confidence,
)
from se_core.memory.contracts import (  # noqa: E402
    validate_audit_v1,
    validate_operation_v1,
)
from se_core.memory.fingerprint import (  # noqa: E402
    EXCLUDED_FIELDS,
    FINGERPRINT_VERSION,
    INCLUDED_FIELDS,
    FingerprintError,
    build_fingerprint_v1,
    content_hash,
    fingerprint_digest,
)
from se_core.schemas import check_schema, validate  # noqa: E402

HASH_A = "a" * 64
HASH_B = "b" * 64
TS = "2024-01-01T00:00:00Z"


def _source(**overrides):
    """A record-like source with every fingerprint-excluded field present."""
    source = {
        "project_id": "PRJ-TEST",
        "type": "decision",
        "content_hash": HASH_A,
        "author": "alice",
        "source": "unit-test",
        "memory_id": "MEM-0001",
        "schema_version": "1",
        "created_at": TS,
        "updated_at": TS,
        "expires_at": None,
        "supersedes": None,
        "superseded_by": None,
        "topic_key": "topic",
    }
    source.update(overrides)
    return source


def _operation(**overrides):
    operation = {
        "schema": "operation.v1",
        "kind": "memory.operation",
        "state": "pending",
        "project_id": "PRJ-TEST",
        "operation_id": "op-2024-0001",
        "tipo_operacion": "add",
        "type": "decision",
        "memory_id_reserved": "MEM-0001",
        "content_hash": HASH_A,
        "fingerprint": HASH_B,
        "fingerprint_version": 1,
        "author": "alice",
        "source": "unit-test",
        "timestamp": TS,
    }
    operation.update(overrides)
    return operation


def _audit(**overrides):
    audit = {
        "schema": "audit.v1",
        "kind": "memory.audit",
        "event": "hash_mismatch",
        "project_id": "PRJ-TEST",
        "operation_id": "op-2024-0001",
        "memory_id_reserved": "MEM-0001",
        "motivo": "stored hash does not match the expected one",
        "expected_hash": HASH_A,
        "persisted_hash": HASH_B,
        "record_path": "MEMORY/PRJ-TEST/MEM-0001.json",
        "timestamp": TS,
    }
    audit.update(overrides)
    return audit


class CanonicalJSONTests(unittest.TestCase):
    def test_deterministic_output_for_equivalent_mappings(self):
        first = {"z": 1, "a": {"d": [1, 2], "c": True}}
        second = {"a": {"c": True, "d": [1, 2]}, "z": 1}
        self.assertEqual(canonical_dumps(first), canonical_dumps(second))
        self.assertEqual(
            canonical_dumps(first), '{"a":{"c":true,"d":[1,2]},"z":1}'
        )

    def test_ascii_output_and_compact_separators(self):
        self.assertEqual(canonical_dumps({"name": "ñandú"}), '{"name":"\\u00f1and\\u00fa"}')
        self.assertEqual(canonical_dumps({"a": 1, "b": 2}), '{"a":1,"b":2}')

    def test_round_trip_preserves_json_types(self):
        payload = {
            "i": 1,
            "f": 1.0,
            "b": True,
            "n": None,
            "s": "x",
            "a": [1, {"k": "v"}],
        }
        restored = canonical_loads(canonical_dumps(payload))
        self.assertEqual(restored, payload)
        self.assertIs(type(restored["i"]), int)
        self.assertIs(type(restored["f"]), float)
        self.assertIs(type(restored["b"]), bool)

    def test_int_and_float_are_not_interchangeable(self):
        self.assertEqual(canonical_dumps({"v": 1}), '{"v":1}')
        self.assertEqual(canonical_dumps({"v": 1.0}), '{"v":1.0}')
        self.assertNotEqual(
            canonical_dumps({"v": 1}), canonical_dumps({"v": 1.0})
        )
        self.assertIs(type(canonical_loads('{"v":1}')["v"]), int)
        self.assertIs(type(canonical_loads('{"v":1.0}')["v"]), float)

    def test_array_order_and_duplicates_are_preserved(self):
        payload = {"values": [3, 1, 3, 1]}
        self.assertEqual(canonical_dumps(payload), '{"values":[3,1,3,1]}')
        self.assertEqual(canonical_loads(canonical_dumps(payload)), payload)

    def test_no_unicode_normalization(self):
        composed = "\u00e9"
        decomposed = "e\u0301"
        self.assertNotEqual(composed, decomposed)
        self.assertNotEqual(
            canonical_dumps({"s": composed}), canonical_dumps({"s": decomposed})
        )
        restored = canonical_loads(canonical_dumps({"s": decomposed}))
        self.assertEqual(restored["s"], decomposed)

    def test_rejects_non_finite_numbers_on_dump(self):
        for value in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=value):
                with self.assertRaises(CanonicalJSONError):
                    canonical_dumps({"value": value})

    def test_rejects_non_finite_literals_on_load(self):
        for text in (
            '{"value":NaN}',
            '{"value":Infinity}',
            '{"value":-Infinity}',
        ):
            with self.subTest(text=text):
                with self.assertRaises(CanonicalJSONError):
                    canonical_loads(text)

    def test_rejects_duplicate_keys(self):
        with self.assertRaises(CanonicalJSONError):
            canonical_loads('{"a":1,"a":2}')
        with self.assertRaises(CanonicalJSONError):
            canonical_loads('{"outer":{"a":1,"a":2}}')

    def test_rejects_non_string_object_keys(self):
        for key in (1, 1.5, True, None):
            with self.subTest(key=key):
                with self.assertRaises(CanonicalJSONError):
                    canonical_dumps({key: "value"})

    def test_rejects_circular_containers(self):
        cycle = []
        cycle.append(cycle)
        with self.assertRaises(CanonicalJSONError):
            canonical_dumps(cycle)

    def test_rejects_invalid_json_text(self):
        with self.assertRaises(CanonicalJSONError):
            canonical_loads("{")
        with self.assertRaises(CanonicalJSONError):
            canonical_loads("not json")


class ConfidenceTests(unittest.TestCase):
    def test_none_uses_the_schema_default(self):
        self.assertEqual(normalize_confidence(None), 1.0)
        self.assertIs(type(normalize_confidence(None)), float)

    def test_accepts_native_numbers_and_returns_float(self):
        for value, expected in ((0, 0.0), (1, 1.0), (0.25, 0.25), (1.0, 1.0)):
            with self.subTest(value=value):
                result = normalize_confidence(value)
                self.assertIs(type(result), float)
                self.assertEqual(result, expected)

    def test_negative_zero_is_normalized_to_positive_zero(self):
        result = normalize_confidence(-0.0)
        self.assertEqual(result, 0.0)
        self.assertEqual(math.copysign(1.0, result), 1.0)

    def test_rejects_bools_even_though_bool_is_an_int_subclass(self):
        for value in (True, False):
            with self.subTest(value=value):
                with self.assertRaises(ConfidenceError):
                    normalize_confidence(value)

    def test_rejects_strings_and_non_native_number_types(self):
        for value in ("0.5", b"0.5", Decimal("0.5"), object()):
            with self.subTest(value=type(value).__name__):
                with self.assertRaises(ConfidenceError):
                    normalize_confidence(value)

    def test_rejects_non_finite_floats(self):
        for value in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=value):
                with self.assertRaises(ConfidenceError):
                    normalize_confidence(value)

    def test_rejects_out_of_range_values(self):
        for value in (-0.0001, 1.0001, -1, 2):
            with self.subTest(value=value):
                with self.assertRaises(ConfidenceError):
                    normalize_confidence(value)

    def test_rejects_enormous_integers_without_overflow(self):
        for value in (10 ** 10000, -(10 ** 10000)):
            with self.subTest(sign="positive" if value > 0 else "negative"):
                with self.assertRaises(ConfidenceError):
                    normalize_confidence(value)


class FingerprintTests(unittest.TestCase):
    def test_field_sets_are_exact_and_disjoint(self):
        expected_included = (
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
        expected_excluded = (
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
        self.assertEqual(INCLUDED_FIELDS, expected_included)
        self.assertEqual(EXCLUDED_FIELDS, expected_excluded)
        self.assertFalse(set(INCLUDED_FIELDS) & set(EXCLUDED_FIELDS))
        self.assertEqual(FINGERPRINT_VERSION, 1)

    def test_build_applies_record_defaults_and_exact_shape(self):
        fingerprint = build_fingerprint_v1(_source())
        self.assertEqual(set(fingerprint), set(INCLUDED_FIELDS))
        self.assertEqual(fingerprint["fingerprint_version"], 1)
        self.assertEqual(fingerprint["tipo_operacion"], "add")
        self.assertEqual(fingerprint["scope"], "project")
        self.assertEqual(fingerprint["tags"], [])
        self.assertEqual(fingerprint["related_memories"], [])
        self.assertEqual(fingerprint["metadata"], {})
        self.assertIsNone(fingerprint["review_after"])
        self.assertEqual(fingerprint["state"], "active")
        self.assertEqual(fingerprint["confidence"], 1.0)
        self.assertIsNone(fingerprint["ttl_days"])
        self.assertIs(fingerprint["gc_protected"], False)
        self.assertEqual(fingerprint["revision_count"], 0)
        self.assertEqual(fingerprint["duplicate_count"], 0)
        self.assertIsNone(fingerprint["last_seen_at"])

    def test_equivalent_requests_have_equal_fingerprints(self):
        omitted = _source()
        explicit = _source(
            fingerprint_version=1,
            tipo_operacion="add",
            scope="project",
            tags=[],
            related_memories=[],
            metadata={},
            review_after=None,
            state="active",
            confidence=1.0,
            ttl_days=None,
            gc_protected=False,
            revision_count=0,
            duplicate_count=0,
            last_seen_at=None,
        )
        reversed_order = {key: explicit[key] for key in reversed(list(explicit))}
        first = build_fingerprint_v1(omitted)
        second = build_fingerprint_v1(explicit)
        third = build_fingerprint_v1(reversed_order)
        self.assertEqual(first, second)
        self.assertEqual(first, third)
        self.assertEqual(fingerprint_digest(first), fingerprint_digest(second))

    def test_author_and_source_do_not_change_the_fingerprint(self):
        base = build_fingerprint_v1(_source())
        changed = build_fingerprint_v1(
            _source(author="bob", source="another-tool")
        )
        self.assertEqual(base, changed)
        self.assertEqual(fingerprint_digest(base), fingerprint_digest(changed))

    def test_every_excluded_field_is_ignored(self):
        base_digest = fingerprint_digest(build_fingerprint_v1(_source()))
        for field in EXCLUDED_FIELDS:
            with self.subTest(field=field):
                candidate = build_fingerprint_v1(_source(**{field: "changed"}))
                self.assertEqual(fingerprint_digest(candidate), base_digest)

    def test_each_included_field_changes_the_fingerprint(self):
        base_digest = fingerprint_digest(build_fingerprint_v1(_source()))
        changes = {
            "project_id": "PRJ-OTHER",
            "type": "architecture",
            "content_hash": HASH_B,
            "scope": "global",
            "tags": ["tag"],
            "related_memories": ["MEM-0002"],
            "metadata": {"key": "value"},
            "review_after": "2024-02-01T00:00:00Z",
            "state": "archived",
            "confidence": 0.5,
            "ttl_days": 30,
            "gc_protected": True,
            "revision_count": 1,
            "duplicate_count": 1,
            "last_seen_at": "2024-02-01T00:00:00Z",
        }
        for field, value in changes.items():
            with self.subTest(field=field):
                candidate = build_fingerprint_v1(_source(**{field: value}))
                self.assertNotEqual(
                    fingerprint_digest(candidate),
                    base_digest,
                    "included field %s did not change the fingerprint" % field,
                )

    def test_tag_order_and_duplicates_are_identity_significant(self):
        first = build_fingerprint_v1(_source(tags=["b", "a", "a"]))
        second = build_fingerprint_v1(_source(tags=["a", "b", "a"]))
        self.assertEqual(first["tags"], ["b", "a", "a"])
        self.assertNotEqual(fingerprint_digest(first), fingerprint_digest(second))

    def test_confidence_is_normalized_inside_the_fingerprint(self):
        self.assertEqual(
            build_fingerprint_v1(_source(confidence=None))["confidence"], 1.0
        )
        negative_zero = build_fingerprint_v1(_source(confidence=-0.0))[
            "confidence"
        ]
        self.assertEqual(negative_zero, 0.0)
        self.assertEqual(math.copysign(1.0, negative_zero), 1.0)

    def test_content_hash_is_the_canonical_sha256(self):
        value = {"b": [2, 1], "a": "ñandú"}
        expected = hashlib.sha256(canonical_dumps(value).encode("utf-8")).hexdigest()
        self.assertEqual(content_hash(value), expected)
        self.assertEqual(content_hash(value), content_hash({"a": "ñandú", "b": [2, 1]}))
        self.assertNotEqual(
            content_hash(value), content_hash({"a": "ñandú", "b": [1, 2]})
        )
        self.assertRegex(content_hash(value), r"^[0-9a-f]{64}$")

    def test_fingerprint_digest_requires_the_exact_v1_shape(self):
        fingerprint = build_fingerprint_v1(_source())
        self.assertRegex(fingerprint_digest(fingerprint), r"^[0-9a-f]{64}$")
        with self.assertRaises(FingerprintError):
            fingerprint_digest({**fingerprint, "extra": 1})
        with self.assertRaises(FingerprintError):
            fingerprint_digest(
                {key: value for key, value in fingerprint.items() if key != "tags"}
            )
        with self.assertRaises(FingerprintError):
            fingerprint_digest({**fingerprint, "fingerprint_version": 2})
        with self.assertRaises(FingerprintError):
            fingerprint_digest({**fingerprint, "fingerprint_version": True})

    def test_fingerprint_digest_rejects_unsupported_tipo_operacion(self):
        fingerprint = build_fingerprint_v1(_source())
        self.assertRegex(
            fingerprint_digest({**fingerprint, "tipo_operacion": "add"}),
            r"^[0-9a-f]{64}$",
        )
        for value in ("update", "delete", "", None):
            with self.subTest(value=value):
                with self.assertRaises(FingerprintError):
                    fingerprint_digest({**fingerprint, "tipo_operacion": value})

    def test_fingerprint_digest_normalizes_confidence_representation(self):
        zero = build_fingerprint_v1(_source(confidence=0))
        self.assertEqual(zero["confidence"], 0.0)
        self.assertEqual(
            fingerprint_digest(zero),
            fingerprint_digest({**zero, "confidence": 0}),
        )
        self.assertEqual(
            fingerprint_digest(zero),
            fingerprint_digest({**zero, "confidence": 0.0}),
        )
        self.assertEqual(
            fingerprint_digest(zero),
            fingerprint_digest({**zero, "confidence": -0.0}),
        )
        one = build_fingerprint_v1(_source(confidence=1))
        self.assertEqual(
            fingerprint_digest(one),
            fingerprint_digest({**one, "confidence": 1}),
        )
        self.assertEqual(
            fingerprint_digest(one),
            fingerprint_digest({**one, "confidence": 1.0}),
        )

    def test_fingerprint_digest_rejects_invalid_confidence(self):
        fingerprint = build_fingerprint_v1(_source())
        for value in (True, False, 1.5, -0.1, "0.5", float("nan"), float("inf")):
            with self.subTest(value=repr(value)):
                with self.assertRaises(FingerprintError):
                    fingerprint_digest({**fingerprint, "confidence": value})

    def test_build_rejects_invalid_sources(self):
        missing_content_hash = _source()
        missing_content_hash.pop("content_hash")
        missing_project = _source()
        missing_project.pop("project_id")
        invalid = (
            [],
            missing_content_hash,
            missing_project,
            _source(project_id=""),
            _source(content_hash="A" * 64),
            _source(fingerprint_version=2),
            _source(fingerprint_version=True),
            _source(tipo_operacion="update"),
            _source(tags="not-a-list"),
            _source(tags=["ok", 1]),
            _source(metadata=[]),
            _source(metadata={"bad": float("nan")}),
            _source(confidence=True),
            _source(gc_protected=0),
            _source(revision_count=-1),
            _source(duplicate_count=True),
            _source(ttl_days=0),
            _source(state=3),
        )
        for candidate in invalid:
            with self.subTest(candidate=repr(candidate)[:60]):
                with self.assertRaises(FingerprintError):
                    build_fingerprint_v1(candidate)

    def test_build_rejects_unknown_and_misspelled_source_fields(self):
        for key in ("tag", "relatd_memories", "unknown_field", "content"):
            with self.subTest(key=key):
                with self.assertRaises(FingerprintError):
                    build_fingerprint_v1(_source(**{key: ["x"]}))

    def test_build_rejects_unsupported_tipo_operacion(self):
        for value in ("update", "delete", "", None):
            with self.subTest(value=value):
                with self.assertRaises(FingerprintError):
                    build_fingerprint_v1(_source(tipo_operacion=value))

    def test_build_rejects_invalid_vocabulary(self):
        cases = (
            ("type", "not-a-type"),
            ("scope", "anywhere"),
            ("state", "pending"),
        )
        for field, value in cases:
            with self.subTest(field=field, value=value):
                with self.assertRaises(FingerprintError):
                    build_fingerprint_v1(_source(**{field: value}))

    def test_build_accepts_the_canonical_vocabulary(self):
        record = support.schemas()["memory_record"]["properties"]
        for memory_type in record["type"]["enum"]:
            with self.subTest(type=memory_type):
                fingerprint = build_fingerprint_v1(_source(type=memory_type))
                self.assertEqual(fingerprint["type"], memory_type)
        for scope in record["scope"]["enum"]:
            with self.subTest(scope=scope):
                fingerprint = build_fingerprint_v1(_source(scope=scope))
                self.assertEqual(fingerprint["scope"], scope)
        for state in record["state"]["enum"]:
            with self.subTest(state=state):
                fingerprint = build_fingerprint_v1(_source(state=state))
                self.assertEqual(fingerprint["state"], state)


class OperationSchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schemas = support.schemas()
        cls.schema = cls.schemas["memory_operation_v1"]
        check_schema(cls.schema)

    def test_pending_operation_is_valid(self):
        pending = _operation()
        self.assertEqual(validate(pending, self.schema), [])
        self.assertEqual(validate_operation_v1(pending, self.schema), [])

    def test_completed_operation_with_matching_id_is_valid(self):
        completed = _operation(state="completed", memory_id="MEM-0001")
        self.assertEqual(validate(completed, self.schema), [])
        self.assertEqual(validate_operation_v1(completed, self.schema), [])

    def test_state_controls_memory_id_presence(self):
        completed_without_id = _operation(state="completed")
        pending_with_id = _operation(memory_id="MEM-0001")
        self.assertTrue(validate(completed_without_id, self.schema))
        self.assertTrue(validate(pending_with_id, self.schema))

    def test_completed_operation_requires_the_reserved_id(self):
        mismatch = _operation(state="completed", memory_id="MEM-9999")
        self.assertEqual(validate(mismatch, self.schema), [])
        errors = validate_operation_v1(mismatch, self.schema)
        self.assertTrue(any("memory_id" in error for error in errors), errors)

    def test_invalid_fields_are_rejected(self):
        cases = (
            {"schema": "operation.v2"},
            {"kind": "memory.audit"},
            {"state": "unknown"},
            {"project_id": "PRJ-"},
            {"operation_id": "-bad"},
            {"operation_id": "x" * 129},
            {"tipo_operacion": "update"},
            {"type": "unknown"},
            {"memory_id_reserved": "MEM-1"},
            {"content_hash": "A" * 64},
            {"fingerprint": "not-hex"},
            {"fingerprint_version": 2},
            {"timestamp": "not-a-date"},
            {"unexpected": True},
        )
        for overrides in cases:
            with self.subTest(overrides=overrides):
                self.assertTrue(validate(_operation(**overrides), self.schema))

    def test_missing_required_field_and_malformed_structure_are_rejected(self):
        missing = _operation()
        missing.pop("fingerprint")
        self.assertTrue(validate(missing, self.schema))
        for malformed in ([], "operation.v1", None):
            with self.subTest(malformed=malformed):
                self.assertTrue(validate(malformed, self.schema))

    def test_schema_declares_the_expected_identity(self):
        self.assertEqual(self.schema["$id"], "https://schemas.system-engineering.local/memory/operation.v1.schema.json")
        self.assertIn("memory_operation_v1", self.schemas)


class AuditSchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schemas = support.schemas()
        cls.schema = cls.schemas["memory_audit_v1"]
        check_schema(cls.schema)

    def test_valid_events_are_accepted(self):
        cases = (
            _audit(),
            _audit(event="record_mismatch", mismatch_field="content_hash"),
            _audit(event="operation_failed", exception_type="RuntimeError"),
        )
        for case in cases:
            with self.subTest(event=case["event"]):
                self.assertEqual(validate(case, self.schema), [])
                self.assertEqual(validate_audit_v1(case, self.schema), [])

    def test_hash_mismatch_requires_both_hashes(self):
        for field in ("expected_hash", "persisted_hash"):
            candidate = _audit()
            candidate.pop(field)
            with self.subTest(field=field):
                self.assertTrue(validate(candidate, self.schema))

    def test_record_mismatch_requires_the_mismatched_field(self):
        candidate = _audit(event="record_mismatch")
        self.assertTrue(validate(candidate, self.schema))
        candidate["mismatch_field"] = "content_hash"
        self.assertEqual(validate(candidate, self.schema), [])

    def test_record_mismatch_rejects_empty_mismatch_field(self):
        empty = _audit(event="record_mismatch", mismatch_field="")
        self.assertTrue(validate(empty, self.schema))
        self.assertTrue(validate_audit_v1(empty, self.schema))
        named = _audit(event="record_mismatch", mismatch_field="content_hash")
        self.assertEqual(validate(named, self.schema), [])

    def test_content_and_transcripts_are_not_allowed(self):
        for extra in ("content", "transcript", "payload"):
            candidate = _audit()
            candidate[extra] = {"text": "secret"}
            with self.subTest(extra=extra):
                self.assertTrue(validate(candidate, self.schema))

    def test_invalid_fields_and_malformed_structures_are_rejected(self):
        cases = (
            {"schema": "audit.v2"},
            {"kind": "memory.operation"},
            {"event": "unknown"},
            {"project_id": "PRJ-"},
            {"operation_id": "-bad"},
            {"memory_id_reserved": "MEM-1"},
            {"motivo": ""},
            {"expected_hash": "A" * 64},
            {"timestamp": "not-a-date"},
        )
        for overrides in cases:
            with self.subTest(overrides=overrides):
                self.assertTrue(validate(_audit(**overrides), self.schema))
        for malformed in ([], "audit.v1", None):
            with self.subTest(malformed=malformed):
                self.assertTrue(validate(malformed, self.schema))

    def test_schema_declares_the_expected_identity(self):
        self.assertEqual(self.schema["$id"], "https://schemas.system-engineering.local/memory/audit.v1.schema.json")
        self.assertIn("memory_audit_v1", self.schemas)


class StoreIsolationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schemas = support.schemas()

    def _exercise_primitives(self):
        source = _source()
        payload = canonical_loads(canonical_dumps({"a": [1, 2], "b": "ñ"}))
        self.assertEqual(payload["a"], [1, 2])
        self.assertEqual(normalize_confidence(None), 1.0)
        digest = content_hash({"content": "x"})
        self.assertEqual(len(digest), 64)
        fingerprint = build_fingerprint_v1(source)
        self.assertEqual(len(fingerprint_digest(fingerprint)), 64)
        operation = _operation(state="completed", memory_id="MEM-0001")
        self.assertEqual(
            validate_operation_v1(operation, self.schemas["memory_operation_v1"]),
            [],
        )
        self.assertEqual(
            validate_audit_v1(_audit(), self.schemas["memory_audit_v1"]), []
        )

    def test_primitives_create_no_files_in_a_fake_store(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            memory_dir = root / "MEMORY"
            se_memory_dir = root / ".se" / "memory"
            memory_dir.mkdir()
            se_memory_dir.mkdir(parents=True)
            before = sorted(
                path.relative_to(root).as_posix() for path in root.rglob("*")
            )
            previous_cwd = os.getcwd()
            try:
                os.chdir(root)
                self._exercise_primitives()
            finally:
                os.chdir(previous_cwd)
            after = sorted(
                path.relative_to(root).as_posix() for path in root.rglob("*")
            )
            self.assertEqual(before, after)
            self.assertEqual(list(memory_dir.iterdir()), [])
            self.assertEqual(list(se_memory_dir.iterdir()), [])

    def test_repository_store_paths_are_not_created_by_the_tests(self):
        paths = (
            support.REPO_ROOT / "MEMORY",
            support.REPO_ROOT / ".se" / "memory",
        )
        before = tuple(path.exists() for path in paths)
        self._exercise_primitives()
        self.assertEqual(tuple(path.exists() for path in paths), before)


if __name__ == "__main__":
    unittest.main()
