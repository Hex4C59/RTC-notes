package perf

import (
	"fmt"
	"slices"
	"testing"
)

var sink []int

func TestSame(t *testing.T) {
	for _, in := range [][]int{nil, {7}, {7, 1, 7, 2, 1}, {5, 5, 5}} {
		if !slices.Equal(Scan(in), Index(in)) {
			t.Fatal(in)
		}
	}
	if !slices.Equal(Index([]int{7, 1, 7, 2, 1}), []int{7, 1, 2}) {
		t.Fatal("order")
	}
}
func BenchmarkDistinct(b *testing.B) {
	for _, n := range []int{8, 2048} {
		input := make([]int, n)
		for i := range input {
			input[i] = i
		}
		for _, test := range []struct {
			name string
			f    func([]int) []int
		}{{"Scan", Scan}, {"Index", Index}} {
			b.Run(fmt.Sprintf("%s/%d", test.name, n), func(b *testing.B) {
				b.ReportAllocs()
				for i := 0; i < b.N; i++ {
					sink = test.f(input)
				}
			})
		}
	}
}
