package main

import (
	"errors"
	"testing"
)

type deny struct{}

func (deny) Allowed(string) error { return ErrClosed }
func TestGate(t *testing.T) {
	if !errors.Is(enter(deny{}, "c"), ErrClosed) {
		t.Fatal("lost error")
	}
	if enter(Gate{}, "") == nil {
		t.Fatal("accepted empty user")
	}
	if enter(Gate{}, "ok") != nil {
		t.Fatal("rejected valid user")
	}
}
