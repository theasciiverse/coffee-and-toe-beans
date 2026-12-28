# Changes from upstream

This is the Asciiverse packaging of
[Coffee and Toe Beans](https://github.com/natalielpx/coffee-and-toe-beans) by
Natalie Lam, a quiet cat café for the terminal in Go (MIT, `LICENSE`). Upstream
is the `upstream` remote and has no tags or releases; this build is `main` at
2197450 (November 19, 2026): version 1, as upstream's `PROGRESS.md` calls it,
and the journal that came after. The `asciiverse` branch carries the changes
below. The room, the cats, the pace and all texts are upstream's.

## Code

- **State folder** (`internal/save/path.go`, new; `internal/save/save.go`,
  `cmd/coffee-and-toe-beans/main.go`): the save is in
  `$XDG_STATE_HOME/coffee-and-toe-beans` (default
  `~/.local/state/coffee-and-toe-beans`; Windows
  `%LOCALAPPDATA%\coffee-and-toe-beans`) instead of the config folder. A save in
  the old place is copied once and stays where it was.
- **Session log** (`internal/session/log.go`, `internal/game/log.go`, new; one
  line each in `internal/game`, `internal/ui`, `cmd/coffee-and-toe-beans`):
  `LOG_LEVEL=info coffee-and-toe-beans 2>cafe.log` has the visit, orders, cat
  moments and settings; `debug` adds keys and the state twice a second.

The game opens no connections. It builds for Windows as it is; upstream
releases for Linux and macOS and points Windows to WSL.

## Packaging

- Upstream's workflows are removed on this branch (its release workflow starts
  on tags like ours).
- `.github/workflows/asciiverse-release.yml`, `asciiverse/build.sh` (new): av
  archives for Linux (static), macOS and Windows, on x86-64 and ARM64, plus
  SHA256SUMS, on a `*-av.*` tag. Upstream's working notes (`PROGRESS.md`,
  `brief.md`, `gameplay.md`) stay in the repository and out of the archives.
- `.github/workflows/asciiverse-smoke.yml`, `asciiverse/smoke-local.py`,
  `asciiverse/play-check.py`, `asciiverse/cafe.py` (new): hub's smoke test
  against this repo's own release, then a few minutes in the café by script:
  a drink, settings, the cat cards, coming back, a cat.
- `asciiverse/record-preview.py` (new): the catalog preview, a visit at 104x42
  of which every frame is cut to 100x30.
- `asciiverse/coffee-and-toe-beans.toml`, `.md`, `.cast` (new): the catalog
  manifest, store page and preview.
- `README.md`: how to get this edition, where the save is, the log.
- `CLAUDE.md`, `PATCHES.md`, `UPSTREAM.md` (new): notes.
