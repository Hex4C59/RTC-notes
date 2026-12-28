package main

import (
	"net"
	"net/http/httptest"
	"strings"
	"sync"
	"testing"
	"time"

	"github.com/pion/webrtc/v4"
)

func TestLocalAddresses(t *testing.T) {
	for _, address := range []string{"127.0.0.2", "0.0.0.0", "::1", "192.0.2.2"} {
		if localIP(net.ParseIP(address)) {
			t.Fatal("unexpected address", address)
		}
	}
	if !localIP(net.ParseIP("127.0.0.1")) {
		t.Fatal("loopback missing")
	}
	pc, err := teachingAPI().NewPeerConnection(webrtc.Configuration{})
	if err != nil {
		t.Fatal(err)
	}
	defer pc.Close()
	if _, err = pc.AddTransceiverFromKind(webrtc.RTPCodecTypeVideo); err != nil {
		t.Fatal(err)
	}
	offer, err := pc.CreateOffer(nil)
	if err != nil {
		t.Fatal(err)
	}
	done := webrtc.GatheringCompletePromise(pc)
	if err = pc.SetLocalDescription(offer); err != nil {
		t.Fatal(err)
	}
	select {
	case <-done:
	case <-time.After(8 * time.Second):
		t.Fatal("local gathering timeout")
	}
	count := 0
	for _, line := range strings.Split(pc.LocalDescription().SDP, "\n") {
		if !strings.HasPrefix(line, "a=candidate:") {
			continue
		}
		fields := strings.Fields(line)
		if len(fields) < 8 || fields[4] != "127.0.0.1" || fields[7] != "host" {
			t.Fatal("candidate outside local scope")
		}
		count++
	}
	if count == 0 {
		t.Fatal("missing host candidate")
	}
}

func TestSubscriptionBoundaries(t *testing.T) {
	api := teachingAPI()
	makeLeg := func(id string) *leg {
		pc, err := api.NewPeerConnection(webrtc.Configuration{})
		if err != nil {
			t.Fatal(err)
		}
		t.Cleanup(func() { _ = pc.Close() })
		return &leg{id: id, pc: pc}
	}
	a, b, c, next := makeLeg("A"), makeLeg("B"), makeLeg("C"), makeLeg("new")
	r := room{publisher: a, subscribers: map[string]*leg{"B": b, "C": c}}
	var group sync.WaitGroup
	for i := 0; i < 8; i++ {
		group.Add(2)
		go func() { defer group.Done(); r.closeID("B") }()
		go func() { defer group.Done(); r.stats(httptest.NewRecorder(), nil) }()
	}
	group.Wait()
	if r.publisher != a || len(r.subscribers) != 1 || r.subscribers["C"] != c ||
		b.pc.ConnectionState() != webrtc.PeerConnectionStateClosed {
		t.Fatal("wrong leg closed")
	}
	r.closeID("A")
	if r.publisher != nil || len(r.subscribers) != 0 ||
		c.pc.ConnectionState() != webrtc.PeerConnectionStateClosed {
		t.Fatal("subscribers remain")
	}
	r.publisher = next
	r.closeID("A")
	if r.publisher != next {
		t.Fatal("stale close removed new session")
	}
	r.closeID("new")
}
