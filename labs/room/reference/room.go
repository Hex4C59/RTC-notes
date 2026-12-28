// Package reference is one possible implementation of the room contract.
package reference

import (
	"context"
	"example.org/roomlab/contract"
	"sync"
)

type result struct {
	reply contract.Reply
	err   error
}
type job struct {
	ctx     context.Context
	command contract.Command
	done    chan result
}
type room struct {
	env     *contract.Env
	mu      sync.Mutex
	closed  bool
	inbox   chan job
	stopped chan struct{}
}

func New(e *contract.Env) contract.Service {
	r := &room{env: e, inbox: make(chan job, 64), stopped: make(chan struct{})}
	e.Workers.Add(1)
	go r.run()
	return r
}

func (r *room) run() {
	defer close(r.stopped)
	defer r.env.Workers.Add(-1)
	for task := range r.inbox {
		if err := task.ctx.Err(); err != nil {
			task.done <- result{err: err}
			continue
		}
		reply := handle(r.env, task.command)
		if r.env.Lost.Swap(false) {
			task.done <- result{err: contract.ErrLost}
		} else {
			task.done <- result{reply: reply}
		}
	}
}

func (r *room) Do(ctx context.Context, c contract.Command) (contract.Reply, error) {
	if err := ctx.Err(); err != nil {
		return contract.Reply{}, err
	}
	task := job{ctx, c, make(chan result, 1)}
	r.mu.Lock()
	if r.closed {
		r.mu.Unlock()
		return contract.Reply{}, contract.ErrClosed
	}
	select {
	case r.inbox <- task:
		r.mu.Unlock()
	default:
		r.mu.Unlock()
		return contract.Reply{}, contract.ErrBusy
	}
	select {
	case <-ctx.Done():
		return contract.Reply{}, ctx.Err()
	case response := <-task.done:
		return response.reply, response.err
	}
}

func (r *room) Close() {
	r.mu.Lock()
	if !r.closed {
		r.closed = true
		close(r.inbox)
	}
	r.mu.Unlock()
	<-r.stopped
}

func handle(e *contract.Env, c contract.Command) (out contract.Reply) {
	if c.Actor == "" || c.ID == "" || c.Session < 1 || len(c.ID) > 128 || len(c.Actor) > 64 || len(c.Target) > 64 {
		return contract.Reply{Code: "invalid"}
	}
	e.Store.Update(func(s *contract.State) {
		key := contract.Key{Actor: c.Actor, Session: c.Session, ID: c.ID}
		if old, found := s.History[key]; found {
			if old.Command != c {
				out.Code = "conflict"
				return
			}
			out = old.Reply
			out.Replay = true
			return
		}
		out = change(e, s, c)
		s.History[key] = contract.Receipt{Command: c, Reply: out}
	})
	return
}

func change(e *contract.Env, s *contract.State, c contract.Command) contract.Reply {
	reply := func(code string) contract.Reply { return contract.Reply{Code: code} }
	if c.Action == "start" {
		if c.Actor != "host" {
			return reply("denied")
		}
		if c.Session <= s.Session {
			return reply("stale")
		}
		if s.Live || s.Phase != "idle" {
			return reply("busy")
		}
		s.Session = c.Session
		s.Live = true
		s.Members = map[string]bool{}
		s.Asked = map[string]bool{}
		return reply("ok")
	}
	if c.Session != s.Session {
		return reply("stale")
	}
	if c.Action == "repair" {
		if c.Actor != "system" {
			return reply("denied")
		}
		if s.Phase == "granting" || s.Phase == "revoking" || s.Phase == "stopping" {
			return reconcile(e, s)
		}
		return reply("ok")
	}
	if !s.Live {
		return reply("closed")
	}
	switch c.Action {
	case "stop":
		if c.Actor != "host" {
			return reply("denied")
		}
		s.Live = false
		s.Members = map[string]bool{}
		s.Asked = map[string]bool{}
		if s.Phase != "idle" {
			s.Phase = "stopping"
			s.Fence++
			return reconcile(e, s)
		}
	case "join":
		if c.Actor == "host" || c.Actor == "system" {
			return reply("denied")
		}
		s.Members[c.Actor] = true
	case "resume":
		if !s.Members[c.Actor] {
			return reply("denied")
		}
	case "leave":
		if !s.Members[c.Actor] {
			return reply("denied")
		}
		delete(s.Members, c.Actor)
		delete(s.Asked, c.Actor)
		if s.Holder == c.Actor {
			s.Phase = "revoking"
			s.Fence++
			return reconcile(e, s)
		}
	case "ask":
		if !s.Members[c.Actor] {
			return reply("denied")
		}
		if s.Holder == c.Actor {
			return reply("busy")
		}
		s.Asked[c.Actor] = true
	case "reject", "approve":
		if c.Actor != "host" {
			return reply("denied")
		}
		if !s.Members[c.Target] || !s.Asked[c.Target] {
			return reply("missing")
		}
		if c.Action == "reject" {
			delete(s.Asked, c.Target)
			return reply("ok")
		}
		if s.Phase != "idle" {
			return reply("busy")
		}
		delete(s.Asked, c.Target)
		s.Fence++
		s.Grant = s.Fence
		s.Holder = c.Target
		s.Phase = "granting"
		return reconcile(e, s)
	case "down":
		if s.Holder == "" || c.Grant != s.Grant || c.Target != s.Holder {
			return reply("stale")
		}
		if c.Actor != "host" && c.Actor != s.Holder {
			return reply("denied")
		}
		if s.Phase != "revoking" {
			s.Fence++
			s.Phase = "revoking"
		}
		return reconcile(e, s)
	default:
		return reply("invalid")
	}
	return reply("ok")
}

func reconcile(e *contract.Env, s *contract.State) contract.Reply {
	allow := s.Phase == "granting"
	grant := s.Grant
	if !e.Media.Apply(s.Session, s.Holder, grant, s.Fence, allow) {
		return contract.Reply{Code: "pending", Grant: grant}
	}
	if allow {
		s.Phase = "speaking"
	} else {
		s.Holder = ""
		s.Grant = 0
		s.Phase = "idle"
	}
	return contract.Reply{Code: "ok", Grant: grant}
}
