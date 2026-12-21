"""Tests for the read-only local vs GitHub repo preflight (``se.repo/1``)."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "SCRIPTS"))

from se_core.repo_state import (  # noqa: E402
    GitHubUnavailable,
    RepoStateError,
    collect_repo_state,
    parse_remote,
    unreleased_commits_since_tag,
)


def git(cwd: Path, *args: str) -> str:
    completed = subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if completed.returncode != 0:
        raise AssertionError(f"git {' '.join(args)} failed: {completed.stderr or completed.stdout}")
    return completed.stdout.strip()


@unittest.skipUnless(shutil.which("git"), "git is required for repo state tests")
class RepoStateTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="se-repo-state-")
        self.base = Path(self.temp.name)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def make_repo(self, name: str = "repo") -> tuple[Path, Path]:
        repo = self.base / name
        repo.mkdir(parents=True)
        git(repo, "init", "--quiet", "-b", "main")
        git(repo, "config", "user.email", "ci@example.invalid")
        git(repo, "config", "user.name", "CI")
        (repo / "README.md").write_text("# repo\n", encoding="utf-8")
        git(repo, "add", "README.md")
        git(repo, "commit", "--quiet", "-m", "base")
        remote = self.base / f"{name}-remote.git"
        git(self.base, "init", "--quiet", "--bare", str(remote))
        git(repo, "remote", "add", "origin", str(remote))
        git(repo, "push", "--quiet", "-u", "origin", "main")
        return repo, remote

    def feature_branch(self, repo: Path, name: str = "feat/x") -> None:
        git(repo, "checkout", "--quiet", "-b", name)
        (repo / f"{name.replace('/', '-')}.txt").write_text("work\n", encoding="utf-8")
        git(repo, "add", ".")
        git(repo, "commit", "--quiet", "-m", f"work on {name}")
        git(repo, "push", "--quiet", "-u", "origin", name)

    def test_clean_branch_without_open_pr(self) -> None:
        repo, _ = self.make_repo()
        self.feature_branch(repo)
        state = collect_repo_state(repo, fetch=True, github=False)
        self.assertEqual(state["schema"], "se.repo/1")
        self.assertEqual(state["branch"], "feat/x")
        self.assertEqual(state["dirty"], [])
        self.assertEqual(state["upstream"], "origin/feat/x")
        self.assertEqual((state["ahead"], state["behind"]), (0, 0))
        self.assertEqual(state["base"], "origin/main")
        self.assertEqual(state["remote_unmerged"], ["origin/feat/x"])
        self.assertIsNone(state["current_pr"])
        self.assertTrue(any("no open PR" in item for item in state["guidance"]))
        self.assertEqual(state["github"]["status"], "skipped")

    def test_current_branch_with_open_pr_guides_to_reuse_it(self) -> None:
        repo, _ = self.make_repo()
        self.feature_branch(repo)
        git(repo, "remote", "set-url", "origin", "https://github.com/OWNER/REPO.git")
        prs = [
            {
                "number": 42,
                "title": "Feature",
                "head": "feat/x",
                "base": "main",
                "url": "https://github.com/OWNER/REPO/pull/42",
                "state": "open",
                "draft": False,
            }
        ]
        state = collect_repo_state(
            repo, fetch=False, github_client=lambda owner, name: prs
        )
        self.assertEqual(state["github"], {"status": "ok", "repository": "OWNER/REPO"})
        self.assertEqual(state["current_pr"]["number"], 42)
        guidance = " ".join(state["guidance"])
        self.assertIn("#42", guidance)
        self.assertIn("instead of opening another PR", guidance)
        self.assertIn("https://github.com/OWNER/REPO/pull/42", guidance)

    def test_other_open_prs_are_flagged_for_overlap(self) -> None:
        repo, _ = self.make_repo()
        self.feature_branch(repo)
        git(repo, "remote", "set-url", "origin", "https://github.com/OWNER/REPO.git")
        prs = [
            {
                "number": 7,
                "title": "Other",
                "head": "other/branch",
                "base": "main",
                "url": "https://github.com/OWNER/REPO/pull/7",
                "state": "open",
                "draft": False,
            }
        ]
        state = collect_repo_state(repo, fetch=False, github_client=lambda owner, name: prs)
        self.assertIsNone(state["current_pr"])
        guidance = " ".join(state["guidance"])
        self.assertIn("other open PR(s)", guidance)
        self.assertIn("#7 other/branch->main", guidance)

    def test_github_unavailable_keeps_local_state(self) -> None:
        repo, _ = self.make_repo()
        self.feature_branch(repo)
        git(repo, "remote", "set-url", "origin", "https://github.com/OWNER/REPO.git")

        def broken(owner, name):
            raise GitHubUnavailable("offline")

        state = collect_repo_state(repo, fetch=False, github_client=broken)
        self.assertEqual(state["github"]["status"], "unavailable")
        self.assertEqual(state["github"]["reason"], "offline")
        self.assertEqual(state["branch"], "feat/x")
        self.assertTrue(any("GitHub PR state unavailable" in item for item in state["guidance"]))

    def test_dirty_tree_is_reported(self) -> None:
        repo, _ = self.make_repo()
        (repo / "README.md").write_text("# changed\n", encoding="utf-8")
        state = collect_repo_state(repo, fetch=False, github=False)
        self.assertEqual(len(state["dirty"]), 1)
        self.assertTrue(any("uncommitted" in item for item in state["guidance"]))

    def test_merged_local_branch_and_gone_upstream(self) -> None:
        repo, _ = self.make_repo()
        git(repo, "checkout", "--quiet", "-b", "feat/merged")
        (repo / "merged.txt").write_text("x\n", encoding="utf-8")
        git(repo, "add", ".")
        git(repo, "commit", "--quiet", "-m", "merged work")
        git(repo, "checkout", "--quiet", "main")
        git(repo, "merge", "--quiet", "feat/merged")
        git(repo, "push", "--quiet", "origin", "main")
        self.feature_branch(repo, "feat/gone")
        git(repo, "push", "--quiet", "origin", "--delete", "feat/gone")
        state = collect_repo_state(repo, fetch=True, github=False)
        by_name = {item["name"]: item for item in state["local_branches"]}
        self.assertTrue(by_name["feat/merged"]["merged"])
        self.assertTrue(by_name["feat/gone"]["gone"])
        guidance = " ".join(state["guidance"])
        self.assertIn("feat/gone", guidance)
        self.assertIn("owner authorization", guidance)

    def test_parse_remote_variants(self) -> None:
        self.assertEqual(parse_remote("https://github.com/OWNER/REPO.git"), ("OWNER", "REPO"))
        self.assertEqual(parse_remote("git@github.com:OWNER/REPO.git"), ("OWNER", "REPO"))
        self.assertEqual(parse_remote("ssh://git@github.com/OWNER/REPO"), ("OWNER", "REPO"))
        self.assertIsNone(parse_remote("https://gitlab.com/OWNER/REPO.git"))
        self.assertIsNone(parse_remote(""))

    def test_not_a_git_repository_is_operational(self) -> None:
        plain = self.base / "plain"
        plain.mkdir()
        with self.assertRaises(RepoStateError):
            collect_repo_state(plain, fetch=False, github=False)

    def test_cli_repo_json_and_text(self) -> None:
        repo, _ = self.make_repo()
        self.feature_branch(repo)
        script = ROOT / "SCRIPTS" / "se.py"
        process = subprocess.run(
            [
                sys.executable,
                str(script),
                "repo",
                "--root",
                str(repo),
                "--no-fetch",
                "--no-github",
                "--json",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        self.assertEqual(process.returncode, 0, process.stderr)
        state = json.loads(process.stdout)
        self.assertEqual(state["schema"], "se.repo/1")
        self.assertEqual(state["branch"], "feat/x")
        text = subprocess.run(
            [
                sys.executable,
                str(script),
                "repo",
                "--root",
                str(repo),
                "--no-fetch",
                "--no-github",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        self.assertEqual(text.returncode, 0, text.stderr)
        self.assertIn("se.repo/1", text.stdout)
        self.assertIn("Guidance:", text.stdout)
        plain = self.base / "plain"
        plain.mkdir()
        failed = subprocess.run(
            [
                sys.executable,
                str(script),
                "repo",
                "--root",
                str(plain),
                "--no-fetch",
                "--no-github",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        self.assertEqual(failed.returncode, 3)
        self.assertIn("FAIL:", failed.stdout)

    def test_unreleased_commits_since_tag_no_tag(self) -> None:
        repo, _ = self.make_repo()
        self.assertIsNone(unreleased_commits_since_tag(repo))

    def test_unreleased_commits_since_tag_no_commits(self) -> None:
        repo, _ = self.make_repo()
        git(repo, "tag", "v1.0.0")
        result = unreleased_commits_since_tag(repo)
        self.assertEqual(result, {"tag": "v1.0.0", "commits": 0, "suggested_bump": "none"})

    def test_unreleased_commits_since_tag_feat_suggests_minor(self) -> None:
        repo, _ = self.make_repo()
        git(repo, "tag", "v1.0.0")
        (repo / "feat-file.txt").write_text("x\n", encoding="utf-8")
        git(repo, "add", "feat-file.txt")
        git(repo, "commit", "--quiet", "-m", "feat: add new feature")
        result = unreleased_commits_since_tag(repo)
        self.assertEqual(result["tag"], "v1.0.0")
        self.assertEqual(result["commits"], 1)
        self.assertEqual(result["suggested_bump"], "minor")

    def test_unreleased_commits_since_tag_fix_suggests_patch(self) -> None:
        repo, _ = self.make_repo()
        git(repo, "tag", "v1.0.0")
        (repo / "fix-file.txt").write_text("x\n", encoding="utf-8")
        git(repo, "add", "fix-file.txt")
        git(repo, "commit", "--quiet", "-m", "fix: correct typo")
        result = unreleased_commits_since_tag(repo)
        self.assertEqual(result["tag"], "v1.0.0")
        self.assertEqual(result["commits"], 1)
        self.assertEqual(result["suggested_bump"], "patch")

    def test_collect_repo_state_includes_unreleased_commits_since_tag(self) -> None:
        repo, _ = self.make_repo()
        git(repo, "tag", "v1.0.0")
        state = collect_repo_state(repo, fetch=False, github=False)
        self.assertIn("unreleased_commits_since_tag", state)
        self.assertEqual(
            state["unreleased_commits_since_tag"],
            {"tag": "v1.0.0", "commits": 0, "suggested_bump": "none"},
        )


if __name__ == "__main__":
    unittest.main()
