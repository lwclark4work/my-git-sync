# my-git-sync

Keep a fleet of Git repos cloned and synced across machines. Host-agnostic — works with **GitHub, GitLab, Bitbucket, Gitea, self-hosted**, anything `git` can clone (HTTPS or SSH).

A single committed JSON registry lists every repository that should exist on every machine. The CLI clones what is missing and pulls/pushes everything that is already there.

## Why

You move between two or more computers and want every project to be present and up to date on each, without manually cloning new repos on the second machine. `my-git-sync` is the one tiny tool you run after a `git pull` of your registry.

## Install

```bash
pip install my-git-sync
```

That installs two equivalent commands: `my-git-sync` and the short alias `mgs`.

Requirements: **Python 3.9+** and **`git`** on your `PATH`. No other runtime dependencies.

## Quick start

```bash
my-git-sync init                     # interactive: pick projects folder + registry path
my-git-sync add owner/repo           # GitHub shorthand
my-git-sync add https://gitlab.com/acme/proj.git
my-git-sync add git@github.com:acme/private.git
my-git-sync ensure                   # clone any registry repos that are not on disk
my-git-sync sync                     # pull + push every repo under the projects folder
```

On a second machine, after installing and running `my-git-sync init`:

```bash
my-git-sync sync                     # clones everything in the registry, then pulls/pushes
```

## Concepts

- **Projects folder** — the directory that contains your repos. Each immediate subdirectory is one git checkout.
- **Registry** — a JSON file listing every repo that should exist under your projects folder. Commit it somewhere (its own repo, or alongside one of your projects) so other machines can `git pull` it.
- **Meta repo (optional)** — point `my-git-sync` at the directory of the repo holding your registry, and `sync` will `git pull && git push` that repo first so the registry is fresh before cloning anything new.

## Registry schema

```json
{
  "version": 2,
  "repositories": [
    {
      "url": "https://gitlab.com/acme/myapp.git",
      "folder": "myapp",
      "branch": "main",
      "host": "gitlab"
    },
    { "url": "git@github.com:owner/repo.git" },
    { "github": "owner/legacy-repo" }
  ]
}
```

Field rules:

- **`url`** — canonical, accepted by `git clone`. Required for new entries.
- **`folder`** — local folder name (defaults to the repo name in the URL).
- **`branch`** — optional default branch to clone.
- **`host`** — optional label, informational only (`github`, `gitlab`, …).
- **`github: "owner/repo"`** — legacy GitHub-only shorthand. Still accepted; normalized to `https://github.com/owner/repo.git` on read.

## Commands

| Command | What it does |
|---|---|
| `my-git-sync init` | One-time setup: pick projects folder, optional meta repo, registry path. |
| `my-git-sync status` | Show config, list missing / blocked / unregistered repos. |
| `my-git-sync sync` | Meta pull/push -> ensure (clone missing) -> pull/push every repo. |
| `my-git-sync pull` | Same flow, pull only. |
| `my-git-sync push` | Same flow, push only. |
| `my-git-sync ensure` | Clone any registry repos that are not yet on disk. |
| `my-git-sync add <url\|owner/repo>` | Append a repo to the registry. `--folder`, `--branch`, `--host` optional. |
| `my-git-sync register` | Scan the projects folder and add any local clones missing from the registry. |
| `my-git-sync config get [key]` / `set <key> <value>` / `path` | Inspect or edit the per-machine config file. |

Common flags on the sync commands:

- `--projects-root <path>` — override the configured projects folder for one run.
- `--registry <path>` — override the configured registry path.
- `--skip-ensure` — do not clone missing repos first.
- `--skip-meta` — do not pull/push the meta repo first.

## Configuration

Per-machine, in this order (first match wins):

1. CLI flag (e.g. `--projects-root`).
2. `MGS_PROJECTS_ROOT` environment variable. Also loaded from a `.env` file in the current directory if present (existing variables are not overwritten).
3. Per-machine config file:
   - **Windows**: `%APPDATA%\my-git-sync\config.json`
   - **macOS**: `~/Library/Application Support/my-git-sync/config.json`
   - **Linux**: `$XDG_CONFIG_HOME/my-git-sync/config.json` or `~/.config/my-git-sync/config.json`

Example config:

```json
{
  "projects_root": "/home/me/code",
  "registry_path": "/home/me/code/my-fleet/registry.json",
  "meta_repo_path": "/home/me/code/my-fleet"
}
```

## Authentication

`my-git-sync` does not handle credentials. It calls your local `git`, so it inherits whatever auth you already have:

- **HTTPS** — Git Credential Manager (Windows), `osxkeychain` (macOS), `libsecret`/`store` (Linux), or your token cache.
- **SSH** — your `~/.ssh/` keys and `ssh-agent`.

Mixing is fine: HTTPS for some repos, SSH for others.

## Editor integrations

Optional, fully separate from the core tool:

- **VS Code / Cursor tasks**: copy `examples/vscode/tasks.json` into your workspace `.vscode/` folder.
- **Cursor rules**: drop `examples/cursor/rules/project-handoff.mdc` into a project's `.cursor/rules/` if you want the handoff rhythm.

## Two-machine workflow

1. **Machine A**, first time:
   ```bash
   pip install my-git-sync
   my-git-sync init
   my-git-sync add owner/my-fleet               # if your registry lives in its own repo
   my-git-sync ensure
   ```
2. Add real projects to the registry:
   ```bash
   my-git-sync add https://gitlab.com/acme/projA.git
   my-git-sync add owner/projB
   git -C path/to/my-fleet add registry.json && git -C path/to/my-fleet commit -m "add projA, projB" && git -C path/to/my-fleet push
   ```
3. **Machine B**:
   ```bash
   pip install my-git-sync
   my-git-sync init
   my-git-sync sync                              # clones everything in the registry, then pulls/pushes
   ```

## Development

```bash
git clone https://github.com/lwclark4work/my-git-sync.git
cd my-git-sync
python -m venv .venv && .venv\Scripts\activate    # Windows PowerShell
pip install -e ".[dev]"
pytest -q
```

## License

MIT — see [LICENSE](LICENSE).
