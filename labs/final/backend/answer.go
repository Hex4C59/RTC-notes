//go:build !practice

package finalroom

import "sync"

type key struct{ room, user, id string }
type record struct {
	when int64
	id   key
}
type outcome struct{ target, code string }
type limiter struct {
	mu               sync.Mutex
	now              int64
	limit            int
	recent, receipts []record
	used             map[string]int
	history          map[key]outcome
}

func New(limit int) Service {
	return &limiter{limit: limit, used: make(map[string]int), history: make(map[key]outcome)}
}

func (s *limiter) expire(at int64) {
	for len(s.recent) > 0 && at-s.recent[0].when >= 1000 {
		room := s.recent[0].id.room
		s.used[room]--
		if s.used[room] == 0 {
			delete(s.used, room)
		}
		s.recent[0] = record{}
		s.recent = s.recent[1:]
	}
	for len(s.receipts) > 0 && at-s.receipts[0].when >= 3000 {
		delete(s.history, s.receipts[0].id)
		s.receipts[0] = record{}
		s.receipts = s.receipts[1:]
	}
}

func (s *limiter) Admit(r Request) Decision {
	if r.At < 0 || r.Room == "" || r.User == "" || r.ID == "" || r.Target == "" {
		return Decision{Code: "invalid"}
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	if r.At < s.now {
		return Decision{Code: "clock"}
	}
	s.now = r.At
	s.expire(r.At)
	k := key{r.Room, r.User, r.ID}
	if item, found := s.history[k]; found {
		if item.target != r.Target {
			return Decision{Code: "conflict"}
		}
		return Decision{Code: item.code, Replay: true}
	}
	event := record{r.At, k}
	code := "busy"
	if s.used[r.Room] < s.limit {
		s.used[r.Room]++
		s.recent = append(s.recent, event)
		code = "ok"
	}
	s.history[k] = outcome{r.Target, code}
	s.receipts = append(s.receipts, event)
	return Decision{Code: code}
}

func (s *limiter) Counts() (int, int, int) {
	s.mu.Lock()
	defer s.mu.Unlock()
	return len(s.used), len(s.recent), len(s.history)
}
