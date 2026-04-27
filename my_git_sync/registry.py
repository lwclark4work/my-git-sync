"""Registry I/O: load, save, normalize, add entries.

The registry is a JSON file with this shape::

    {
      "version": 2,
      "repositories": [
        { "url": "https://gitlab.com/acme/proj.git",
          "folder": "proj", "branch": "main", "host": "gitlab" },
        { "url": "git@github.com:owner/repo.git" },
        { "github": "owner/legacy", "folder": "legacy" }
      ]
    }

`url` is the canonical field. The legacy `github: "owner/repo"` shorthand is
accepted for backward compatibility and is normalized to a full HTTPS URL on
read; rewrite with ``my-git-sync register`` or ``my-git-sync add`` if desired.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

GITHUB_SLUG_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")


@dataclass
class Repo:
    url: str
    folder: str | None = None
    branch: str | None = None
    host: str | None = None
    raw: dict[str, Any] = field(default_factory=dict)

    @property
    def name(self) -> str:
        if self.folder:
            return self.folder
        last = self.url.rstrip("/").rsplit("/", 1)[-1]
        if ":" in last and "/" not in last:
            last = last.rsplit(":", 1)[-1]
        if last.endswith(".git"):
            last = last[:-4]
        return last


def _normalize_entry(entry: dict[str, Any]) -> Repo | None:
    if entry.get("url"):
        url = str(entry["url"]).strip()
    elif entry.get("github"):
        slug = str(entry["github"]).strip()
        if not GITHUB_SLUG_RE.match(slug):
            return None
        url = f"https://github.com/{slug}.git"
    else:
        return None
    folder = entry.get("folder")
    branch = entry.get("branch")
    host = entry.get("host")
    return Repo(
        url=url,
        folder=folder,
        branch=branch,
        host=host,
        raw=dict(entry),
    )


def load_registry(path: Path) -> tuple[list[Repo], dict[str, Any]]:
    """Returns (normalized repos, raw dict)."""
    if not path.exists():
        raise FileNotFoundError(f"Registry not found: {path}")
    data = json.loads(path.read_text(encoding="utf-8"))
    repos: list[Repo] = []
    for entry in data.get("repositories", []):
        if not isinstance(entry, dict):
            continue
        r = _normalize_entry(entry)
        if r is not None:
            repos.append(r)
    return repos, data


def save_registry(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def add_repo_entry(
    data: dict[str, Any],
    url: str,
    folder: str | None = None,
    branch: str | None = None,
    host: str | None = None,
) -> bool:
    """Append a repo to data['repositories']. Returns True if added, False if duplicate URL."""
    data.setdefault("version", 2)
    repos = data.setdefault("repositories", [])
    for entry in repos:
        if not isinstance(entry, dict):
            continue
        existing = _normalize_entry(entry)
        if existing and existing.url == url:
            return False
    new_entry: dict[str, Any] = {"url": url}
    if folder:
        new_entry["folder"] = folder
    if branch:
        new_entry["branch"] = branch
    if host:
        new_entry["host"] = host
    repos.append(new_entry)
    return True


def starter_data() -> dict[str, Any]:
    return {"version": 2, "repositories": []}


def parse_url_or_slug(value: str) -> str:
    """Accept a GitHub owner/repo slug or any clone URL; return a clone URL."""
    value = value.strip()
    if GITHUB_SLUG_RE.match(value):
        return f"https://github.com/{value}.git"
    return value
