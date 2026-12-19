"""Lightweight native Python CodeGraph engine with optional CodeGraph MCP bridge.

Provides deterministic AST-based module/symbol/dependency graphs with zero
external toolchain requirements (no Rust/cargo needed), plus impact-radius
queries for token-budgeted ``ContextEnvelope`` injection and ``SE-CONSOLE``
visualization.
"""

from __future__ import annotations

import ast
import shutil
from collections import deque
from pathlib import Path
from typing import Any

SKIP_DIRS = frozenset({
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "node_modules",
    ".pytest_cache",
    ".mypy_cache",
    "dist",
    "build",
    ".opencode",
    ".agents",
    ".claude",
    ".codex",
    ".dsh",
    ".pi",
    ".hermes",
    ".se",
    ".workflows",
})


def codegraph_mcp_available() -> bool:
    """Return True if the optional Rust ``codegraph-mcp`` binary is on PATH."""
    return shutil.which("codegraph-mcp") is not None


def _module_id_for(rel_path: Path) -> str:
    parts = list(rel_path.with_suffix("").parts)
    if parts and parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts) if parts else rel_path.stem


def _extract_file_info(py_file: Path, root: Path) -> dict[str, Any] | None:
    try:
        source = py_file.read_text(encoding="utf-8", errors="ignore")
        tree = ast.parse(source, filename=str(py_file))
    except SyntaxError:
        return None

    rel = py_file.relative_to(root)
    mod_id = _module_id_for(rel)
    classes: list[str] = []
    functions: list[str] = []
    imports: list[str] = []

    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            classes.append(node.name)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            functions.append(node.name)

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(alias.name)
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imports.append(node.module)
                for alias in node.names:
                    if alias.name != "*":
                        imports.append(f"{node.module}.{alias.name}")
            elif node.level > 0:
                # Relative import: resolve against parent package
                parent_parts = mod_id.split(".")[: -node.level] if node.level <= len(mod_id.split(".")) else []
                for alias in node.names:
                    candidate = ".".join(parent_parts + [alias.name]) if parent_parts else alias.name
                    imports.append(candidate)

    return {
        "id": mod_id,
        "path": rel.as_posix(),
        "language": "python",
        "classes": classes,
        "functions": functions,
        "imports": sorted(set(imports)),
    }


_SUPPORTED_EXTS: dict[str, str] = {
    ".py": "python",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".js": "javascript",
    ".jsx": "javascript",
    ".mjs": "javascript",
    ".go": "go",
    ".sql": "sql",
}


def _extract_ts_js_info(src_file: Path, root: Path, lang: str) -> dict[str, Any]:
    import re as _re

    text = src_file.read_text(encoding="utf-8", errors="ignore")
    rel = src_file.relative_to(root)
    mod_id = _module_id_for(rel)
    parent = rel.parent

    classes = _re.findall(r"\b(?:class|interface)\s+([A-Za-z_][A-Za-z0-9_]*)", text)
    functions = _re.findall(r"\bfunction\s+([A-Za-z_][A-Za-z0-9_]*)", text)
    raw_imports = _re.findall(r"""(?:from\s+|require\(\s*|import\s+)['"]([^'"]+)['"]""", text)

    imports: list[str] = []
    for imp in raw_imports:
        if imp.startswith("."):
            resolved = (parent / imp).as_posix()
            # Normalize relative segments cleanly
            parts: list[str] = []
            for seg in resolved.split("/"):
                if seg in ("", "."):
                    continue
                if seg == ".." and parts:
                    parts.pop()
                elif seg != "..":
                    parts.append(seg)
            if parts:
                imports.append(".".join(parts))
        else:
            imports.append(imp.replace("/", "."))

    return {
        "id": mod_id,
        "path": rel.as_posix(),
        "language": lang,
        "classes": sorted(set(classes)),
        "functions": sorted(set(functions)),
        "imports": sorted(set(imports)),
    }


def _extract_go_info(src_file: Path, root: Path) -> dict[str, Any]:
    import re as _re

    text = src_file.read_text(encoding="utf-8", errors="ignore")
    rel = src_file.relative_to(root)
    mod_id = _module_id_for(rel)

    classes = _re.findall(r"\btype\s+([A-Za-z_][A-Za-z0-9_]*)\s+(?:struct|interface)\b", text)
    functions = _re.findall(r"\bfunc\s+(?:\([^)]*\)\s*)?([A-Za-z_][A-Za-z0-9_]*)\s*\(", text)
    imports: list[str] = []
    for single in _re.findall(r'^\s*import\s+(?:[A-Za-z_][A-Za-z0-9_]*\s+)?"([^"]+)"', text, flags=_re.MULTILINE):
        imports.append(single.replace("/", "."))
    for block in _re.findall(r"import\s*\((.*?)\)", text, flags=_re.DOTALL):
        for imp in _re.findall(r'"([^"]+)"', block):
            imports.append(imp.replace("/", "."))

    return {
        "id": mod_id,
        "path": rel.as_posix(),
        "language": "go",
        "classes": sorted(set(classes)),
        "functions": sorted(set(functions)),
        "imports": sorted(set(imports)),
    }


def _extract_sql_info(src_file: Path, root: Path) -> dict[str, Any]:
    import re as _re

    text = src_file.read_text(encoding="utf-8", errors="ignore")
    rel = src_file.relative_to(root)
    mod_id = _module_id_for(rel)

    tables = _re.findall(r"\bCREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?([A-Za-z_][A-Za-z0-9_\.]*)", text, flags=_re.IGNORECASE)
    refs = _re.findall(r"\b(?:REFERENCES|FROM|JOIN|ALTER\s+TABLE)\s+([A-Za-z_][A-Za-z0-9_\.]*)", text, flags=_re.IGNORECASE)
    own_tables = {t.lower().split(".")[-1] for t in tables}
    imports = sorted({f"sql:{r.lower().split('.')[-1]}" for r in refs if r.lower().split(".")[-1] not in own_tables})

    return {
        "id": mod_id,
        "path": rel.as_posix(),
        "language": "sql",
        "classes": sorted(set(tables)),
        "functions": [],
        "imports": imports,
    }


def build_project_graph(project_dir: Path | str, *, max_files: int = 250) -> dict[str, Any]:
    """Build a deterministic multi-language dependency graph (Python, TS/JS, Go, SQL)."""
    root = Path(project_dir).resolve()
    nodes: dict[str, dict[str, Any]] = {}
    scanned = 0
    lang_counts: dict[str, int] = {}

    if root.exists() and root.is_dir():
        source_files: list[Path] = []
        for path in sorted(root.rglob("*")):
            if not path.is_file():
                continue
            ext = path.suffix.lower()
            if ext not in _SUPPORTED_EXTS:
                continue
            if any(part in SKIP_DIRS for part in path.relative_to(root).parts):
                continue
            source_files.append(path)
            if len(source_files) >= max_files:
                break

        for src_file in source_files:
            lang = _SUPPORTED_EXTS[src_file.suffix.lower()]
            if lang == "python":
                info = _extract_file_info(src_file, root)
            elif lang in ("typescript", "javascript"):
                info = _extract_ts_js_info(src_file, root, lang)
            elif lang == "go":
                info = _extract_go_info(src_file, root)
            else:
                info = _extract_sql_info(src_file, root)
            if info is None:
                continue
            nodes[info["id"]] = info
            lang_counts[lang] = lang_counts.get(lang, 0) + 1
            scanned += 1

    # Map SQL tables to their defining SQL module for cross-file SQL references
    sql_table_owner: dict[str, str] = {}
    for mod_id, info in nodes.items():
        if info.get("language") == "sql":
            for tbl in info.get("classes", []):
                sql_table_owner[f"sql:{tbl.lower().split('.')[-1]}"] = mod_id

    # Resolve internal edges where an import matches a known module ID, suffix, or SQL table
    module_ids = set(nodes.keys())
    edges: list[dict[str, str]] = []
    seen_edges: set[tuple[str, str]] = set()
    for mod_id, info in sorted(nodes.items()):
        for imp in info["imports"]:
            target = None
            kind = "imports"
            if imp.startswith("sql:") and imp in sql_table_owner:
                target = sql_table_owner[imp]
                kind = "references"
            elif imp in module_ids:
                target = imp
            else:
                for candidate in module_ids:
                    if candidate == imp or candidate.endswith("." + imp) or imp.endswith("." + candidate):
                        target = candidate
                        break
            if target and target != mod_id and (mod_id, target) not in seen_edges:
                seen_edges.add((mod_id, target))
                edges.append({"source": mod_id, "target": target, "kind": kind})

    return {
        "schema": "se.codegraph/1",
        "backend": "codegraph-mcp+native-ast" if codegraph_mcp_available() else "native-ast",
        "codegraph_mcp_available": codegraph_mcp_available(),
        "root": root.name,
        "stats": {
            "files_scanned": scanned,
            "nodes": len(nodes),
            "edges": len(edges),
            "languages": lang_counts,
        },
        "nodes": [nodes[k] for k in sorted(nodes.keys())],
        "edges": edges,
    }


_KNOWN_CODE_SUFFIXES = (".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".go", ".sql")


def _resolve_target_module(graph: dict[str, Any], target_module: str) -> str:
    """Resolve a module ID or relative file path (POSIX/Windows) to a canonical graph node ID."""
    raw = str(target_module or "").strip()
    if not raw:
        return ""
    nodes = graph.get("nodes", [])
    ids = {str(n.get("id") or "") for n in nodes}
    if raw in ids:
        return raw

    norm_path = raw.replace("\\", "/").lstrip("./")
    for n in nodes:
        npath = str(n.get("path") or "").replace("\\", "/").lstrip("./")
        if npath and npath == norm_path:
            return str(n.get("id") or raw)

    candidate = path_to_module_id(norm_path)
    if candidate in ids:
        return candidate

    return candidate or raw


def query_impact(graph: dict[str, Any], target_module: str, *, depth: int = 2) -> dict[str, Any]:
    """Compute bounded dependency and dependent impact radius for ``target_module``."""
    resolved = _resolve_target_module(graph, target_module)
    forward: dict[str, list[str]] = {}
    reverse: dict[str, list[str]] = {}
    for edge in graph.get("edges", []):
        src, dst = edge["source"], edge["target"]
        forward.setdefault(src, []).append(dst)
        reverse.setdefault(dst, []).append(src)

    def _bfs(adj: dict[str, list[str]], start: str) -> list[str]:
        visited: set[str] = {start}
        order: list[str] = []
        queue: deque[tuple[str, int]] = deque([(start, 0)])
        while queue:
            curr, d = queue.popleft()
            if d >= depth:
                continue
            for nxt in sorted(adj.get(curr, [])):
                if nxt not in visited:
                    visited.add(nxt)
                    order.append(nxt)
                    queue.append((nxt, d + 1))
        return order

    return {
        "target": resolved,
        "depth": depth,
        "dependencies": _bfs(forward, resolved),
        "dependents": _bfs(reverse, resolved),
    }


def graph_summary_for_context(
    project_dir: Path | str,
    focus_modules: list[str] | None = None,
    *,
    max_chars: int = 1200,
) -> dict[str, Any]:
    """Build a compact, token-budgeted graph slice for ``ContextEnvelope``."""
    graph = build_project_graph(project_dir)
    impacts = [query_impact(graph, mod) for mod in (focus_modules or [])[:5]]
    lines = [
        f"codegraph({graph['backend']}): {graph['stats']['nodes']} modules, {graph['stats']['edges']} internal edges"
    ]
    for imp in impacts:
        deps = ", ".join(imp["dependencies"][:5]) or "none"
        rev = ", ".join(imp["dependents"][:5]) or "none"
        lines.append(f"- {imp['target']}: depends_on=[{deps}] impacted_by=[{rev}]")
    summary_text = "\n".join(lines)[:max_chars]
    return {
        "backend": graph["backend"],
        "stats": graph["stats"],
        "impacts": impacts,
        "summary": summary_text,
    }


def path_to_module_id(path_or_mod: str) -> str:
    """Normalize a relative source file path (Python/TS/JS/Go/SQL) or dotted module name into a module ID."""
    raw = str(path_or_mod or "").strip().replace("\\", "/").lstrip("./")
    if not raw:
        return ""
    for suffix in _KNOWN_CODE_SUFFIXES:
        if raw.endswith(suffix):
            raw = raw[: -len(suffix)]
            mod = raw.replace("/", ".")
            if suffix == ".py" and mod.endswith(".__init__"):
                mod = mod[: -len(".__init__")]
            return mod
    return raw.replace("/", ".")


def _is_test_node(node: dict[str, Any]) -> bool:
    path = str(node.get("path") or "").replace("\\", "/")
    parts = path.split("/")
    filename = (parts[-1] if parts else "").lower()
    return (
        filename.startswith("test_")
        or filename.endswith("_test.py")
        or filename.endswith("_test.go")
        or filename.endswith(".test.ts")
        or filename.endswith(".spec.ts")
        or filename.endswith(".test.tsx")
        or filename.endswith(".spec.tsx")
        or filename.endswith(".test.js")
        or filename.endswith(".spec.js")
        or any(p.lower() in {"tests", "test", "__tests__"} for p in parts[:-1])
    )


def find_impacted_tests(
    graph: dict[str, Any],
    changed_modules: list[str],
    *,
    depth: int = 3,
) -> list[str]:
    """Return sorted relative test file paths impacted by ``changed_modules``."""
    normalized = [_resolve_target_module(graph, m) for m in changed_modules if str(m).strip()]
    nodes_by_id = {n["id"]: n for n in graph.get("nodes", []) if "id" in n}
    impacted_ids: set[str] = set()
    for mod in normalized:
        impacted_ids.add(mod)
        imp = query_impact(graph, mod, depth=depth)
        impacted_ids.update(imp.get("dependents", []))

    test_paths: set[str] = set()
    for nid, node in nodes_by_id.items():
        if not _is_test_node(node):
            continue
        if nid in impacted_ids:
            test_paths.add(node["path"])
            continue
        # Fallback: match by leaf module name in test filename when imports are dynamic
        for mod in normalized:
            leaf = mod.split(".")[-1]
            if leaf and leaf in Path(node["path"]).stem:
                test_paths.add(node["path"])
                break

    return sorted(test_paths)


def detect_module_conflicts(
    graph: dict[str, Any],
    task_modules: dict[str, list[str]],
) -> list[dict[str, Any]]:
    """Detect pairs of tasks whose target modules or 1-hop impact sets overlap."""
    node_footprints: dict[str, set[str]] = {}
    for task_id, mods in task_modules.items():
        fp: set[str] = set()
        for raw in mods:
            mod = path_to_module_id(raw)
            if not mod:
                continue
            fp.add(mod)
            imp = query_impact(graph, mod, depth=1)
            fp.update(imp.get("dependents", []))
        if fp:
            node_footprints[task_id] = fp

    task_ids = sorted(node_footprints.keys())
    conflicts: list[dict[str, Any]] = []
    for i, a in enumerate(task_ids):
        for b in task_ids[i + 1 :]:
            shared = sorted(node_footprints[a] & node_footprints[b])
            if shared:
                conflicts.append({
                    "node_a": a,
                    "node_b": b,
                    "shared_modules": shared,
                })
    return conflicts


_GOVERNANCE_RECORD_DIRS: tuple[tuple[str, str], ...] = (
    ("requirements", "REQ"),
    ("designs", "DESIGN"),
    ("tasks", "TASK"),
    ("evidence", "EVD"),
    ("decisions", "DEC"),
    ("risks", "RSK"),
)


def build_engineering_graph(
    project_dir: Path | str,
    *,
    code_root: Path | str | None = None,
    max_files: int = 250,
) -> dict[str, Any]:
    """Build Unified SE Engineering Graph (Code AST + Governance Records + Trace Links)."""
    import json as _json

    proj = Path(project_dir).resolve()
    croot = Path(code_root).resolve() if code_root is not None else proj
    code_graph = build_project_graph(croot, max_files=max_files)

    gov_nodes: list[dict[str, Any]] = []
    gov_edges: list[dict[str, str]] = []
    traced_modules: set[str] = set()

    code_nodes = code_graph.get("nodes", [])
    for folder, kind in _GOVERNANCE_RECORD_DIRS:
        rec_dir = proj / folder
        if not rec_dir.is_dir():
            continue
        for rec_file in sorted(rec_dir.glob("*.json")):
            try:
                data = _json.loads(rec_file.read_text(encoding="utf-8"))
            except Exception:
                continue
            if not isinstance(data, dict):
                continue
            rid = str(data.get("id") or data.get("task_id") or data.get("requirement_id") or rec_file.stem)
            title = str(data.get("title") or data.get("name") or rid)
            status = str(data.get("status") or "UNKNOWN")
            gov_nodes.append({
                "id": rid,
                "kind": kind,
                "title": title,
                "status": status,
                "path": rec_file.relative_to(proj).as_posix(),
            })
            serialized = _json.dumps(data, ensure_ascii=False)
            for cnode in code_nodes:
                if cnode["path"] in serialized or cnode["id"] in serialized:
                    gov_edges.append({
                        "source": rid,
                        "target": cnode["id"],
                        "kind": "traces_to_code",
                    })
                    traced_modules.add(cnode["id"])

    untraced_modules = sorted(
        c["id"] for c in code_nodes if c["id"] not in traced_modules and not _is_test_node(c)
    )

    return {
        "schema": "se.engineering-graph/1",
        "backend": code_graph["backend"],
        "project": proj.name,
        "code_root": croot.name,
        "stats": {
            **code_graph["stats"],
            "governance_nodes": len(gov_nodes),
            "governance_code_links": len(gov_edges),
            "untraced_modules": len(untraced_modules),
        },
        "code": code_graph,
        "governance_nodes": gov_nodes,
        "governance_edges": gov_edges,
        "untraced_modules": untraced_modules,
    }

