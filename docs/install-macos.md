# Install on macOS

A complete walkthrough for setting up `my-git-sync` on a fresh Mac, including the option to resume an existing registry from another machine.

## Prerequisites

Open Terminal and check:

```bash
python3 --version    # need 3.9 or newer
git --version        # any modern git is fine
```

If `python3` is missing or too old, install via Homebrew:

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
brew install python pipx
pipx ensurepath
```

Restart Terminal after `pipx ensurepath` so `~/.local/bin` lands on your `PATH`.

## Install the CLI

Recommended (isolated install, single command on `PATH`):

```bash
pipx install git+https://github.com/lwclark4work/my-git-sync.git
```

Or with plain pip:

```bash
python3 -m pip install --user git+https://github.com/lwclark4work/my-git-sync.git
```

Verify:

```bash
my-git-sync --version
mgs --help                  # `mgs` is the short alias
```

## First-time setup

```bash
my-git-sync init
```

Three prompts:

1. **Projects folder** — where each repo will live as an immediate subfolder. Typical macOS picks: `~/Projects`, `~/Developer`, `~/code`. The init step will offer to create the folder if it does not exist.
2. **Meta repo path (optional)** — directory of a repo that holds the registry. When set, `sync` will `git pull && git push` this repo first so the registry is fresh before cloning anything new. Leave blank if you don’t want a meta repo.
3. **Registry path** — where the JSON list of repos lives. Defaults to `<projects>/registry.json` if no meta repo, otherwise inside the meta repo.

The per-machine config is written to `~/Library/Application Support/my-git-sync/config.json`.

## Two paths from here

### Path A — start fresh

```bash
my-git-sync add owner/repo                                # GitHub shorthand
my-git-sync add https://gitlab.com/group/proj.git         # any host
my-git-sync add git@github.com:owner/private.git          # SSH
my-git-sync ensure                                        # clone each entry
my-git-sync sync                                          # then pull/push everything
```

### Path B — reuse an existing registry from another machine

If you already have a meta repo on another computer with a registry committed to it (for example a `Cursor-Sync`-style setup), clone it on the Mac and point `my-git-sync` at it:

```bash
cd ~/Projects                                                    # or wherever your projects folder is
git clone https://github.com/<your-username>/<meta-repo>.git
my-git-sync config set registry_path  "$HOME/Projects/<meta-repo>/projects.registry.json"
my-git-sync config set meta_repo_path "$HOME/Projects/<meta-repo>"
my-git-sync status                                               # see registry vs disk
my-git-sync sync                                                 # clones missing, then pulls/pushes
```

The legacy `github: "owner/repo"` shorthand in older registries is read automatically — no edits required.

> **Note:** different machines can use different registry paths and even different registries. Path B just happens to be the easiest way to mirror an existing setup.

## Authentication

`my-git-sync` never stores credentials — it shells out to `git` and inherits whatever you already have configured.

**GitHub HTTPS** (easiest path):

```bash
brew install gh
gh auth login          # GitHub.com -> HTTPS -> login with browser
gh auth setup-git      # configures Git to use your token automatically
```

**SSH** (one-time):

```bash
ssh-keygen -t ed25519 -C "your-email@example.com"
cat ~/.ssh/id_ed25519.pub      # paste into GitHub > Settings > SSH keys
ssh -T git@github.com          # quick test
```

Mixing is fine — HTTPS for some repos, SSH for others.

## Common snags

| Symptom | Fix |
|---|---|
| `my-git-sync: command not found` after install | `~/.local/bin` is not on PATH. Run `pipx ensurepath` (or add it to your shell rc) and restart Terminal. |
| `xcrun: error: invalid active developer path` on git operations | Install Apple Command Line Tools: `xcode-select --install`. |
| Push prompts for password every time on HTTPS repos | Let `gh` set up the credential helper: `gh auth setup-git`. |
| `git clone` exits with `Repository not found` for a private repo | Auth not set up for that host yet (run `gh auth login` or add an SSH key). |

## Day-to-day

```bash
my-git-sync status            # what would change?
my-git-sync sync              # pull + push everything (and clone anything new)
my-git-sync pull              # pull only
my-git-sync push              # push only
my-git-sync add <url>         # register a new repo
my-git-sync register          # detect local clones missing from the registry
my-git-sync config get        # show current config
my-git-sync config path       # print the config file path
```

## Uninstall

```bash
pipx uninstall my-git-sync          # if installed via pipx
# or
python3 -m pip uninstall my-git-sync # if installed via pip --user

rm -rf "$HOME/Library/Application Support/my-git-sync"   # config (optional)
```
