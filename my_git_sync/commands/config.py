"""`my-git-sync config` -- read or write a single config key."""

from __future__ import annotations

import argparse
import json

from ..config import config_path, load_config, save_config


def add_parser(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("config", help="Read or write config keys.")
    sp = p.add_subparsers(dest="action", required=True)

    pg = sp.add_parser("get", help="Print one key (or all keys, if omitted).")
    pg.add_argument("key", nargs="?")
    pg.set_defaults(func=_get)

    ps = sp.add_parser("set", help="Set one key.")
    ps.add_argument("key")
    ps.add_argument("value")
    ps.set_defaults(func=_set)

    pp = sp.add_parser("path", help="Print the config file path.")
    pp.set_defaults(func=_path)


def _get(args: argparse.Namespace) -> int:
    cfg = load_config()
    if args.key:
        if args.key in cfg:
            print(cfg[args.key])
            return 0
        return 1
    print(json.dumps(cfg, indent=2))
    return 0


def _set(args: argparse.Namespace) -> int:
    cfg = load_config()
    cfg[args.key] = args.value
    saved = save_config(cfg)
    print(f"Saved {args.key} -> {saved}")
    return 0


def _path(args: argparse.Namespace) -> int:
    print(config_path())
    return 0
