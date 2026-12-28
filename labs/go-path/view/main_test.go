package main

import "testing"

func TestSnapshot(t *testing.T) {
	var r Room
	if r.Join("") || !r.Join("a") || r.Join("a") {
		t.Fatal("membership")
	}
	snapshot := r.Snapshot()
	snapshot[0] = "changed"
	if r.Members[0] != "a" {
		t.Fatal("snapshot changed room")
	}
	if _, ok := r.Muted["a"]; !ok {
		t.Fatal("missing entry")
	}
}
