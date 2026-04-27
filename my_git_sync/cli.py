"""Top-level argparse dispatcher for my-git-sync."""

from __future__ import annotations

import argparse
import sys
from typing import Sequence

from . import __version__
from .commands import add as cmd_add
from .commands import config as cmd_config
from .commands import ensure as cmd_ensure
from .commands import init as cmd_init
from .commands import register as cmd_register
from .commands import status as cmd_status
from .commands import sync as cmd_sync


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="my-git-sync",
        description="Keep a fleet of Git repos cloned and synced across machines.",
    )
    p.add_argument(
        "--version", action="version", version=f"my-git-sync {__version__}"
    )
    sub = p.add_subparsers(dest="command", required=True)

    cmd_init.add_parser(sub)
    cmd_sync.add_parser(sub)
    cmd_ensure.add_parser(sub)
    cmd_add.add_parser(sub)
    cmd_register.add_parser(sub)
    cmd_status.add_parser(sub)
    cmd_config.add_parser(sub)

    return p


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    func = getattr(args, "func", None)
    if func is None:
        parser.print_help()
        return 2
    try:
        return int(func(args) or 0)
    except KeyboardInterrupt:
        print("Interrupted.", file=sys.stderr)
        return 130
