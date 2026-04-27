"""`my-git-sync add` -- append a repo to the registry."""

from __future__ import annotations

import argparse

from ..config import resolve_projects_root, resolve_registry_path
from ..registry import (
    add_repo_entry,
    load_registry,
    parse_url_or_slug,
    save_registry,
    starter_data,
)


def add_parser(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser(
        "add",
        help="Add a repo to your registry (clone URL or owner/repo for GitHub).",
    )
    p.add_argument(
        "repo",
        help="Clone URL (https://... or git@...) or 'owner/repo' for GitHub.",
    )
    p.add_argument("--folder", help="Local folder name (defaults to repo name).")
    p.add_argument("--branch", help="Optional default branch to clone.")
    p.add_argument(
        "--host",
        help="Optional host label (github, gitlab, bitbucket, gitea, ...).",
    )
    p.add_argument(
        "--registry", help="Path to registry file (overrides config)."
    )
    p.set_defaults(func=run)


def run(args: argparse.Namespace) -> int:
    projects_root = resolve_projects_root()
    reg_path = resolve_registry_path(args.registry, projects_root)
    if reg_path is None:
        print(
            "No registry configured. "
            "Run: my-git-sync init  (or pass --registry)"
        )
        return 1

    if reg_path.exists():
        _, data = load_registry(reg_path)
    else:
        data = starter_data()

    url = parse_url_or_slug(args.repo)
    added = add_repo_entry(
        data, url=url, folder=args.folder, branch=args.branch, host=args.host
    )
    if not added:
        print(f"Already in registry: {url}")
        return 0
    save_registry(reg_path, data)
    print(f"Added: {url} -> {reg_path}")
    return 0
