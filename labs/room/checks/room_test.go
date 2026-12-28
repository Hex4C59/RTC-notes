package checks

import (
	"context"
	"errors"
	c "example.org/roomlab/contract"
	"fmt"
	"sync"
	"testing"
	"time"
)

type fixture struct {
	t   *testing.T
	e   *c.Env
	svc c.Service
}

func setup(t *testing.T) *fixture {
	t.Helper()
	env := c.NewEnv()
	f := &fixture{t, env, newService(env)}
	t.Cleanup(func() {
		f.svc.Close()
		if n := f.e.Workers.Load(); n != 0 {
			t.Errorf("workers left: %d", n)
		}
	})
	return f
}
func command(id, actor, action, target string, session, grant int) c.Command {
	return c.Command{ID: id, Actor: actor, Action: action, Target: target, Session: session, Grant: grant}
}
func (f *fixture) want(cmd c.Command, code string) c.Reply {
	f.t.Helper()
	ctx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
	defer cancel()
	r, err := f.svc.Do(ctx, cmd)
	if err != nil || r.Code != code {
		f.t.Fatalf("%+v: got %+v %v want %s", cmd, r, err, code)
	}
	return r
}
func (f *fixture) begin() {
	f.want(command("s", "host", "start", "", 1, 0), "ok")
	for _, u := range []string{"a", "b"} {
		f.want(command("j", u, "join", "", 1, 0), "ok")
		f.want(command("ask", u, "ask", "", 1, 0), "ok")
	}
}
func (f *fixture) approve() int {
	r := f.want(command("p", "host", "approve", "a", 1, 0), "ok")
	if r.Grant == 0 || !f.e.Media.CanSend(1, "a", r.Grant) {
		f.t.Fatal("no grant")
	}
	return r.Grant
}

func TestLifecycle(t *testing.T) {
	f := setup(t)
	f.want(command("illegal", "a", "start", "", 1, 0), "denied")
	f.begin()
	f.want(command("bad", "b", "approve", "a", 1, 0), "denied")
	f.want(command("r", "host", "reject", "b", 1, 0), "ok")
	f.want(command("p2", "host", "approve", "b", 1, 0), "missing")
	grant := f.approve()
	f.want(command("bad-down", "b", "down", "a", 1, grant), "denied")
	if !f.e.Media.CanSend(1, "a", grant) {
		t.Fatal("revoked by third party")
	}
	f.want(command("resume", "a", "resume", "", 1, 0), "ok")
	f.want(command("down", "a", "down", "a", 1, grant), "ok")
	v := f.e.Inspect("a")
	if !v.Watch || v.Publish || v.Phase != "idle" || f.e.Media.CanSend(1, "a", grant) {
		t.Fatal(v)
	}
	f.want(command("leave", "a", "leave", "", 1, 0), "ok")
	f.want(command("again", "a", "resume", "", 1, 0), "denied")
	if f.e.Inspect("a").Watch {
		t.Fatal("still watching after leave")
	}
	f.want(command("stop", "host", "stop", "", 1, 0), "ok")
	if f.e.Inspect("b").Watch {
		t.Fatal("watch after stop")
	}
}
func TestCompete(t *testing.T) {
	for n := 0; n < 20; n++ {
		f := setup(t)
		f.begin()
		start := make(chan struct{})
		results := make(chan string, 2)
		for _, who := range []string{"a", "b"} {
			go func(user string) {
				<-start
				r, err := f.svc.Do(context.Background(), command("approve-"+user, "host", "approve", user, 1, 0))
				if err != nil {
					results <- err.Error()
					return
				}
				results <- r.Code
			}(who)
		}
		close(start)
		a, b := <-results, <-results
		if !((a == "ok" && b == "busy") || (a == "busy" && b == "ok")) {
			t.Fatalf("%s %s", a, b)
		}
		if f.e.Inspect("a").Publish == f.e.Inspect("b").Publish || f.e.Media.Changes() != 1 {
			t.Fatal("not exactly one publisher")
		}
		f.svc.Close()
	}
}
func TestReplyLostAndRetry(t *testing.T) {
	f := setup(t)
	f.begin()
	cmd := command("p", "host", "approve", "a", 1, 0)
	f.e.Lost.Store(true)
	if _, err := f.svc.Do(context.Background(), cmd); !errors.Is(err, c.ErrLost) {
		t.Fatalf("lost reply: %v", err)
	}
	r := f.want(cmd, "ok")
	if !r.Replay || !f.e.Media.CanSend(1, "a", r.Grant) || f.e.Media.Changes() != 1 {
		t.Fatal("duplicate side effect")
	}
	cmd.Target = "b"
	f.want(cmd, "conflict")
	f.want(command("d", "host", "down", "a", 1, r.Grant), "ok")
	cmd.Target = "a"
	f.want(cmd, "ok")
	if f.e.Media.CanSend(1, "a", r.Grant) {
		t.Fatal("history is not current permission")
	}
}
func TestRevokePendingRestart(t *testing.T) {
	f := setup(t)
	f.begin()
	grant := f.approve()
	f.e.Media.Down.Store(true)
	req := command("d", "a", "down", "a", 1, grant)
	f.want(req, "pending")
	if !f.e.Inspect("a").Watch || !f.e.Media.CanSend(1, "a", grant) {
		t.Fatal("timeout was hidden")
	}
	f.want(command("pb", "host", "approve", "b", 1, 0), "busy")
	f.svc.Close()
	if f.e.Workers.Load() != 0 {
		t.Fatal("old worker alive")
	}
	f.svc = newService(f.e)
	f.e.Media.Down.Store(false)
	f.want(command("fix", "system", "repair", "", 1, 0), "ok")
	if f.e.Media.CanSend(1, "a", grant) || !f.e.Inspect("a").Watch {
		t.Fatal("failed recovery")
	}
	if !f.want(req, "pending").Replay {
		t.Fatal("expected original historical reply")
	}
	f.want(command("pb2", "host", "approve", "b", 1, 0), "ok")
}
func TestOldGrantAndCallback(t *testing.T) {
	f := setup(t)
	f.begin()
	old := f.approve()
	f.want(command("d", "a", "down", "a", 1, old), "ok")
	f.want(command("a2", "a", "ask", "", 1, 0), "ok")
	now := f.want(command("p2", "host", "approve", "a", 1, 0), "ok").Grant
	f.want(command("late", "a", "down", "a", 1, old), "stale")
	if old == now || !f.e.Media.CanSend(1, "a", now) {
		t.Fatal("stale release")
	}
	if f.e.Media.Apply(1, "a", old, old, true) {
		t.Fatal("late media callback took effect")
	}
	f.want(command("stop", "host", "stop", "", 1, 0), "ok")
	f.want(command("s", "host", "start", "", 2, 0), "ok")
	f.want(command("late2", "a", "down", "a", 1, now), "stale")
	if f.e.Inspect("a").Watch || f.e.Media.CanSend(1, "a", now) {
		t.Fatal("session leaked")
	}
}
func TestCacheAndMediaAck(t *testing.T) {
	f := setup(t)
	f.begin()
	f.e.Inspect("a")
	if f.e.Inspect("a").ProfileSource != "cache" {
		t.Fatal("cache not filled")
	}
	f.e.CacheDown.Store(true)
	f.e.Media.LoseAck.Store(true)
	r := f.want(command("p", "host", "approve", "a", 1, 0), "pending")
	v := f.e.Inspect("a")
	if v.ProfileSource != "store" || v.Title == "" || !v.Publish || v.Phase != "granting" {
		t.Fatal(v)
	}
	f.want(command("fix", "system", "repair", "", 1, 0), "ok")
	if f.e.Media.Changes() != 1 || !f.e.Media.CanSend(1, "a", r.Grant) {
		t.Fatal("duplicate grant after lost ack")
	}
	f.e.Media.LoseAck.Store(true)
	f.want(command("d", "a", "down", "a", 1, r.Grant), "pending")
	if f.e.Media.CanSend(1, "a", r.Grant) {
		t.Fatal("revoke should have applied")
	}
	f.want(command("fix2", "system", "repair", "", 1, 0), "ok")
	if f.e.Media.Changes() != 2 {
		t.Fatal("duplicate revoke")
	}
}
func TestStopDuringOutage(t *testing.T) {
	f := setup(t)
	f.begin()
	g := f.approve()
	f.e.Media.Down.Store(true)
	f.want(command("off", "host", "stop", "", 1, 0), "pending")
	if f.e.Inspect("a").Watch || !f.e.Media.CanSend(1, "a", g) {
		t.Fatal("wrong pending state")
	}
	f.want(command("s2", "host", "start", "", 2, 0), "busy")
	f.e.Media.Down.Store(false)
	f.want(command("retry", "system", "repair", "", 1, 0), "ok")
	f.want(command("s3", "host", "start", "", 2, 0), "ok")
	if f.e.Media.CanSend(1, "a", g) {
		t.Fatal("old grant after new session")
	}
}
func TestConcurrentClose(t *testing.T) {
	f := setup(t)
	f.begin()
	canceled, stop := context.WithCancel(context.Background())
	stop()
	if _, err := f.svc.Do(canceled, command("bad", "host", "stop", "", 1, 0)); !errors.Is(err, context.Canceled) {
		t.Fatal(err)
	}
	var wg sync.WaitGroup
	for i := 0; i < 100; i++ {
		wg.Add(1)
		go func(index int) {
			defer wg.Done()
			_, err := f.svc.Do(context.Background(), command(fmt.Sprint(index), "a", "resume", "", 1, 0))
			if err != nil && !errors.Is(err, c.ErrClosed) && !errors.Is(err, c.ErrBusy) {
				t.Error(err)
			}
		}(i)
	}
	wg.Add(2)
	for i := 0; i < 2; i++ {
		go func() { defer wg.Done(); f.svc.Close() }()
	}
	wg.Wait()
	if _, err := f.svc.Do(context.Background(), c.Command{}); !errors.Is(err, c.ErrClosed) {
		t.Fatalf("close: %v", err)
	}
	if f.e.Workers.Load() != 0 {
		t.Fatal("worker leak")
	}
}
