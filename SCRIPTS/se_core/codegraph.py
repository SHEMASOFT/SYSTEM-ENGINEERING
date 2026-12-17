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
        "classes": classes,
        "functions": functions,
        "imports": sorted(set(imports)),
    }


def build_project_graph(project_dir: Path | str, *, max_files: int = 250) -> dict[str, Any]:
    """Build a deterministic AST dependency graph for Python files in ``project_dir``."""
    root = Path(project_dir).resolve()
    nodes: dict[str, dict[str, Any]] = {}
    scanned = 0

    if root.exists() and root.is_dir():
        py_files: list[Path] = []
        for path in sorted(root.rglob("*.py")):
            if any(part in SKIP_DIRS for part in path.relative_to(root).parts):
                continue
            py_files.append(path)
            if len(py_files) >= max_files:
                break

        for py_file in py_files:
            info = _extract_file_info(py_file, root)
            if info is None:
                continue
            nodes[info["id"]] = info
            scanned += 1

    # Resolve internal edges where an import matches a known module ID or suffix
    module_ids = set(nodes.keys())
    edges: list[dict[str, str]] = []
    seen_edges: set[tuple[str, str]] = set()
    for mod_id, info in sorted(nodes.items()):
        for imp in info["imports"]:
            target = None
            if imp in module_ids:
                target = imp
            else:
                for candidate in module_ids:
                    if candidate == imp or candidate.endswith("." + imp) or imp.endswith("." + candidate):
                        target = candidate
                        break
            if target and target != mod_id and (mod_id, target) not in seen_edges:
                seen_edges.add((mod_id, target))
                edges.append({"source": mod_id, "target": target, "kind": "imports"})

    return {
        "schema": "se.codegraph/1",
        "backend": "codegraph-mcp+native-ast" if codegraph_mcp_available() else "native-ast",
        "codegraph_mcp_available": codegraph_mcp_available(),
        "root": root.name,
        "stats": {
            "files_scanned": scanned,
            "nodes": len(nodes),
            "edges": len(edges),
        },
        "nodes": [nodes[k] for k in sorted(nodes.keys())],
        "edges": edges,
    }


def query_impact(graph: dict[str, Any], target_module: str, *, depth: int = 2) -> dict[str, Any]:
    """Compute bounded dependency and dependent impact radius for ``target_module``."""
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
        "target": target_module,
        "depth": depth,
        "dependencies": _bfs(forward, target_module),
        "dependents": _bfs(reverse, target_module),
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
    """Normalize a relative Python file path or dotted module name into a module ID."""
    raw = str(path_or_mod or "").strip().replace("\\", "/").lstrip("./")
    if not raw:
        return ""
    if raw.endswith(".py"):
        raw = raw[:-3]
        mod = raw.replace("/", ".")
        if mod.endswith(".__init__"):
            mod = mod[: -len(".__init__")]
        return mod
    return raw.replace("/", ".")


def _is_test_node(node: dict[str, Any]) -> bool:
    path = str(node.get("path") or "").replace("\\", "/")
    parts = path.split("/")
    filename = parts[-1] if parts else ""
    return (
        filename.startswith("test_")
        or filename.endswith("_test.py")
        or any(p.lower() == "tests" for p in parts[:-1])
    )


def find_impacted_tests(
    graph: dict[str, Any],
    changed_modules: list[str],
    *,
    depth: int = 3,
) -> list[str]:
    """Return sorted relative test file paths impacted by ``changed_modules``."""
    normalized = [path_to_module_id(m) for m in changed_modules if str(m).strip()]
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

