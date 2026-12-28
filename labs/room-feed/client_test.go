package feed

import "testing"

func field(value bool) *bool { return &value }
func full(s, v int, watch, publish bool) Message {
	return Message{"r8", s, v, "snapshot", field(watch), field(publish)}
}
func patch(s, v int, allow bool) Message {
	return Message{"r8", s, v, "patch", nil, field(allow)}
}

func TestOrder(t *testing.T) {
	var c Client
	unknown := State{}
	expect := func(stream int, m Message, code string, want State) {
		t.Helper()
		result := c.Apply(stream, m)
		if result != code || c.Current() != want {
			t.Fatalf("stream=%d version=%d got %s %+v want %s %+v", stream, m.Version, result, c.Current(), code, want)
		}
	}
	expect(1, full(1, 1, true, false), "stale", unknown)
	c.Begin(1, 1)
	expect(1, patch(1, 3, true), "need-snapshot", unknown)
	expect(1, full(1, 2, true, true), "duplicate", unknown)
	expect(1, full(1, 3, true, false), "synced", State{true, 3, true, false})
	expect(1, patch(1, 4, true), "applied", State{true, 4, true, true})
	expect(1, patch(1, 4, true), "duplicate", State{true, 4, true, true})
	expect(1, patch(1, 6, false), "need-snapshot", unknown)
	expect(1, patch(1, 5, false), "duplicate", unknown)
	expect(1, full(1, 6, true, false), "synced", State{true, 6, true, false})
	c.Begin(2, 1)
	expect(1, patch(1, 7, true), "stale", unknown)
	expect(2, full(1, 4, true, true), "duplicate", unknown)
	expect(2, full(1, 6, true, false), "synced", State{true, 6, true, false})
	c.Begin(3, 2)
	expect(3, full(1, 800, true, true), "stale", unknown)
	expect(3, full(2, 1, true, true), "synced", State{true, 1, true, true})
	expect(3, patch(2, 2, false), "applied", State{true, 2, true, false})
	other := full(2, 3, false, false)
	other.Room = "r9"
	expect(3, other, "stale", State{true, 2, true, false})
	expect(3, Message{Room: "r8", Session: 2, Version: 3, Kind: "snapshot"}, "invalid", State{true, 2, true, false})
	expect(3, Message{Room: "r8", Session: 2, Version: 3, Kind: "patch"}, "invalid", State{true, 2, true, false})
}
