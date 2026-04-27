"""Configuration: per-machine settings, env vars, and .env loading."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

APP_NAME = "my-git-sync"
CONFIG_FILENAME = "config.json"
ENV_VAR_PROJECTS_ROOT = "MGS_PROJECTS_ROOT"


def config_dir() -> Path:
    """Per-user config directory for my-git-sync."""
    if sys.platform == "win32":
        base = os.environ.get("APPDATA")
        if base:
            return Path(base) / APP_NAME
        return Path.home() / "AppData" / "Roaming" / APP_NAME
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / APP_NAME
    xdg = os.environ.get("XDG_CONFIG_HOME")
    if xdg:
        return Path(xdg) / APP_NAME
    return Path.home() / ".config" / APP_NAME


def config_path() -> Path:
    return config_dir() / CONFIG_FILENAME


def load_config() -> dict[str, Any]:
    path = config_path()
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def save_config(data: dict[str, Any]) -> Path:
    path = config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return path


def load_dotenv(start: Path | None = None) -> dict[str, str]:
    """Load a .env file from start (or cwd) without overwriting existing env vars.

    Returns the dict of variables this call set on os.environ.
    """
    base = Path(start) if start else Path.cwd()
    env_path = base / ".env"
    if not env_path.exists():
        return {}
    set_now: dict[str, str] = {}
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if not key or key in os.environ:
            continue
        os.environ[key] = value
        set_now[key] = value
    return set_now


def resolve_projects_root(override: str | None = None) -> Path | None:
    if override:
        return Path(override).expanduser()
    load_dotenv()
    env_value = os.environ.get(ENV_VAR_PROJECTS_ROOT)
    if env_value:
        return Path(env_value).expanduser()
    cfg = load_config()
    cfg_value = cfg.get("projects_root")
    if cfg_value:
        return Path(cfg_value).expanduser()
    return None


def resolve_registry_path(
    override: str | None = None, projects_root: Path | None = None
) -> Path | None:
    if override:
        return Path(override).expanduser()
    cfg = load_config()
    cfg_value = cfg.get("registry_path")
    if cfg_value:
        return Path(cfg_value).expanduser()
    if projects_root:
        candidate = projects_root / "registry.json"
        if candidate.exists():
            return candidate
    return None


def resolve_meta_repo_path() -> Path | None:
    cfg = load_config()
    cfg_value = cfg.get("meta_repo_path")
    if cfg_value:
        return Path(cfg_value).expanduser()
    return None
