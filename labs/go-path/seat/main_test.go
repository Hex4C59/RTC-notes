package main

import "testing"

func TestCompete(t *testing.T) {
	for _, n := range []int{0, 1, 2, 20, 100} {
		want := int64(1)
		if n == 0 {
			want = 0
		}
		if got := compete(n); got != want {
			t.Fatalf("n=%d: got=%d want=%d", n, got, want)
		}
	}
}
