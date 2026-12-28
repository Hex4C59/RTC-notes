package main

import "testing"

func TestNearestRank(t *testing.T) {
	if p95(nil) != -1 || p95([]int{9, 6, 4}) != 9 {
		t.Fatal("nearest rank")
	}
	data := []int{}
	for i := 1; i <= 20; i++ {
		data = append(data, i)
	}
	if p95(data) != 19 {
		t.Fatal("p95")
	}
}
func TestProfiles(t *testing.T) {
	for _, cap := range []int{0, 1, 8, 16} {
		for _, hot := range []int{0, 4, 8} {
			for _, pause := range []int{0, 25} {
				for n := 0; n < 5; n++ {
					got := simulate(scenario{cap, hot, 3, pause, n})
					if cap > 0 && got.peak > cap {
						t.Fatal("total cap")
					}
					if hot > 0 && got.room[0].peak > hot {
						t.Fatal("room cap")
					}
					for i, r := range got.room {
						if r.ok+r.refused != r.original || r.tries < r.original || r.tries > (1+n)*r.original || r.ok != len(r.latency) {
							t.Fatalf("room %d: %+v", i, r)
						}
						if cap == 0 && hot == 0 && r.refused != 0 {
							t.Fatal("unexpected refusal")
						}
					}
				}
			}
		}
	}
}
func TestNormalRoom(t *testing.T) {
	unbounded := simulate(scenario{burst: 3})
	global := simulate(scenario{cap: 8, burst: 3})
	split := simulate(scenario{cap: 8, hot: 4, burst: 3})
	if unbounded.done != 320 || unbounded.peak != 221 || unbounded.room[1].late == 0 {
		t.Fatal("unexpected initial profile")
	}
	if global.room[1].refused == 0 || split.room[1].ok != 20 || split.room[1].late != 0 {
		t.Fatal("normal room protection")
	}
}
