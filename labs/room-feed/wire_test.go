package feed

import (
	"context"
	"fmt"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"

	"example.org/roomlab/contract"
	"example.org/roomlab/reference"
	"github.com/coder/websocket"
	"github.com/coder/websocket/wsjson"
)

// The relay sees just the view for member a in room r8. It never grants media access.
type subscription struct {
	Kind string `json:"kind"`
}

func serveOnce(c *websocket.Conn, messages []Message, reply Message) error {
	ctx, cancel := context.WithTimeout(context.Background(), 6*time.Second)
	defer cancel()
	defer c.CloseNow()
	c.SetReadLimit(1024)
	for _, m := range messages {
		if err := wsjson.Write(ctx, c, m); err != nil {
			return err
		}
	}
	if reply.Kind != "" {
		var ask subscription
		if err := wsjson.Read(ctx, c, &ask); err != nil {
			return err
		}
		if ask.Kind != "resync" {
			return fmt.Errorf("expected resync")
		}
		if err := wsjson.Write(ctx, c, reply); err != nil {
			return err
		}
	}
	return c.Close(websocket.StatusNormalClosure, "exercise finished")
}

func TestResume(t *testing.T) {
	ctx, cancel := context.WithTimeout(context.Background(), 12*time.Second)
	defer cancel()
	env := contract.NewEnv()
	service := reference.New(env)
	t.Cleanup(func() {
		service.Close()
		if env.Workers.Load() != 0 {
			t.Error("room worker still running")
		}
	})
	do := func(id, actor, action, target string, grant int) contract.View {
		t.Helper()
		r, err := service.Do(ctx, contract.Command{ID: id, Session: 1, Actor: actor, Action: action, Target: target, Grant: grant})
		if err != nil || r.Code != "ok" {
			t.Fatalf("room %s %+v %v", action, r, err)
		}
		return env.Inspect("a")
	}
	do("s", "host", "start", "", 0)
	joined := do("j", "a", "join", "", 0)
	do("ask", "a", "ask", "", 0)
	spoke := do("g", "host", "approve", "a", 0)
	revoked := do("d", "a", "down", "a", spoke.Grant)
	current := do("r", "a", "resume", "", 0)
	if joined.Publish || !spoke.Publish || revoked.Publish || current.Publish || !current.Watch {
		t.Fatal("underlying fixture failed")
	}
	first := full(1, 1, joined.Watch, joined.Publish)
	grant := patch(1, 2, spoke.Publish)
	missing := patch(1, 3, revoked.Publish)
	watch := Message{Room: "r8", Session: 1, Version: 4, Kind: "patch", Watch: &current.Watch}
	snapshot := full(1, 4, current.Watch, current.Publish)

	// Deliberately omit v3 in the application. TCP has no in-stream gap here.
	finished := make(chan error, 2)
	server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		c, err := websocket.Accept(w, r, nil)
		if err != nil {
			finished <- err
			return
		}
		if r.URL.Path == "/first" {
			finished <- serveOnce(c, []Message{first, grant, grant, watch}, snapshot)
		} else {
			finished <- serveOnce(c, []Message{snapshot}, Message{})
		}
	}))
	defer server.Close()

	var client Client
	receive := func(stream int, path string, codes []string) {
		t.Helper()
		endpoint := "ws" + strings.TrimPrefix(server.URL, "http") + path
		conn, res, err := websocket.Dial(ctx, endpoint, &websocket.DialOptions{HTTPClient: server.Client()})
		if err != nil {
			t.Fatal(err)
		}
		defer conn.CloseNow()
		if res.StatusCode != 101 {
			t.Fatal("expected 101", res.StatusCode)
		}
		conn.SetReadLimit(1024)
		client.Begin(stream, 1)
		if client.Current().Known {
			t.Fatal("connection is not a snapshot")
		}
		t.Logf("socket %d upgraded HTTP %d state known=false", stream, res.StatusCode)
		for _, want := range codes {
			var msg Message
			if err := wsjson.Read(ctx, conn, &msg); err != nil {
				t.Fatal(err)
			}
			result := client.Apply(stream, msg)
			state := client.Current()
			t.Logf("socket=%d v=%d %s known=%v watch=%v publish=%v",
				stream, msg.Version, result, state.Known, state.Watch, state.Publish)
			if result != want {
				t.Fatalf("want %s got %s", want, result)
			}
			if result == "need-snapshot" {
				if state.Known || state.Publish {
					t.Fatal("presented stale authority")
				}
				if err := wsjson.Write(ctx, conn, subscription{Kind: "resync"}); err != nil {
					t.Fatal(err)
				}
			}
		}
		_, _, err = conn.Read(ctx)
		if websocket.CloseStatus(err) != websocket.StatusNormalClosure {
			t.Fatalf("peer close %v", err)
		}
		select {
		case failure := <-finished:
			if failure != nil {
				t.Fatal(failure)
			}
		case <-ctx.Done():
			t.Fatal("server did not finish")
		}
		if client.Current() != (State{true, 4, true, false}) {
			t.Fatal(client.Current())
		}
	}
	receive(1, "/first", []string{"synced", "applied", "duplicate", "need-snapshot", "synced"})
	receive(2, "/second", []string{"synced"})
	if result := client.Apply(1, missing); result != "stale" {
		t.Fatal("late callback", result)
	}
	if env.Media.Changes() != 2 {
		t.Fatal("reconnection changed real grant")
	}
	t.Log("late v3 ignored, actual grant changes=2")
}
