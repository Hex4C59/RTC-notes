package main

import (
	"bytes"
	"encoding/json"
	"io"
	"os"
	"strings"
	"testing"
)

func TestScenario(t *testing.T) {
	file, err := os.Open("../../cases/restrict.jsonl")
	if err != nil {
		t.Fatal(err)
	}
	defer file.Close()
	var b bytes.Buffer
	if err := run(file, &b); err != nil {
		t.Fatal(err)
	}
	dec := json.NewDecoder(&b)
	codes := strings.Fields("observe observe observe observe ok ok ok blocked observe observe stale upgrade ok observe ok")
	for i, code := range codes {
		step := i + 1
		var l line
		if err := dec.Decode(&l); err != nil {
			t.Fatal(err)
		}
		if l.Step != step || l.Video.Code != code || l.Voice != (4 <= step && step <= 13) || l.Watch != (step >= 2) ||
			l.Video.Camera != (step == 5 || step == 13) || l.Video.Replay != (step == 7 || step == 15) {
			t.Fatalf("step %d %+v", step, l)
		}
		if (step >= 6 && step <= 9) != (l.Video.Until == 30100) {
			t.Fatalf("deadline %+v", l)
		}
	}
	if err := dec.Decode(&line{}); err != io.EOF {
		t.Fatal("extra output")
	}
}
func TestBadTrace(t *testing.T) {
	for _, str := range []string{"{}", "", `{"at":1,"room":{},"video":{}}`, `{"at":3}
{"at":2}
`} {
		if err := run(strings.NewReader(str), io.Discard); err == nil {
			t.Fatal(str)
		}
	}
}
