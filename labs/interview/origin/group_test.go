package origin

import (
	"sync"
	"testing"
)

var toy = Key{"public-a", "live-5", "stage", "720p"}

func TestFirstLeaves(t *testing.T) {
	var g Group
	a, s1, start := g.Join(toy)
	if !start || s1.Ready || s1.Viewers != 1 {
		t.Fatal("missing first dial", s1)
	}
	b, s2, start := g.Join(toy)
	if start || s1.Attempt != s2.Attempt || s2.Viewers != 2 {
		t.Fatal("duplicate pull")
	}
	copyOfA := a
	if a.Leave() != 0 || copyOfA.Leave() != 0 {
		t.Fatal("first user canceled shared work")
	}
	if !g.Connected(toy, s1.Attempt) {
		t.Fatal("still needed")
	}
	s, ok := g.Snapshot(toy)
	if !ok || s.Viewers != 1 || !s.Ready {
		t.Fatal(s)
	}
	if b.Leave() != s.Attempt {
		t.Fatal("last must close")
	}
	if _, ok := g.Snapshot(toy); ok {
		t.Fatal("orphan")
	}
}

func TestOldCallbacks(t *testing.T) {
	var g Group
	a, one, _ := g.Join(toy)
	two, retry := g.Ended(toy, one.Attempt)
	if !retry || two.Attempt == one.Attempt || two.Ready || two.Viewers != 1 {
		t.Fatal("bad retry")
	}
	if _, again := g.Ended(toy, one.Attempt); again {
		t.Fatal("two retries")
	}
	if g.Connected(toy, one.Attempt) {
		t.Fatal("retired attempt revived")
	}
	b, s, dial := g.Join(toy)
	if dial || s.Attempt != two.Attempt || !g.Connected(toy, two.Attempt) {
		t.Fatal("new dial interrupted")
	}
	if b.Leave() != 0 || a.Leave() != two.Attempt {
		t.Fatal("wrong connection closed")
	}
	c, three, start := g.Join(toy)
	if !start || three.Attempt == two.Attempt {
		t.Fatal("reused identity")
	}
	if g.Connected(toy, two.Attempt) {
		t.Fatal("late ready")
	}
	if _, again := g.Ended(toy, two.Attempt); again {
		t.Fatal("late close")
	}
	if s, _ := g.Snapshot(toy); s != three {
		t.Fatal("new viewers disturbed", s)
	}
	if c.Leave() != three.Attempt {
		t.Fatal("cleanup")
	}
	if g.Connected(toy, three.Attempt) {
		t.Fatal("empty key resurrected")
	}
	t.Logf("attempts=%d,%d,%d late callbacks ignored", one.Attempt, two.Attempt, three.Attempt)
}

func TestDifferentKeys(t *testing.T) {
	var g Group
	for _, k := range []Key{toy, {"public-b", "live-5", "stage", "720p"}, {"public-a", "live-6", "stage", "720p"},
		{"public-a", "live-5", "guest", "720p"}, {"public-a", "live-5", "stage", "360p"}} {
		sub, _, dial := g.Join(k)
		if !dial {
			t.Fatal("incorrectly merged", k)
		}
		defer sub.Leave()
	}
}

func TestCrowd(t *testing.T) {
	const n = 100
	var g Group
	var wg sync.WaitGroup
	barrier := make(chan struct{})
	starts := make(chan uint64, n)
	stops := make(chan uint64, 2*n)
	var users [n]Lease
	for i := 0; i < n; i++ {
		wg.Add(1)
		go func(i int) {
			defer wg.Done()
			<-barrier
			sub, s, start := g.Join(toy)
			users[i] = sub
			if start {
				starts <- s.Attempt
			}
		}(i)
	}
	close(barrier)
	wg.Wait()
	s, ok := g.Snapshot(toy)
	if !ok || s.Viewers != n || len(starts) != 1 || <-starts != s.Attempt {
		t.Fatal("expected one dial", s)
	}
	// 每人发两遍离开请求，模拟页面和连接同时通知断开。
	for _, sub := range users {
		for j := 0; j < 2; j++ {
			wg.Add(1)
			go func(u Lease) {
				defer wg.Done()
				if id := u.Leave(); id != 0 {
					stops <- id
				}
			}(sub)
		}
	}
	wg.Wait()
	if _, ok := g.Snapshot(toy); ok || len(stops) != 1 || <-stops != s.Attempt {
		t.Fatal("expected one stop")
	}
	t.Log("joins=100 leave_calls=200 starts=1 stops=1 remaining=0")
}
