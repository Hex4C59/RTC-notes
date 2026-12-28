// Command burst simulates an open-loop arrival trace. No sockets, no sleep.
package main

import (
	"flag"
	"fmt"
	"os"
	"sort"
)

type request struct {
	room, id, arrival, attempt int
}
type totals struct {
	original, tries, ok, refused, peak, late int
	latency                                  []int
}
type stats struct {
	room       [2]totals
	peak, done int
}
type scenario struct {
	cap, hot, burst, stop, repeat int
}

func simulate(s scenario) stats {
	var summary stats
	events := map[int][]request{}
	serial := 0
	for ms := 0; ms < 100; ms++ {
		for _, room := range []int{0, 1} {
			n := s.burst
			if room == 1 {
				if ms%5 != 0 {
					continue
				}
				n = 1
			}
			for i := 0; i < n; i++ {
				serial++
				summary.room[room].original++
				events[ms] = append(events[ms], request{room, serial, ms, 0})
			}
		}
	}
	q := []request{}
	pending := [2]int{}
	// The first 100 ticks admit new traffic. We drain accepted work after the last retry.
	for ms := 0; ms < 100 || len(events) > 0 || len(q) > 0; ms++ {
		for _, r := range events[ms] {
			t := &summary.room[r.room]
			t.tries++
			if (s.cap > 0 && len(q) >= s.cap) || (s.hot > 0 && r.room == 0 && pending[0] >= s.hot) {
				if r.attempt < s.repeat {
					delay := (2 << r.attempt) + (r.id % 3)
					r.attempt++
					events[ms+delay] = append(events[ms+delay], r)
				} else {
					t.refused++
				}
				continue
			}
			q = append(q, r)
			pending[r.room]++
			if pending[r.room] > t.peak {
				t.peak = pending[r.room]
			}
			if len(q) > summary.peak {
				summary.peak = len(q)
			}
		}
		delete(events, ms)
		if len(q) == 0 || (ms >= 40 && ms < 40+s.stop) {
			continue
		}
		r := q[0]
		q = q[1:]
		pending[r.room]--
		t := &summary.room[r.room]
		t.ok++
		duration := ms + 1 - r.arrival
		t.latency = append(t.latency, duration)
		if duration > 10 {
			t.late++
		}
		summary.done = ms + 1
	}
	return summary
}

func p95(samples []int) int {
	if len(samples) == 0 {
		return -1
	}
	ordered := append([]int(nil), samples...)
	sort.Ints(ordered)
	return ordered[(95*len(ordered)+99)/100-1]
}
func main() {
	s := scenario{}
	flag.IntVar(&s.cap, "cap", 8, "maximum queued requests, 0 disables")
	flag.IntVar(&s.hot, "hot", 4, "maximum queued hot room requests, 0 disables")
	flag.IntVar(&s.burst, "burst", 3, "hot requests per ms for 100 ms (1..40)")
	flag.IntVar(&s.stop, "pause", 0, "worker stalls starting at 40ms (0..100ms)")
	flag.IntVar(&s.repeat, "retry", 0, "maximum retries of a refused attempt (0..4)")
	flag.Parse()
	if s.cap < 0 || s.hot < 0 || s.burst < 1 || s.burst > 40 || s.stop < 0 || s.stop > 100 || s.repeat < 0 || s.repeat > 4 || flag.NArg() != 0 {
		flag.Usage()
		os.Exit(2)
	}
	result := simulate(s)
	fmt.Printf("model queue_peak=%d last_done_ms=%d\n", result.peak, result.done)
	for i, t := range result.room {
		fmt.Printf("%s offered=%d attempts=%d ok=%d rejected=%d over10ms=%d p95_ms=%d peak=%d\n",
			[]string{"hot", "normal"}[i], t.original, t.tries, t.ok, t.refused, t.late, p95(t.latency), t.peak)
	}
}
