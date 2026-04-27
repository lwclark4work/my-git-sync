"""`my-git-sync register` -- add local clones missing from the registry."""

from __future__ import annotations

import argparse

from ..config import resolve_projects_root, resolve_registry_path
from ..gitx import is_git_repo, remote_url
from ..registry import (
    add_repo_entry,
    load_registry,
    save_registry,
    starter_data,
)


def add_parser(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser(
        "register",
        help="Scan projects folder and add any local clones missing from the registry.",
    )
    p.add_argument("--projects-root")
    p.add_argument("--registry")
    p.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be added; do not write.",
    )
    p.set_defaults(func=run)


def run(args: argparse.Namespace) -> int:
    projects_root = resolve_projects_root(args.projects_root)
    if projects_root is None:
        print("No projects folder configured. Run: my-git-sync init")
        return 1
    if not projects_root.exists():
        print(f"Projects folder does not exist: {projects_root}")
        return 1

    reg_path = resolve_registry_path(args.registry, projects_root)
    if reg_path is None:
        print("No registry configured. Run: my-git-sync init")
        return 1

    if reg_path.exists():
        _, data = load_registry(reg_path)
    else:
        data = starter_data()

    added = 0
    skipped = 0
    for child in sorted(projects_root.iterdir()):
        if not child.is_dir() or not is_git_repo(child):
            continue
        url = remote_url(child)
        if not url:
            print(f"[skip] {child.name} (no origin remote)")
            skipped += 1
            continue
        if add_repo_entry(data, url=url, folder=child.name):
            print(f"[add] {child.name} -> {url}")
            added += 1
        else:
            skipped += 1

    if added and not args.dry_run:
        save_registry(reg_path, data)
        print(f"\nWrote {reg_path} (+{added})")
    elif args.dry_run:
        print(f"\nDry run: would add {added}, skip {skipped}")
    else:
        print(f"\nNothing to add. ({skipped} already-present)")
    return 0
