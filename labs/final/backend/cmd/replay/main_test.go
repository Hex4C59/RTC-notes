package main

import (
	"bytes"
	"strings"
	"testing"
)

func TestRows(t *testing.T) {
	var out bytes.Buffer
	if err := run(strings.NewReader("0 r a p t\n0 r a p t\n"), &out); err != nil {
		t.Fatal(err)
	}
	if !strings.Contains(out.String(), "replay=true rooms=1 accepted=1 receipts=1") {
		t.Fatal(out.String())
	}
	if err := run(strings.NewReader("10 room a\n"), &out); err == nil {
		t.Fatal("accepted truncated input")
	}
}
