package main

import "testing"

func TestLeft(t *testing.T) {
	cases := []struct {
		limit, used, want int
		valid             bool
	}{{0, 0, 0, true}, {2, 1, 1, true}, {2, 2, 0, true}, {2, 3, 0, false}, {2, -1, 0, false}, {-1, 0, 0, false}}
	for _, tc := range cases {
		got, ok := left(tc.limit, tc.used)
		if got != tc.want || ok != tc.valid {
			t.Errorf("limit=%d used=%d got=(%d,%v) want=(%d,%v)", tc.limit, tc.used, got, ok, tc.want, tc.valid)
		}
	}
}
