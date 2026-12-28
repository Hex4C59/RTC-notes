package finalroom_test

import (
	api "example.org/finalroom"
	"flag"
	"fmt"
	"math"
	"math/rand"
	"testing"
)

var seed = flag.Int64("case-seed", 417, "random test seed")

type state struct{ rooms, accepted, receipts int }

func counts(s api.Service) state { a, b, c := s.Counts(); return state{a, b, c} }
func must(t *testing.T, s api.Service, r api.Request, code string, replay bool, expected state) {
	t.Helper()
	before := counts(s)
	answer := s.Admit(r)
	after := counts(s)
	if answer.Code != code || answer.Replay != replay || after != expected {
		t.Fatalf("before=%v input=%+v expected=%s replay=%t counts=%v got=%+v counts=%v",
			before, r, code, replay, expected, answer, after)
	}
}
func TestEdges(t *testing.T) {
	s := api.New(1)
	first := api.Request{At: 5, Room: "r", User: "a", ID: "p", Target: "n"}
	same := first
	must(t, s, first, "ok", false, state{1, 1, 1})
	first.At = 1004
	first.ID = "q"
	must(t, s, first, "busy", false, state{1, 1, 2})
	first.At = 1005
	must(t, s, first, "busy", true, state{0, 0, 2})
	first.Target = "m"
	must(t, s, first, "conflict", false, state{0, 0, 2})
	first.ID = "new"
	must(t, s, first, "ok", false, state{1, 1, 3})
	same.At = 3004
	must(t, s, same, "ok", true, state{0, 0, 3})
	same.At = 3005
	must(t, s, same, "ok", false, state{1, 1, 3})
	first.At = 6006
	first.ID = ""
	must(t, s, first, "invalid", false, state{1, 1, 3})
	first.ID = "q"
	first.At = 3004
	must(t, s, first, "clock", false, state{1, 1, 3})
	first.At = math.MaxInt64 - 3001
	must(t, s, first, "ok", false, state{1, 1, 1})
	first.At = math.MaxInt64
	must(t, s, first, "ok", false, state{1, 1, 1})
}
func TestDistinctIdentities(t *testing.T) {
	s := api.New(2)
	r := api.Request{At: 0, Room: "r:a", User: "b", ID: "p", Target: "a"}
	must(t, s, r, "ok", false, state{1, 1, 1})
	r.Room = "r"
	r.User = "a:b"
	must(t, s, r, "ok", false, state{2, 2, 2})
	r.User = "b"
	must(t, s, r, "ok", false, state{2, 3, 3})
	r.ID = "q"
	must(t, s, r, "busy", false, state{2, 3, 4})
	r.At = 1000
	must(t, s, r, "busy", true, state{0, 0, 4})
}
func TestConcurrent(t *testing.T) {
	s := api.New(7)
	type item struct {
		id int
		d  api.Decision
	}
	start := make(chan struct{})
	answers := make(chan item, 128)
	for k := 0; k < 128; k++ {
		go func(id int) {
			<-start
			r := api.Request{Room: "hot", User: "a", ID: fmt.Sprint(id), Target: "b"}
			d := s.Admit(r)
			s.Counts()
			answers <- item{id, d}
		}(k % 32)
	}
	close(start)
	originals := map[int]int{}
	results := map[int]string{}
	success := 0
	for k := 0; k < 128; k++ {
		pair := <-answers
		if pair.d.Code != "ok" && pair.d.Code != "busy" {
			t.Fatal(pair)
		}
		if old, found := results[pair.id]; found && old != pair.d.Code {
			t.Fatal("changed receipt", pair)
		}
		results[pair.id] = pair.d.Code
		if !pair.d.Replay {
			originals[pair.id]++
			if pair.d.Code == "ok" {
				success++
			}
		}
	}
	if len(originals) != 32 || success != 7 || counts(s) != (state{1, 7, 32}) {
		t.Fatal("unique decisions", len(originals), "successful", success, "counts", counts(s))
	}
	for id, n := range originals {
		if n != 1 {
			t.Fatal("duplicate original", id, n)
		}
	}
}
func TestDifferentTimes(t *testing.T) {
	// Independent slow model: rescan the entire history instead of maintaining queues.
	type item struct {
		r    api.Request
		code string
	}
	rng := rand.New(rand.NewSource(*seed))
	for _, limit := range []int{1, 2, 7, 15} {
		s := api.New(limit)
		var log []item
		var now int64
		for i := 0; i < 800; i++ {
			now += []int64{0, 0, 1, 2, 15, 33, 90, 999, 1000, 2999, 3000}[rng.Intn(11)]
			r := api.Request{Room: fmt.Sprint(rng.Intn(3)), User: fmt.Sprint(rng.Intn(2)),
				ID: fmt.Sprint(rng.Intn(5)), At: now, Target: fmt.Sprint(rng.Intn(3))}
			rooms := map[string]int{}
			receipts, slots := 0, 0
			code := ""
			replay := false
			for _, old := range log {
				if now-old.r.At < 1000 && old.code == "ok" {
					slots++
					rooms[old.r.Room]++
				}
				if now-old.r.At >= 3000 {
					continue
				}
				receipts++
				if old.r.ID == r.ID && old.r.User == r.User && old.r.Room == r.Room {
					if old.r.Target != r.Target {
						code = "conflict"
					} else {
						code = old.code
						replay = true
					}
				}
			}
			if code == "" {
				code = "busy"
				if rooms[r.Room] < limit {
					code = "ok"
					slots++
					rooms[r.Room]++
				}
				receipts++
				log = append(log, item{r, code})
			}
			must(t, s, r, code, replay, state{len(rooms), slots, receipts})
		}
	}
	t.Logf("3200 decisions seed %d", *seed)
}
