//go:build !practice

package checkview

import "sync"

type display struct {
	mu sync.Mutex
	v  View
}

const maximum = 1000000000

func New() Cache { return &display{v: View{Need: 1}} }

func (c *display) Read() View {
	c.mu.Lock()
	defer c.mu.Unlock()
	return c.v
}

func (c *display) Apply(n Notice) Result {
	c.mu.Lock()
	defer c.mu.Unlock()
	v := &c.v
	if n.Session < 1 || n.Version < 1 || n.Value > maximum || n.Value < -maximum || n.Full && n.Value < 0 {
		return Result{"invalid", *v}
	}
	if n.Session < v.Session {
		return Result{"stale", *v}
	}
	if n.Session > v.Session {
		*v = View{Session: n.Session, Need: 1}
	}
	if n.Version <= v.Version {
		return Result{"stale", *v}
	}
	if n.Full {
		if n.Version < v.Need {
			return Result{"stale", *v}
		}
		v.Version = n.Version
		v.Count = n.Value
		v.Need = 0
		return Result{"applied", *v}
	}
	count := v.Count + n.Value
	if v.Need != 0 || n.Version-v.Version != 1 || count < 0 || count > maximum {
		if n.Version > v.Need {
			v.Need = n.Version
		}
		return Result{"load", *v}
	}
	v.Count = count
	v.Version = n.Version
	return Result{"applied", *v}
}
