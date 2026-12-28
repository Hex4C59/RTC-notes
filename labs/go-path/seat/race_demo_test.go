//go:build raceexample

package main

import (
	"sync"
	"testing"
)

// An intentionally incorrect counter. Enable only for the race detector exercise.
func TestUnsynchronized(t *testing.T) {
	count := 0
	var wg sync.WaitGroup
	wg.Add(2)
	for i := 0; i < 2; i++ {
		go func() {
			defer wg.Done()
			count++
		}()
	}
	wg.Wait()
	t.Log(count)
}
