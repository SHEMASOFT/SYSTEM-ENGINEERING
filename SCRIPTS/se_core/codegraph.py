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
