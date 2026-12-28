package video_test

import (
	"example.org/roomlab/contract"
	"example.org/roomlab/video"
	"fmt"
	"math"
	"testing"
)

func live() contract.View {
	return contract.View{Session: 1, Live: true, Watch: true, Holder: "a", Grant: 1, Publish: true, Phase: "speaking"}
}
func cmd(id, action string, seq, epoch int) video.Request {
	who := "a"
	if action == "block" {
		who = "host"
	}
	return video.Request{ID: id, Actor: who, Action: action, Version: 3, Session: 1, Grant: 1, Seq: seq, Epoch: epoch}
}
func must(t *testing.T, r video.Reply, code string, cam bool, epoch int, until int64, replay bool) {
	t.Helper()
	want := video.Reply{Code: code, Replay: replay, Camera: cam, Epoch: epoch, Until: until}
	if r != want {
		t.Fatalf("got %+v want %+v", r, want)
	}
}
func TestExpiry(t *testing.T) {
	var p video.Policy
	v := live()
	open := cmd("on", "on", 1, 0)
	open.Version = 2
	ban := cmd("ban", "block", 1, 0)
	attempt := cmd("again", "on", 2, 1)
	must(t, p.Update(1, v, &open), "ok", true, 0, 0, false)
	must(t, p.Update(100, v, &ban), "ok", false, 1, 30100, false)
	must(t, p.Update(200, v, &ban), "ok", false, 1, 30100, true)
	must(t, p.Update(210, v, &open), "ok", false, 1, 30100, true)
	must(t, p.Update(29100, v, &attempt), "blocked", false, 1, 30100, false)
	must(t, p.Update(30099, v, nil), "observe", false, 1, 30100, false)
	must(t, p.Update(30100, v, nil), "observe", false, 2, 0, false)
	must(t, p.Update(30100, v, &attempt), "blocked", false, 2, 0, true)
	must(t, p.Update(30100, v, &ban), "ok", false, 2, 0, true)
	attempt.ID = "late"
	must(t, p.Update(30101, v, &attempt), "stale", false, 2, 0, false)
	attempt.ID = "legacy"
	attempt.Version = 2
	attempt.Epoch = 0
	must(t, p.Update(30102, v, &attempt), "upgrade", false, 2, 0, false)
	attempt = cmd("new", "on", 3, 2)
	must(t, p.Update(30103, v, &attempt), "ok", true, 2, 0, false)
	older := cmd("older", "off", 2, 2)
	must(t, p.Update(30104, v, &older), "stale", true, 2, 0, false)
	off := cmd("off", "off", 4, 0)
	off.Version = 2
	must(t, p.Update(30105, v, &off), "ok", false, 2, 0, false)
}
func TestLongerBlockAndStaleWake(t *testing.T) {
	for n := 1; n <= 80; n++ {
		v := live()
		var p video.Policy
		start := int64(19*n + 7)
		later := start + int64(3+n%11)
		first := cmd("h1", "block", 3*n, 0)
		second := cmd("h2", "block", 3*n+1, 0)
		obsolete := cmd("h-old", "block", 3*n-1, 0)
		must(t, p.Update(start, v, &first), "ok", false, 1, start+30000, false)
		must(t, p.Update(later, v, &second), "ok", false, 2, later+30000, false)
		must(t, p.Update(later, v, &obsolete), "stale", false, 2, later+30000, false)
		must(t, p.Update(start+30000, v, nil), "observe", false, 2, later+30000, false)
		must(t, p.Update(later+29999, v, nil), "observe", false, 2, later+30000, false)
		must(t, p.Update(later+30000, v, nil), "observe", false, 3, 0, false)
	}
}
func TestNoPermissionAndNewGrant(t *testing.T) {
	v := live()
	for _, change := range []func(*contract.View){
		func(v *contract.View) { v.Watch = false },
		func(v *contract.View) { v.Publish = false },
		func(v *contract.View) { v.Phase = "revoking" },
		func(v *contract.View) { v.Live = false },
		func(v *contract.View) { v.Holder = "b" },
		func(v *contract.View) { v.Grant = 0 },
	} {
		var p video.Policy
		r := cmd("on", "on", 1, 0)
		must(t, p.Update(1, v, &r), "ok", true, 0, 0, false)
		bad := v
		change(&bad)
		must(t, p.Update(2, bad, nil), "observe", false, 0, 0, false)
		must(t, p.Update(3, bad, &r), "ok", false, 0, 0, true)
		r.ID = "denied"
		must(t, p.Update(4, bad, &r), "stale", false, 0, 0, false)
	}
	var p video.Policy
	b := cmd("block", "block", 1, 0)
	must(t, p.Update(1, v, &b), "ok", false, 1, 30001, false)
	second := v
	second.Grant = 3
	must(t, p.Update(2, second, nil), "observe", false, 0, 0, false)
	r := cmd("new", "on", 1, 0)
	r.Grant = 3
	must(t, p.Update(3, second, &r), "ok", true, 0, 0, false)
	must(t, p.Update(4, second, &b), "ok", true, 0, 0, true)
	b.ID = "late"
	must(t, p.Update(5, second, &b), "stale", true, 0, 0, false)
	second.Session++
	must(t, p.Update(6, second, nil), "observe", false, 0, 0, false)
	r.ID = "previous-session"
	must(t, p.Update(7, second, &r), "stale", false, 0, 0, false)
}
func TestInvalidAndConflict(t *testing.T) {
	v := live()
	var p video.Policy
	open := cmd("on", "on", 1, 0)
	must(t, p.Update(100, v, &open), "ok", true, 0, 0, false)
	invalid := open
	invalid.Seq = 2
	must(t, p.Update(100, v, &invalid), "conflict", true, 0, 0, false)
	invalid.Version = 1
	must(t, p.Update(100, v, &invalid), "unsupported", true, 0, 0, false)
	invalid.Version = 3
	invalid.Actor = "b"
	must(t, p.Update(100, v, &invalid), "denied", true, 0, 0, false)
	invalid.Actor = "a"
	invalid.Action = "block"
	must(t, p.Update(100, v, &invalid), "denied", true, 0, 0, false)
	invalid.Actor = "host"
	invalid.Seq = 0
	must(t, p.Update(100, v, &invalid), "invalid", true, 0, 0, false)
	invalid = cmd("host", "block", 1, 0)
	invalid.Version = 2
	must(t, p.Update(100, v, &invalid), "unsupported", true, 0, 0, false)
	must(t, p.Update(99, v, nil), "clock", true, 0, 0, false)
	must(t, p.Update(math.MaxInt64, v, nil), "clock", true, 0, 0, false)
}
func TestConcurrentIdempotence(t *testing.T) {
	v := live()
	var p video.Policy
	b := cmd("same", "block", 1, 0)
	out := make(chan video.Reply, 32)
	start := make(chan struct{})
	for i := 0; i < 32; i++ {
		go func() { <-start; out <- p.Update(100, v, &b) }()
	}
	close(start)
	count := 0
	for i := 0; i < 32; i++ {
		r := <-out
		if !r.Replay {
			count++
		}
		must(t, r, "ok", false, 1, 30100, r.Replay)
	}
	if count != 1 {
		t.Fatal(count)
	}
}
func TestOffWinsBySequence(t *testing.T) {
	v := live()
	var p video.Policy
	completed := make(chan bool, 40)
	for i := 1; i <= 40; i++ {
		r := cmd(fmt.Sprint(i), "on", i, 0)
		if i == 40 {
			r.Action = "off"
		}
		go func(req video.Request) { p.Update(1, v, &req); completed <- true }(r)
	}
	for i := 1; i <= 40; i++ {
		<-completed
	}
	must(t, p.Update(2, v, nil), "observe", false, 0, 0, false)
}
