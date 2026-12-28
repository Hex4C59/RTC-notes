package checks

import (
	"context"
	c "example.org/roomlab/contract"
	"testing"
)

func TestConcurrentRetry(t *testing.T) {
	f := setup(t)
	f.begin()
	cmd := command("repeat", "host", "approve", "a", 1, 0)
	done := make(chan c.Reply, 32)
	start := make(chan struct{})
	for i := 0; i < 32; i++ {
		go func() {
			<-start
			reply, err := f.svc.Do(context.Background(), cmd)
			if err != nil {
				t.Error(err)
			}
			done <- reply
		}()
	}
	close(start)
	originals := 0
	for i := 0; i < 32; i++ {
		reply := <-done
		if !reply.Replay {
			originals++
		}
		if reply.Code != "ok" || reply.Grant != 1 {
			t.Errorf("retry: %+v", reply)
		}
	}
	if originals != 1 || f.e.Media.Changes() != 1 {
		t.Fatalf("originals=%d changes=%d", originals, f.e.Media.Changes())
	}
}

func TestCancelGrantAndLeave(t *testing.T) {
	f := setup(t)
	f.begin()
	f.e.Media.Down.Store(true)
	r := f.want(command("p", "host", "approve", "a", 1, 0), "pending")
	f.want(command("bad", "a", "repair", "", 1, 0), "denied")
	f.want(command("bye", "a", "leave", "", 1, 0), "pending")
	if f.e.Inspect("a").Watch {
		t.Fatal("still watches")
	}
	f.e.Media.Down.Store(false)
	f.want(command("repair", "system", "repair", "", 1, 0), "ok")
	if f.e.Media.CanSend(1, "a", r.Grant) {
		t.Fatal("grant active after leave")
	}
	if f.e.Media.Apply(1, "a", r.Grant, r.Grant, true) {
		t.Fatal("older command reactivated grant")
	}
	f.want(command("b", "host", "approve", "b", 1, 0), "ok")
}

func TestBadInput(t *testing.T) {
	f := setup(t)
	f.want(c.Command{}, "invalid")
	f.want(command("s", "host", "start", "", 1, 0), "ok")
	f.want(command("m", "guest", "ask", "", 1, 0), "denied")
	f.want(command("f", "a", "stop", "", 1, 0), "denied")
	f.want(command("x", "host", "invented", "", 1, 0), "invalid")
}
