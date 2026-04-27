"""Smoke tests for the CLI dispatcher."""

from __future__ import annotations

import pytest

from my_git_sync.cli import build_parser, main


def test_help_runs():
    with pytest.raises(SystemExit) as exc:
        main(["--help"])
    assert exc.value.code == 0


def test_version_runs(capsys: pytest.CaptureFixture[str]):
    with pytest.raises(SystemExit) as exc:
        main(["--version"])
    assert exc.value.code == 0
    out = capsys.readouterr().out
    assert "my-git-sync" in out


def test_subcommands_registered():
    parser = build_parser()
    subparsers_action = next(
        a for a in parser._actions if hasattr(a, "choices") and a.choices
    )
    expected = {
        "init",
        "sync",
        "pull",
        "push",
        "ensure",
        "add",
        "register",
        "status",
        "config",
    }
    assert expected.issubset(set(subparsers_action.choices))
