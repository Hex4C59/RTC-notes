package main

import (
	"context"
	"net/http/httptest"
	"testing"
	"time"
)

func TestLoopback(t *testing.T) {
	if err := run(); err != nil {
		t.Fatal(err)
	}
}
func TestRoom(t *testing.T) {
	for _, tc := range []struct {
		method, path string
		code         int
		body         string
	}{
		{"GET", "/room/8", 200, "room=8\n"},
		{"GET", "/room/8?stall=1", 504, "room lookup timeout\n"},
		{"GET", "/room/9", 404, "404 page not found\n"},
		{"POST", "/room/8", 405, "GET only\n"},
	} {
		rec := httptest.NewRecorder()
		room(rec, httptest.NewRequest(tc.method, tc.path, nil))
		if rec.Code != tc.code || rec.Body.String() != tc.body {
			t.Fatalf("got %d %q", rec.Code, rec.Body.String())
		}
	}
}
func TestParentCancel(t *testing.T) {
	ctx, cancel := context.WithCancel(context.Background())
	cancel()
	req := httptest.NewRequest("GET", "/room/8?stall=1", nil).WithContext(ctx)
	rec := httptest.NewRecorder()
	done := make(chan struct{})
	go func() { defer close(done); room(rec, req) }()
	select {
	case <-done:
	case <-time.After(time.Second):
		t.Fatal("cancel ignored")
	}
	if rec.Body.Len() != 0 {
		t.Fatal("unexpected reply after cancellation")
	}
}
