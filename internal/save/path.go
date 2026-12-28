package save

import (
	"errors"
	"io/fs"
	"os"
	"path/filepath"
	"runtime"
)

// folder is the café's own folder inside the state folder.
const folder = "coffee-and-toe-beans"

// Path is where the save lives: $XDG_STATE_HOME/coffee-and-toe-beans/save.json,
// or without that variable ~/.local/state on Linux and macOS and
// %LOCALAPPDATA% on Windows.
func Path() (string, error) {
	dir := os.Getenv("XDG_STATE_HOME")
	if !filepath.IsAbs(dir) {
		dir = ""
	}
	if dir == "" && runtime.GOOS == "windows" {
		dir = os.Getenv("LOCALAPPDATA")
	}
	if dir == "" {
		home, err := os.UserHomeDir()
		if err != nil {
			return "", err
		}
		dir = filepath.Join(home, ".local", "state")
	}
	return filepath.Join(dir, folder, "save.json"), nil
}

// Adopt copies the save that upstream's builds keep in the config folder to
// path, once: when the café has no folder of its own yet. The old save stays
// where it is. It returns the old save's name, or "" if nothing was copied.
func Adopt(path string) (string, error) {
	dir := filepath.Dir(path)
	if _, err := os.Stat(dir); !errors.Is(err, fs.ErrNotExist) {
		return "", err
	}
	config, err := os.UserConfigDir()
	if err != nil {
		return "", nil // no config folder, so no old save
	}
	old := filepath.Join(config, folder, "save.json")
	raw, err := os.ReadFile(old)
	if errors.Is(err, fs.ErrNotExist) {
		return "", nil
	}
	if err != nil {
		return "", err
	}
	if err := os.MkdirAll(dir, 0o755); err != nil {
		return "", err
	}
	return old, os.WriteFile(path, raw, 0o644)
}
