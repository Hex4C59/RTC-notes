package main

import (
	"fmt"
	"sync"
	"sync/atomic"
)

type Seat struct {
	mu     sync.Mutex
	holder string
}

func (s *Seat) Try(user string) bool {
	s.mu.Lock()
	defer s.mu.Unlock()
	if s.holder != "" || user == "" {
		return false
	}
	s.holder = user
	return true
}
func compete(n int) int64 {
	var s Seat
	var wins atomic.Int64
	var wg sync.WaitGroup
	start := make(chan struct{})
	for i := 0; i < n; i++ {
		wg.Add(1)
		go func(id int) {
			defer wg.Done()
			<-start
			if s.Try(fmt.Sprint(id)) {
				wins.Add(1)
			}
		}(i)
	}
	close(start)
	wg.Wait()
	return wins.Load()
}
func main() { fmt.Println("wins", compete(20)) }
