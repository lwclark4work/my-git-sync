"""`my-git-sync status` -- show config and registry-vs-disk drift."""

from __future__ import annotations

import argparse

from ..config import (
    config_path,
    load_config,
    resolve_projects_root,
    resolve_registry_path,
)
from ..gitx import is_git_repo, remote_url
from ..registry import load_registry


def add_parser(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser(
        "status",
        help="Show config and which registry repos are missing on disk.",
    )
    p.add_argument("--projects-root")
    p.add_argument("--registry")
    p.set_defaults(func=run)


def run(args: argparse.Namespace) -> int:
    print(f"Config file: {config_path()}")
    cfg = load_config()
    if not cfg:
        print("(no config; run: my-git-sync init)")
    else:
        for k in ("projects_root", "registry_path", "meta_repo_path"):
            if k in cfg:
                print(f"  {k} = {cfg[k]}")

    projects_root = resolve_projects_root(args.projects_root)
    if projects_root is None:
        return 0
    print(f"\nProjects folder: {projects_root}")
    reg_path = resolve_registry_path(args.registry, projects_root)
    if reg_path is None or not reg_path.exists():
        print("No registry on disk yet.")
        return 0
    print(f"Registry: {reg_path}")

    repos, _ = load_registry(reg_path)
    on_disk: list = []
    missing: list = []
    blocked: list = []
    for r in repos:
        dest = projects_root / r.name
        if is_git_repo(dest):
            on_disk.append(r)
        elif dest.exists():
            blocked.append(r)
        else:
            missing.append(r)

    print(f"\nRegistry repos: {len(repos)}")
    print(f"  on disk:   {len(on_disk)}")
    print(f"  missing:   {len(missing)}")
    print(f"  blocked:   {len(blocked)} (path exists but not a git repo)")

    if missing:
        print("\nMissing (run `my-git-sync ensure` to clone):")
        for r in missing:
            print(f"  - {r.name}: {r.url}")
    if blocked:
        print("\nBlocked:")
        for r in blocked:
            print(f"  - {r.name}: remove or move {projects_root / r.name}")

    extras = []
    if projects_root.exists():
        known = {r.name for r in repos}
        for child in projects_root.iterdir():
            if child.is_dir() and is_git_repo(child) and child.name not in known:
                extras.append(child)
    if extras:
        print("\nLocal clones not in registry (run `my-git-sync register`):")
        for c in extras:
            url = remote_url(c)
            print(f"  - {c.name}: {url or '(no origin)'}")
    return 0
