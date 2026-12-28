package checkview_test

import (
	api "example.org/checkview"
	"flag"
	"math"
	"math/rand"
	"sync"
	"testing"
)

var seed = flag.Int64("case-seed", 617, "variant seed")

func must(t *testing.T, c api.Cache, s, v int64, full bool, x int64, code string, session, version, total, need int64) {
	t.Helper()
	in := api.Notice{Session: s, Version: v, Full: full, Value: x}
	before := c.Read()
	result := c.Apply(in)
	desired := api.View{Session: session, Version: version, Count: total, Need: need}
	if result.Code != code || result.View != desired || c.Read() != desired {
		t.Fatalf("before=%+v input=%+v got=%+v read=%+v want=%s %+v", before, in, result, c.Read(), code, desired)
	}
}
func TestSteps(t *testing.T) {
	c := api.New()
	if c.Read() != (api.View{Need: 1}) {
		t.Fatal(c.Read())
	}
	must(t, c, 3, 9, true, 20, "applied", 3, 9, 20, 0)
	must(t, c, 3, 11, false, -5, "load", 3, 9, 20, 11)
	must(t, c, 3, 10, false, 1, "load", 3, 9, 20, 11)
	must(t, c, 3, 10, true, 21, "stale", 3, 9, 20, 11)
	must(t, c, 3, 11, true, 16, "applied", 3, 11, 16, 0)
	must(t, c, 3, 12, false, 2, "applied", 3, 12, 18, 0)
	must(t, c, 3, 12, false, 2, "stale", 3, 12, 18, 0)
	must(t, c, 4, 2, false, 1, "load", 4, 0, 0, 2)
	must(t, c, 3, 22, true, 99, "stale", 4, 0, 0, 2)
	must(t, c, 4, 3, true, 10, "applied", 4, 3, 10, 0)
	must(t, c, 4, 4, false, -11, "load", 4, 3, 10, 4)
	must(t, c, 4, 4, true, 0, "applied", 4, 4, 0, 0)
}
func TestBounds(t *testing.T) {
	c := api.New()
	must(t, c, 1, 1, false, 3, "load", 1, 0, 0, 1)
	must(t, c, 1, 1, true, 1, "applied", 1, 1, 1, 0)
	must(t, c, 0, 0, true, 0, "invalid", 1, 1, 1, 0)
	must(t, c, 2, -1, true, 2, "invalid", 1, 1, 1, 0)
	must(t, c, 2, 1, true, -1, "invalid", 1, 1, 1, 0)
	must(t, c, 2, 1, false, math.MinInt64, "invalid", 1, 1, 1, 0)
	must(t, c, 2, 1, true, 1000000001, "invalid", 1, 1, 1, 0)
	must(t, c, 1, 2, false, 1000000000, "load", 1, 1, 1, 2)
	must(t, c, 1, 6, false, 0, "load", 1, 1, 1, 6)
	must(t, c, 1, 1, true, 10, "stale", 1, 1, 1, 6)
	must(t, c, 1, 3, true, 0, "stale", 1, 1, 1, 6)
	must(t, c, 2, 1, true, 1000000000, "applied", 2, 1, 1000000000, 0)
	must(t, c, 2, 2, false, -1000000000, "applied", 2, 2, 0, 0)
	must(t, c, 2, 3, false, 0, "applied", 2, 3, 0, 0)
	must(t, c, 2, math.MaxInt64-1, true, 5, "applied", 2, math.MaxInt64-1, 5, 0)
	must(t, c, 2, math.MaxInt64, false, 1, "applied", 2, math.MaxInt64, 6, 0)
	must(t, c, 2, math.MaxInt64, true, 6, "stale", 2, math.MaxInt64, 6, 0)
}
func TestDifferentGaps(t *testing.T) {
	rng := rand.New(rand.NewSource(*seed))
	c := api.New()
	for s := int64(1); s <= 300; s++ {
		n := 1 + rng.Int63n(100000)
		a := 1 + rng.Int63n(900000)
		d := rng.Int63n(100)
		gap := 2 + rng.Int63n(32)
		must(t, c, s, n, true, a, "applied", s, n, a, 0)
		must(t, c, s, n+1, false, d, "applied", s, n+1, a+d, 0)
		must(t, c, s, n+1, false, d, "stale", s, n+1, a+d, 0)
		v := n + 1 + gap
		must(t, c, s, v, false, -2, "load", s, n+1, a+d, v)
		must(t, c, s, n+2, false, -1, "load", s, n+1, a+d, v)
		must(t, c, s, v-1, true, 10, "stale", s, n+1, a+d, v)
		must(t, c, s, v, true, 8, "applied", s, v, 8, 0)
		must(t, c, s, v+1, false, -8, "applied", s, v+1, 0, 0)
	}
	t.Log("2400 decisions seed", *seed)
}
func TestConcurrent(t *testing.T) {
	c := api.New()
	must(t, c, 2, 4, true, 17, "applied", 2, 4, 17, 0)
	start := make(chan struct{})
	var wg sync.WaitGroup
	applied := make(chan bool, 96)
	for i := 0; i < 96; i++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			<-start
			r := c.Apply(api.Notice{Session: 2, Version: 5, Value: 1})
			if r.Code != "applied" && r.Code != "stale" {
				t.Error(r)
			}
			if r.View.Count != 18 || r.View.Version != 5 || c.Read().Count != 18 {
				t.Error(r)
			}
			if r.Code == "applied" {
				applied <- true
			}
		}()
	}
	close(start)
	wg.Wait()
	if len(applied) != 1 {
		t.Fatal("duplicate new result", len(applied))
	}
	for i := 0; i < 48; i++ {
		wg.Add(1)
		go func(k int) {
			defer wg.Done()
			r := c.Apply(api.Notice{Session: 2, Version: int64(k + 7), Value: 1})
			if r.Code != "load" || c.Read().Need < int64(k+7) {
				t.Error(r)
			}
		}(i)
	}
	wg.Wait()
	must(t, c, 2, 53, true, 4, "stale", 2, 5, 18, 54)
	must(t, c, 2, 54, true, 52, "applied", 2, 54, 52, 0)
}
