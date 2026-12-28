package save

import (
	"os"
	"path/filepath"
	"testing"
)

// scratch points every folder the save could be in at a temporary one.
func scratch(t *testing.T) string {
	t.Helper()
	home := t.TempDir()
	for name, dir := range map[string]string{
		"HOME": "", "USERPROFILE": "", "XDG_CONFIG_HOME": "config", "APPDATA": "config",
		"XDG_STATE_HOME": "state", "LOCALAPPDATA": "local",
	} {
		t.Setenv(name, filepath.Join(home, dir))
	}
	return home
}

func TestTheSaveIsInTheStateFolder(t *testing.T) {
	home := scratch(t)
	got, err := Path()
	if want := filepath.Join(home, "state", folder, "save.json"); err != nil || got != want {
		t.Errorf("got %q, %v; want %q", got, err, want)
	}
}

func TestAnOldSaveIsCopiedOnce(t *testing.T) {
	scratch(t)
	path, err := Path()
	if err != nil {
		t.Fatal(err)
	}
	if old, err := Adopt(path); old != "" || err != nil {
		t.Fatalf("nothing to copy, got %q, %v", old, err)
	}
	config, err := os.UserConfigDir()
	if err != nil {
		t.Fatal(err)
	}
	upstream := filepath.Join(config, folder, "save.json")
	if err := Write(upstream, sample()); err != nil {
		t.Fatal(err)
	}
	if old, err := Adopt(path); old != upstream || err != nil {
		t.Fatalf("got %q, %v; want %q", old, err, upstream)
	}
	if d, st, _, err := Load(path, now); err != nil || st != Loaded || d.Visits != 3 {
		t.Fatalf("the copy doesn't load: %v, %v", st, err)
	}
	if _, err := os.Stat(upstream); err != nil {
		t.Error("the old save should stay where it is")
	}
	// Deleting the save starts afresh: the old one doesn't come back.
	if err := os.Remove(path); err != nil {
		t.Fatal(err)
	}
	if old, err := Adopt(path); old != "" || err != nil {
		t.Errorf("copied again: %q, %v", old, err)
	}
}
