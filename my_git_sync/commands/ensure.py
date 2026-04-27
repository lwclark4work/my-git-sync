"""`my-git-sync ensure` -- clone any registry repos that are not yet on disk."""

from __future__ import annotations

import argparse

from ..config import resolve_projects_root, resolve_registry_path
from ..gitx import GitNotFoundError, clone, ensure_git, is_git_repo
from ..registry import load_registry


def add_parser(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser(
        "ensure",
        help="Clone any registry repos that are not yet on disk.",
    )
    p.add_argument("--projects-root")
    p.add_argument("--registry")
    p.set_defaults(func=run)


def run(args: argparse.Namespace) -> int:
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

    reg_path = resolve_registry_path(args.registry, projects_root)
    if reg_path is None:
        print(
            "No registry configured. "
            "Run: my-git-sync init  (or pass --registry)"
        )
        return 1
    if not reg_path.exists():
        print(f"Registry not found: {reg_path}")
        return 1

    repos, _ = load_registry(reg_path)
    if not repos:
        print(f"Registry has no repositories: {reg_path}")
        return 0

    cloned = 0
    skipped = 0
    blocked = 0

    for repo in repos:
        dest = projects_root / repo.name
        if is_git_repo(dest):
            print(f"[skip] {repo.url} -> {repo.name} (already cloned)")
            skipped += 1
            continue
        if dest.exists():
            print(
                f"[blocked] {repo.url} -> path exists but is not a git repo: {dest}"
            )
            blocked += 1
            continue
        print(f"[clone] {repo.url} -> {repo.name}")
        rc = clone(repo.url, dest, branch=repo.branch)
        if rc != 0:
            print(f"  clone exited with {rc}")
            blocked += 1
            continue
        cloned += 1

    print()
    print(
        f"Ensure: cloned={cloned}, already_present={skipped}, blocked={blocked}"
    )
    return 1 if blocked else 0
