import os
from pathlib import Path

import pytest

from my_git_sync.config import (
    config_dir,
    load_dotenv,
    resolve_projects_root,
)


def test_resolve_projects_root_override():
    p = resolve_projects_root("/some/dir")
    assert p == Path("/some/dir")


def test_resolve_projects_root_env(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("MGS_PROJECTS_ROOT", "/from/env")
    p = resolve_projects_root()
    assert p == Path("/from/env")


def test_load_dotenv_does_not_overwrite_existing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    env = tmp_path / ".env"
    env.write_text(
        'MGS_PROJECTS_ROOT="/dotenv"\nFOO=bar\n# comment\nIGNORED\n',
        encoding="utf-8",
    )
    monkeypatch.setenv("MGS_PROJECTS_ROOT", "/preset")
    monkeypatch.delenv("FOO", raising=False)
    monkeypatch.chdir(tmp_path)
    set_now = load_dotenv()
    assert os.environ["MGS_PROJECTS_ROOT"] == "/preset"
    assert os.environ["FOO"] == "bar"
    assert "FOO" in set_now
    assert "MGS_PROJECTS_ROOT" not in set_now


def test_config_dir_named_correctly():
    d = config_dir()
    assert d.name == "my-git-sync"
