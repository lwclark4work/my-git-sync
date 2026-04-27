# Handoff

Short shared notes for whoever picks this repo up next (you, on a different machine, or a teammate).

## Now

- Project bootstrapped: Python CLI `my-git-sync` (also installable as `mgs`).
- Core commands: `init`, `sync`, `pull`, `push`, `ensure`, `add`, `register`, `status`, `config`.
- Registry schema is host-agnostic (`url` field). Legacy `github: "owner/repo"` shorthand is still accepted.

## Next

- **Try it on macOS.** Walkthrough lives at [docs/install-macos.md](docs/install-macos.md).
- (Optional) Publish to PyPI.
- (Optional) Add `examples/cursor/extension/` with a minimal Cursor / VS Code extension wrapping the CLI.
- (Optional) Add CI to run the test suite on push.

## Blocked / decisions

- _None._

## Last updated

- 2026-04-27 — Added `docs/install-macos.md` for macOS pickup.
- 2026-04-27 — Initial scaffold pushed to GitHub.
