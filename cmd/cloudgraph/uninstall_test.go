package main

import (
	"os"
	"path/filepath"
	"strings"
	"testing"
)

// fakeCommands replaces helm and kubectl. Nothing on this machine is touched: the
// fakes are the only programs that can be found, and they only write down the call.
func fakeCommands(t *testing.T) func() string {
	t.Helper()
	dir := t.TempDir()
	log := filepath.Join(dir, "calls.txt")
	for _, name := range []string{"helm", "kubectl"} {
		script := "#!/bin/sh\necho \"" + name + " $*\" >> \"" + log + "\"\necho cloudgraph\n"
		if err := os.WriteFile(filepath.Join(dir, name), []byte(script), 0o755); err != nil {
			t.Fatal(err)
		}
	}
	t.Setenv("PATH", dir)
	return func() string {
		calls, _ := os.ReadFile(log)
		return string(calls)
	}
}

func TestUninstallRemovesOnlyCloudGraph(t *testing.T) {
	calls := fakeCommands(t)

	uninstallHelmRelease()
	deleteNamespace()

	want := []string{
		"helm list -n cloudgraph-system",
		"helm uninstall cloudgraph -n cloudgraph-system",
		"kubectl get namespace cloudgraph-system",
		"kubectl delete namespace cloudgraph-system --timeout=300s",
	}
	if got := strings.TrimSpace(calls()); got != strings.Join(want, "\n") {
		t.Errorf("unexpected commands:\n%s", got)
	}
}

func TestUninstallWithoutToolsDoesNothing(t *testing.T) {
	t.Setenv("PATH", t.TempDir())
	uninstallHelmRelease()
	deleteNamespace()
}
