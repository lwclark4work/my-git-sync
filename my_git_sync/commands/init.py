"""`my-git-sync init` -- one-time interactive setup."""

from __future__ import annotations

import argparse
from pathlib import Path

from ..config import APP_NAME, config_path, load_config, save_config
from ..registry import save_registry, starter_data


def add_parser(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser(
        "init",
        help="One-time setup: pick projects folder and registry location.",
    )
    p.add_argument("--projects-root", help="Set projects folder non-interactively.")
    p.add_argument("--registry", help="Set registry path non-interactively.")
    p.add_argument(
        "--meta-repo",
        help=(
            "Optional: directory of a meta repo that holds the registry; "
            "pulled/pushed during sync."
        ),
    )
    p.set_defaults(func=run)


def _prompt(prompt: str, default: str | None = None) -> str:
    suffix = f" [{default}]" if default else ""
    while True:
        answer = input(f"{prompt}{suffix}: ").strip()
        if answer:
            return answer
        if default is not None:
            return default


def run(args: argparse.Namespace) -> int:
    cfg = load_config()
    print(f"{APP_NAME} setup")
    print(f"Config file: {config_path()}")
    print()

    projects_root = args.projects_root
    if not projects_root:
        current = cfg.get("projects_root")
        projects_root = _prompt(
            "Projects folder (each subfolder is a git repo)", current
        )
    pr_path = Path(projects_root).expanduser()
    if not pr_path.exists():
        ans = _prompt(f"{pr_path} does not exist. Create it? (y/N)", "n").lower()
        if ans.startswith("y"):
            pr_path.mkdir(parents=True, exist_ok=True)
        else:
            print("Aborted.")
            return 1
    cfg["projects_root"] = str(pr_path)

    meta = args.meta_repo
    if meta is None and not args.registry:
        current = cfg.get("meta_repo_path", "")
        ans = _prompt(
            "Optional: meta repo path that holds your registry "
            "(blank to skip)",
            current,
        )
        meta = ans or None
    if meta:
        cfg["meta_repo_path"] = str(Path(meta).expanduser())

    registry = args.registry
    if not registry:
        if cfg.get("meta_repo_path"):
            default_reg = str(
                Path(cfg["meta_repo_path"]).expanduser() / "registry.json"
            )
        else:
            default_reg = str(pr_path / "registry.json")
        current = cfg.get("registry_path", default_reg)
        registry = _prompt("Registry path", current)
    reg_path = Path(registry).expanduser()
    cfg["registry_path"] = str(reg_path)

    if not reg_path.exists():
        ans = _prompt(
            f"{reg_path} does not exist. Create empty registry there? (Y/n)", "y"
        ).lower()
        if ans.startswith("y") or ans == "":
            save_registry(reg_path, starter_data())
            print(f"Created starter registry at {reg_path}")

    saved = save_config(cfg)
    print()
    print(f"Saved config: {saved}")
    print(f"  projects_root = {cfg['projects_root']}")
    print(f"  registry_path = {cfg['registry_path']}")
    if cfg.get("meta_repo_path"):
        print(f"  meta_repo_path = {cfg['meta_repo_path']}")
    return 0
