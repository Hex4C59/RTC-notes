// Package handoff models a single durable decision point with a logical millisecond clock.
// No network, consensus or disk durability is implemented.
package handoff

import "sync"

type Lease struct {
	Who   string
	Epoch uint64
	Until int
}
type Directory struct {
	mu      sync.Mutex
	current Lease
	now     int
	name    string
	version int
}

// Advance changes only the authoritative clock. Negative deltas are invalid.
func (d *Directory) Advance(ms int) {
	d.mu.Lock()
	defer d.mu.Unlock()
	if ms < 0 {
		panic("negative time")
	}
	d.now += ms
}
func (d *Directory) Acquire(who string, ttl int) (Lease, bool) {
	d.mu.Lock()
	defer d.mu.Unlock()
	if who == "" || ttl <= 0 || d.current.Until > d.now {
		return Lease{}, false
	}
	d.current = Lease{who, d.current.Epoch + 1, d.now + ttl}
	return d.current, true
}

func (d *Directory) Apply(lease Lease, expected int, title string) bool {
	d.mu.Lock()
	defer d.mu.Unlock()
	if d.current != lease || d.now >= d.current.Until || d.version != expected {
		return false
	}
	d.name = title
	d.version++
	return true
}
func (d *Directory) Read() (string, int) {
	d.mu.Lock()
	defer d.mu.Unlock()
	return d.name, d.version
}
