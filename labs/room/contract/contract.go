// Package contract defines an isolated, single-room exercise.
// Actor is supplied by a trusted test harness, never by an authenticated public API.
package contract

import (
	"context"
	"errors"
	"sync"
	"sync/atomic"
)

type Command struct {
	ID      string `json:"id"`
	Actor   string `json:"actor"`
	Action  string `json:"action"`
	Session int    `json:"session"`
	Target  string `json:"target,omitempty"`
	Grant   int    `json:"grant,omitempty"`
}

type Reply struct {
	Code   string `json:"code"`
	Grant  int    `json:"grant,omitempty"`
	Replay bool   `json:"replay,omitempty"`
}
type Key struct {
	Actor   string
	Session int
	ID      string
}
type Receipt struct {
	Command Command
	Reply   Reply
}

type State struct {
	Session int
	Live    bool
	Members map[string]bool
	Asked   map[string]bool
	Phase   string
	Holder  string
	Grant   int
	Fence   int
	History map[Key]Receipt
}
type View struct {
	Session       int    `json:"session"`
	Live          bool   `json:"live"`
	Phase         string `json:"phase"`
	Holder        string `json:"holder"`
	Grant         int    `json:"grant"`
	Watch         bool   `json:"watch"`
	Publish       bool   `json:"publish"`
	Title         string `json:"title"`
	ProfileSource string `json:"profile_source"`
}

// Store survives a Service restart only while its owning process lives.
// Update is a serialized, in-memory critical section, not a database transaction.
type Store struct {
	mu     sync.Mutex
	state  State
	title  string
	cached string
}

func (s *Store) Update(f func(*State)) {
	s.mu.Lock()
	defer s.mu.Unlock()
	f(&s.state)
}

var ErrClosed = errors.New("service closed")
var ErrLost = errors.New("reply lost")
var ErrBusy = errors.New("mailbox full")

type Service interface {
	Do(context.Context, Command) (Reply, error)
	Close()
}

type Env struct {
	Store     Store
	Media     Gate
	CacheDown atomic.Bool
	Lost      atomic.Bool
	Workers   atomic.Int64
}

func NewEnv() *Env {
	e := &Env{}
	e.Store.title = "Lesson room"
	e.Store.state = State{Phase: "idle", Members: map[string]bool{}, Asked: map[string]bool{}, History: map[Key]Receipt{}}
	return e
}
func (e *Env) Inspect(user string) View {
	var v View
	e.Store.Update(func(s *State) {
		title, source := e.Store.cached, "cache"
		if e.CacheDown.Load() || title == "" {
			title, source = e.Store.title, "store"
			if !e.CacheDown.Load() {
				e.Store.cached = title
			}
		}
		v = View{s.Session, s.Live, s.Phase, s.Holder, s.Grant, s.Live && s.Members[user],
			e.Media.CanSend(s.Session, user, s.Grant), title, source}
	})
	return v
}

// Gate records whether newly submitted microphone data would be accepted.
// Its calls are bounded local operations. No network operation runs under the store lock.
type Gate struct {
	mu                    sync.Mutex
	Down                  atomic.Bool
	LoseAck               atomic.Bool
	session, grant, fence int
	allowed               bool
	who                   string
	changes               int
}

func (g *Gate) Apply(session int, who string, grant, fence int, allow bool) bool {
	g.mu.Lock()
	defer g.mu.Unlock()
	if g.Down.Load() {
		return false
	}
	if fence < g.fence {
		return false
	}
	if fence == g.fence {
		return g.session == session && g.who == who && g.grant == grant && g.allowed == allow
	}
	g.session, g.who, g.grant, g.fence, g.allowed = session, who, grant, fence, allow
	g.changes++
	return !g.LoseAck.Swap(false)
}
func (g *Gate) CanSend(session int, who string, grant int) bool {
	g.mu.Lock()
	defer g.mu.Unlock()
	return g.allowed && g.session == session && g.who == who && g.grant == grant
}
func (g *Gate) Changes() int { g.mu.Lock(); defer g.mu.Unlock(); return g.changes }
