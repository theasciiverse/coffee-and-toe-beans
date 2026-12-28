# Coffee and Toe Beans (Asciiverse packaging)

Natalie Lam's cat café (Go, Bubble Tea, MIT), packaged for the Asciiverse
catalog (id `coffee-and-toe-beans`, kind `game`, genre `simulation`). Not our
code: keep our changes small and separate, and list every one in PATCHES.md.

- `upstream` is github.com/natalielpx/coffee-and-toe-beans (branch `main`, no
  tags); ours is branch `asciiverse`, `origin`
  github.com/theasciiverse/coffee-and-toe-beans.
- Build: `go build -o out/coffee-and-toe-beans ./cmd/coffee-and-toe-beans`;
  test: `go vet ./... && go test ./...`; all six archives:
  `asciiverse/build.sh <tag> dist`.
- Play it by script: `python3 asciiverse/play-check.py out/coffee-and-toe-beans`
  (its own scratch folders, about a minute).
- State is in `$XDG_STATE_HOME/coffee-and-toe-beans`. `--fast` and `--time` use
  `save-test.json` there. Scripted runs set a scratch `HOME`,
  `XDG_STATE_HOME` and `XDG_CONFIG_HOME` in the same command.
- The picture is fixed at 104x42; there is no smaller layout.
- Release: tag `v<version>+<date of upstream's last commit>-av.<n>`, push it.
- Preview: `python3 asciiverse/record-preview.py out/coffee-and-toe-beans`.
- All words are in `content/`. After an upstream merge read the new ones: small
  children play this. Upstream plans seasons and festivities.
- Catalog drafts: `asciiverse/coffee-and-toe-beans.toml` and `.md`, copied to hub.
