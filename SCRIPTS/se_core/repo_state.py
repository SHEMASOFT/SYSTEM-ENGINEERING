"""Read-only local vs GitHub repository state for the pre-task check (``se.repo/1``).

Before starting a task, an agent needs to know whether the current branch already
has an open pull request, whether other open PRs or unmerged remote branches
exist, and whether local branches are stale. This module gathers that state in
one call without mutating anything beyond the optional ``git fetch --prune``
refresh (skip with ``--no-fetch``).

GitHub is read through the REST API using the token from ``git credential fill``
(the same mechanism documented in ``DOCS/reference/repo-maintenance.md``); the
token is never printed or persisted. When GitHub is unreachable the local state
is still returned and the report marks GitHub as ``unavailable``.
"""

from __future__ import annotations

import json
import re
import subprocess
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

SCHEMA = "se.repo/1"
GITHUB_API = "https://api.github.com"
BASE_CANDIDATES = ("origin/main", "origin/master")


class RepoStateError(RuntimeError):
    """Operational failure: git missing, not a repository, unreadable state."""


class GitHubUnavailable(RuntimeError):
    """GitHub state could not be collected; the local state is still valid."""


def _run(argv, cwd: Path, timeout: int = 60) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(
            argv,
            cwd=str(cwd),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            shell=False,
        )
    except FileNotFoundError as exc:
        raise RepoStateError(f"git is not available: {exc}") from exc
    except subprocess.TimeoutExpired as exc:
        raise RepoStateError(f"{' '.join(argv)} timed out after {timeout}s") from exc


def _git(root: Path, *args: str, timeout: int = 60) -> subprocess.CompletedProcess:
    return _run(["git", *args], root, timeout=timeout)


def _git_out(root: Path, *args: str) -> str | None:
    completed = _git(root, *args)
    if completed.returncode != 0:
        return None
    value = completed.stdout.strip()
    return value or None


def parse_remote(url: str | None) -> tuple[str, str] | None:
    """Return ``(owner, repo)`` for a GitHub remote URL, else ``None``."""
    text = (url or "").strip()
    if not text:
        return None
    host = ""
    if text.startswith("git@") and ":" in text:
        host, path = text[4:].split(":", 1)
    elif "://" in text:
        parsed = urllib.parse.urlparse(text)
        host, path = parsed.hostname or "", parsed.path.lstrip("/")
    else:
        return None
    if host.lower() not in ("github.com", "www.github.com"):
        return None
    parts = [part for part in path.split("/") if part]
    if len(parts) < 2:
        return None
    owner, repo = parts[0], parts[1]
    if repo.endswith(".git"):
        repo = repo[:-4]
    if not owner or not repo:
        return None
    return owner, repo


def github_token() -> str | None:
    """Read a GitHub token through ``git credential fill``; never log it."""
    try:
        completed = subprocess.run(
            ["git", "credential", "fill"],
            input="protocol=https\nhost=github.com\n\n",
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=15,
            shell=False,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return None
    if completed.returncode != 0:
        return None
    for line in completed.stdout.splitlines():
        if line.startswith("password="):
            return line.split("=", 1)[1].strip() or None
    return None


def fetch_open_prs(owner: str, repo: str, token: str | None, timeout: int = 15) -> list[dict]:
    """List open pull requests for ``owner/repo`` (compact dicts, no token in output)."""
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "se-repo-state",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    url = f"{GITHUB_API}/repos/{owner}/{repo}/pulls?state=open&per_page=50"
    request = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise GitHubUnavailable(f"GitHub API HTTP {exc.code} for {owner}/{repo}") from exc
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
        raise GitHubUnavailable(f"GitHub API unavailable: {exc}") from exc
    prs = []
    for item in data if isinstance(data, list) else []:
        head = item.get("head") or {}
        base = item.get("base") or {}
        prs.append(
            {
                "number": item.get("number"),
                "title": item.get("title", ""),
                "head": head.get("ref", ""),
                "base": base.get("ref", ""),
                "url": item.get("html_url", ""),
                "state": item.get("state", "open"),
                "draft": bool(item.get("draft", False)),
            }
        )
    return prs


def _base_ref(root: Path) -> str | None:
    for candidate in BASE_CANDIDATES:
        if _git(root, "rev-parse", "--verify", "--quiet", f"{candidate}^{{commit}}").returncode == 0:
            return candidate
    head = _git_out(root, "symbolic-ref", "--quiet", "--short", "refs/remotes/origin/HEAD")
    return head or None


def _local_branches(root: Path, base: str | None) -> list[dict]:
    completed = _git(
        root,
        "for-each-ref",
        "refs/heads",
        "--format=%(refname:short)%09%(upstream:short)%09%(upstream:track)",
    )
    merged = set()
    if base:
        merged_out = _git(root, "branch", "--merged", base, "--format=%(refname:short)")
        if merged_out.returncode == 0:
            merged = {line.strip() for line in merged_out.stdout.splitlines() if line.strip()}
    branches = []
    for line in (completed.stdout or "").splitlines():
        if not line.strip():
            continue
        parts = line.split("\t")
        name = parts[0].strip()
        upstream = parts[1].strip() if len(parts) > 1 else ""
        track = parts[2].strip() if len(parts) > 2 else ""
        branches.append(
            {
                "name": name,
                "upstream": upstream or None,
                "gone": "gone" in track,
                "merged": (name in merged) if base else None,
            }
        )
    return branches


def _remote_unmerged(root: Path, base: str | None) -> list[str]:
    if not base:
        return []
    completed = _git(root, "branch", "-r", "--no-merged", base, "--format=%(refname:short)")
    names = set()
    for line in (completed.stdout or "").splitlines():
        name = line.strip()
        if not name or "->" in name:
            continue
        names.add(name)
    return sorted(names)


def get_latest_tag(root: Path) -> str | None:
    """Return the most recent annotated tag (e.g. ``v0.17.0``), else ``None``."""
    completed = _git(root, "describe", "--tags", "--abbrev=0")
    if completed.returncode != 0:
        return None
    return (completed.stdout or "").strip() or None


def unreleased_commits_since_tag(root: Path) -> dict | None:
    """Read-only signal: commits on the current branch since the latest tag.

    Never mutates anything and never suggests an automatic bump. Returns a dict
    with ``tag``, ``commits`` (count since tag) and ``suggested_bump`` (one of
    ``major``, ``minor``, ``patch``, ``none``) based on conventional-commit
    prefixes in the commit subjects. ``None`` when there is no tag to compare
    against or no commits since it.
    """
    tag = get_latest_tag(root)
    if not tag:
        return None

    completed = _git(root, "log", "--pretty=format:%s", f"{tag}..HEAD")
    subjects = [line for line in (completed.stdout or "").splitlines() if line.strip()]
    if not subjects:
        return {"tag": tag, "commits": 0, "suggested_bump": "none"}

    has_breaking = any(
        "BREAKING CHANGE:" in subj or re.search(r"feat\(.*\)!:", subj) for subj in subjects
    )
    has_feat = any(subj.startswith("feat") for subj in subjects)
    has_fix = any(subj.startswith("fix") for subj in subjects)

    if has_breaking:
        suggested = "major"
    elif has_feat:
        suggested = "minor"
    elif has_fix:
        suggested = "patch"
    else:
        suggested = "none"

    return {"tag": tag, "commits": len(subjects), "suggested_bump": suggested}


def collect_repo_state(
    root: Path,
    *,
    fetch: bool = True,
    github: bool = True,
    github_client=None,
) -> dict:
    """Collect the ``se.repo/1`` state for the checkout at ``root`` (read-only)."""
    root = Path(root).resolve()
    top = _git(root, "rev-parse", "--show-toplevel")
    if top.returncode != 0:
        detail = (top.stderr or top.stdout or "").strip()[-300:]
        raise RepoStateError(f"{root} is not a git repository: {detail}")
    root = Path((top.stdout or "").strip()).resolve()

    warnings = []
    if fetch:
        fetched = _git(root, "fetch", "--prune", "--quiet", timeout=90)
        if fetched.returncode != 0:
            detail = (fetched.stderr or fetched.stdout or "").strip()[-300:]
            warnings.append(f"git fetch --prune failed: {detail}")

    branch = _git_out(root, "rev-parse", "--abbrev-ref", "HEAD")
    status = _git(root, "status", "--porcelain")
    dirty = [line for line in (status.stdout or "").splitlines() if line.strip()]
    upstream = _git_out(root, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}")
    ahead = behind = None
    if upstream:
        counts = _git_out(root, "rev-list", "--left-right", "--count", f"{upstream}...HEAD")
        if counts:
            left, right = counts.split()[:2]
            behind, ahead = int(left), int(right)

    base = _base_ref(root)
    remote_unmerged = _remote_unmerged(root, base)
    local_branches = _local_branches(root, base)

    remote_url = _git_out(root, "remote", "get-url", "origin")
    parsed = parse_remote(remote_url)
    open_prs: list[dict] = []
    github_info: dict = {"status": "skipped", "reason": "disabled"}
    if github:
        if not parsed:
            github_info = {"status": "unavailable", "reason": "origin remote is not a GitHub URL"}
        else:
            owner, repo_name = parsed
            github_info = {"status": "ok", "repository": f"{owner}/{repo_name}"}
            try:
                if github_client is not None:
                    prs = github_client(owner, repo_name)
                else:
                    prs = fetch_open_prs(owner, repo_name, github_token())
                open_prs = list(prs)
            except GitHubUnavailable as exc:
                github_info = {
                    "status": "unavailable",
                    "repository": f"{owner}/{repo_name}",
                    "reason": str(exc),
                }

    current_pr = next((pr for pr in open_prs if pr.get("head") == branch), None)
    unreleased = unreleased_commits_since_tag(root)

    guidance = []
    if dirty:
        guidance.append(
            f"working tree has {len(dirty)} uncommitted change(s); commit or stash before switching branches"
        )
    base_short = base.split("/", 1)[1] if base and "/" in base else base
    if current_pr:
        guidance.append(
            f"current branch has open PR #{current_pr['number']} ({current_pr['url']}); "
            "add commits to this branch and push instead of opening another PR"
        )
    elif branch and branch != "HEAD" and branch != base_short:
        guidance.append("current branch has no open PR; push it and open one PR when ready")
    others = [pr for pr in open_prs if pr.get("head") != branch]
    if others:
        listed = ", ".join(
            f"#{pr['number']} {pr['head']}->{pr['base']} ({pr['url']})" for pr in others
        )
        guidance.append(f"other open PR(s) exist; check overlap before creating a new branch/PR: {listed}")
    pr_heads = {pr.get("head") for pr in open_prs}
    orphans = [
        name
        for name in remote_unmerged
        if (name.split("/", 1)[1] if "/" in name else name) not in pr_heads
    ]
    if orphans:
        guidance.append(
            "remote branch(es) not merged into base and without an open PR: " + ", ".join(orphans)
        )
    gone = sorted(item["name"] for item in local_branches if item["gone"])
    if gone:
        guidance.append("local branch(es) whose upstream is gone: " + ", ".join(gone))
    merged_local = sorted(
        item["name"]
        for item in local_branches
        if item["merged"] and item["name"] != branch
    )
    if merged_local:
        guidance.append(
            "merged local branch(es) can be pruned only with owner authorization: " + ", ".join(merged_local)
        )
    if github and github_info["status"] != "ok":
        guidance.append(
            f"GitHub PR state unavailable ({github_info.get('reason', 'unknown')}); "
            "verify open PRs manually before opening a new one"
        )
    if unreleased and unreleased["commits"] > 0:
        guidance.append(
            f"Unreleased since {unreleased['tag']}: {unreleased['commits']} commit(s); "
            f"suggested bump {unreleased['suggested_bump']} (run release_master.py --bump "
            f"--check --ci to verify; never automatic)"
        )

    return {
        "schema": SCHEMA,
        "root": str(root),
        "branch": branch,
        "dirty": dirty,
        "upstream": upstream,
        "ahead": ahead,
        "behind": behind,
        "base": base,
        "github": github_info,
        "open_prs": open_prs,
        "current_pr": current_pr,
        "remote_unmerged": remote_unmerged,
        "local_branches": local_branches,
        "warnings": warnings,
        "guidance": guidance,
        "unreleased_commits_since_tag": unreleased,
    }


def render_text(state: dict) -> str:
    """Render the ``se.repo/1`` state as a short human-readable report."""
    lines = [
        f"{SCHEMA} | branch={state.get('branch')} | dirty={len(state.get('dirty') or [])} | "
        f"upstream={state.get('upstream')} ahead={state.get('ahead')} behind={state.get('behind')}",
        f"Base: {state.get('base')}",
    ]
    github = state.get("github") or {}
    if github.get("status") == "ok":
        prs = state.get("open_prs") or []
        lines.append(f"GitHub: ok ({github.get('repository')}) | open PRs: {len(prs)}")
        for pr in prs:
            lines.append(
                f"  #{pr['number']} {pr['head']} -> {pr['base']} {pr['url']}  {pr['title']}"
            )
        current = state.get("current_pr")
        if current:
            lines.append(f"  current branch PR: #{current['number']}")
    elif github.get("status") == "skipped":
        lines.append("GitHub: skipped")
    else:
        lines.append(f"GitHub: unavailable ({github.get('reason')})")

    remote = state.get("remote_unmerged") or []
    lines.append(
        f"Remote branches not merged into {state.get('base')}: " + (", ".join(remote) if remote else "none")
    )
    unreleased = state.get("unreleased_commits_since_tag")
    if unreleased:
        lines.append(
            f"Unreleased since {unreleased['tag']}: {unreleased['commits']} commit(s), "
            f"suggested bump: {unreleased['suggested_bump']}"
        )
    local = state.get("local_branches") or []
    rendered = []
    for item in local:
        flags = []
        if item["name"] == state.get("branch"):
            flags.append("current")
        if item.get("merged"):
            flags.append("merged")
        if item.get("gone"):
            flags.append("upstream gone")
        rendered.append(item["name"] + (f" [{' '.join(flags)}]" if flags else ""))
    lines.append("Local branches: " + (", ".join(rendered) if rendered else "none"))
    for warning in state.get("warnings") or []:
        lines.append(f"WARNING: {warning}")
    guidance = state.get("guidance") or []
    if guidance:
        lines.append("Guidance:")
        lines.extend(f"  - {item}" for item in guidance)
    return "\n".join(lines)
