"""Thin subprocess wrappers around the local `git` binary."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path


class GitNotFoundError(RuntimeError):
    pass


def ensure_git() -> str:
    git = shutil.which("git")
    if git is None:
        raise GitNotFoundError(
            "`git` was not found on your PATH. Install Git first: "
            "https://git-scm.com/downloads"
        )
    return git


def run_git(
    args: list[str],
    cwd: Path | None = None,
    check: bool = False,
    capture: bool = False,
) -> subprocess.CompletedProcess:
    git = ensure_git()
    cmd = [git, *args]
    return subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        check=check,
        capture_output=capture,
        text=capture,
    )


def is_git_repo(path: Path) -> bool:
    return (path / ".git").exists()


def clone(url: str, dest: Path, branch: str | None = None) -> int:
    args = ["clone"]
    if branch:
        args += ["--branch", branch]
    args += [url, str(dest)]
    return run_git(args).returncode


def pull(repo: Path) -> int:
    return run_git(["pull"], cwd=repo).returncode


def push(repo: Path) -> int:
    return run_git(["push"], cwd=repo).returncode


def remote_url(repo: Path, remote: str = "origin") -> str | None:
    proc = run_git(["remote", "get-url", remote], cwd=repo, capture=True)
    if proc.returncode != 0:
        return None
    return (proc.stdout or "").strip() or None
