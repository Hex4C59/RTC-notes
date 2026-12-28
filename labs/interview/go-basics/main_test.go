package main

import (
	"slices"
	"testing"
)

func TestGo122(t *testing.T) {
	if got := loopValues(true); !slices.Equal(got, []int{1, 2, 3}) {
		t.Fatalf("short declaration: %v, expected Go 1.22 language semantics", got)
	}
	if got := loopValues(false); !slices.Equal(got, []int{3, 3, 3}) {
		t.Fatalf("assignment: %v", got)
	}
	if got := deferTrace(); !slices.Equal(got, []int{8, 7}) {
		t.Fatalf("deferred calls: %v", got)
	}
	if got := batch(); got != "ok(1),failed(sample),ok(3)" {
		t.Fatalf("failure handling: %s", got)
	}
}

func TestPrefix(t *testing.T) {
	cases := []struct {
		in  string
		n   int
		out string
		ok  bool
	}{
		{"", 0, "", true}, {"ok", -1, "", false}, {"房A", 3, "房", true},
		{"A房", 3, "A", true}, {"A房", 4, "A房", true}, {"房A", 2, "", true},
		{"\xff", 1, "", false}, {"A\u0301", 1, "A", true},
	}
	for _, c := range cases {
		if out, ok := prefix(c.in, c.n); out != c.out || ok != c.ok {
			t.Errorf("prefix(%q,%d) = %q,%v, want %q,%v", c.in, c.n, out, ok, c.out, c.ok)
		}
	}
}
