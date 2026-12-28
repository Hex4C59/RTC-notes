//go:build !practice

package video

import (
	"example.org/roomlab/contract"
	"math"
	"sync"
)

type receipt struct {
	request Request
	code    string
}

// A Policy covers the current grant and its previous request receipts.
// It is safe to call concurrently at one logical instant with the same stable view.
// Changes of authority and time are ordered by the surrounding room loop.
type Policy struct {
	mu                        sync.Mutex
	last, until               int64
	session, grant            int
	hostSeq, memberSeq, epoch int
	camera                    bool
	history                   map[contract.Key]receipt
}

func (p *Policy) Update(now int64, v contract.View, req *Request) Reply {
	p.mu.Lock()
	defer p.mu.Unlock()
	state := func(code string, replay bool) Reply {
		return Reply{Code: code, Replay: replay, Camera: p.camera, Epoch: p.epoch, Until: p.until}
	}
	if now < p.last || now > math.MaxInt64-DurationMS {
		return state("clock", false)
	}
	p.last = now
	active := v.Session > 0 && v.Live && v.Watch && v.Publish && v.Holder == "a" && v.Grant > 0 && v.Phase == "speaking"
	if !active || p.session != v.Session || p.grant != v.Grant {
		p.camera = false
		p.hostSeq, p.memberSeq, p.epoch, p.until = 0, 0, 0, 0
		p.session, p.grant = 0, 0
		if active {
			p.session, p.grant = v.Session, v.Grant
		}
	}
	// A timer merely wakes the policy up. The saved deadline is authoritative.
	if p.until != 0 && now >= p.until {
		p.until = 0
		p.epoch++
		p.camera = false
	}
	if req == nil {
		return state("observe", false)
	}
	r := *req
	if r.ID == "" || len(r.ID) > 96 || r.Session <= 0 || r.Grant <= 0 || r.Seq <= 0 || r.Epoch < 0 {
		return state("invalid", false)
	}
	if r.Action != "block" && r.Action != "on" && r.Action != "off" {
		return state("invalid", false)
	}
	if (r.Action == "block" && r.Actor != "host") || (r.Action != "block" && r.Actor != "a") {
		return state("denied", false)
	}
	if (r.Version != 2 && r.Version != 3) || (r.Version == 2 && (r.Action == "block" || r.Epoch != 0)) {
		return state("unsupported", false)
	}
	key := contract.Key{Actor: r.Actor, Session: r.Session, ID: r.ID}
	if old, found := p.history[key]; found {
		if r != old.request {
			return state("conflict", false)
		}
		return state(old.code, true)
	}
	code := p.apply(r, now)
	if p.history == nil {
		p.history = make(map[contract.Key]receipt)
	}
	p.history[key] = receipt{request: r, code: code}
	return state(code, false)
}

func (p *Policy) apply(r Request, now int64) string {
	if r.Session != p.session || r.Grant != p.grant {
		return "stale"
	}
	if r.Action == "block" {
		if r.Seq <= p.hostSeq {
			return "stale"
		}
		p.hostSeq = r.Seq
		p.epoch++
		p.until = now + DurationMS
		p.camera = false
		return "ok"
	}
	if r.Seq <= p.memberSeq {
		return "stale"
	}
	if r.Action == "on" {
		if p.until != 0 {
			return "blocked"
		}
		if r.Version == 2 && p.epoch != 0 {
			return "upgrade"
		}
		if r.Epoch != p.epoch {
			return "stale"
		}
	}
	// Off is always safe for this member's current grant with a newer sequence.
	p.memberSeq = r.Seq
	p.camera = r.Action == "on"
	return "ok"
}
