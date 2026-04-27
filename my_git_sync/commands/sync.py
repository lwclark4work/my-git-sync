"""`my-git-sync sync|pull|push` -- the orchestrator."""

from __future__ import annotations

import argparse

from ..config import (
    resolve_meta_repo_path,
    resolve_projects_root,
)
from ..gitx import GitNotFoundError, ensure_git, is_git_repo, pull, push
from .ensure import run as run_ensure


def add_parser(sub: argparse._SubParsersAction) -> None:
    specs = [
        ("sync", "sync", "Pull then push every repo (default)."),
        ("pull", "pull", "Pull every repo."),
        ("push", "push", "Push every repo."),
    ]
    for name, op, help_ in specs:
        p = sub.add_parser(name, help=help_)
        p.add_argument("--projects-root")
        p.add_argument("--registry")
        p.add_argument(
            "--skip-ensure",
            action="store_true",
            help="Do not clone missing repos from the registry first.",
        )
        p.add_argument(
            "--skip-meta",
            action="store_true",
            help="Do not pull/push the meta repo first.",
        )
        p.set_defaults(func=_make_runner(op))


def _make_runner(op: str):
    def _run(args: argparse.Namespace) -> int:
        return _execute(args, op)

    return _run


def _execute(args: argparse.Namespace, op: str) -> int:
    try:
        ensure_git()
    except GitNotFoundError as e:
        print(str(e))
        return 1

    projects_root = resolve_projects_root(args.projects_root)
    if projects_root is None:
        print("No projects folder configured. Run: my-git-sync init")
        return 1
    if not projects_root.exists():
        print(f"Projects folder does not exist: {projects_root}")
        return 1

    if not args.skip_meta:
        meta = resolve_meta_repo_path()
        if meta and is_git_repo(meta):
            print(f"\n=== meta: {meta.name} ===")
            if op in ("sync", "pull"):
                pull(meta)
            if op in ("sync", "push"):
                push(meta)

    if not args.skip_ensure:
        ensure_args = argparse.Namespace(
            projects_root=str(projects_root),
            registry=args.registry,
        )
        rc = run_ensure(ensure_args)
        if rc != 0:
            return rc

    repos = sorted(
        [d for d in projects_root.iterdir() if d.is_dir() and is_git_repo(d)],
        key=lambda d: d.name.lower(),
    )
    if not repos:
        print(f"\nNo git repos found under {projects_root}")
        return 0

    failures = 0
    for repo in repos:
        print(f"\n=== {repo.name} ===")
        if op in ("sync", "pull"):
            rc = pull(repo)
            if rc != 0:
                print(f"  pull exited with {rc}")
                failures += 1
        if op in ("sync", "push"):
            rc = push(repo)
            if rc != 0:
                print(f"  push exited with {rc}")
                failures += 1

    print()
    if failures:
        print(
            f"Done with {failures} non-zero exit(s) across {len(repos)} repo(s)."
        )
        return 1
    print(f"Done. ({len(repos)} repo(s))")
    return 0
