// Package finalroom is a bounded-time exercise on one server, without any I/O.
package finalroom

type Request struct {
	At     int64 // simulated server milliseconds. Not part of request identity.
	Room   string
	User   string
	ID     string
	Target string
}
type Decision struct {
	Code   string // ok, busy, conflict, invalid, clock
	Replay bool
}
type Service interface {
	Admit(Request) Decision
	// The logical time is the latest well-formed request processed.
	Counts() (rooms, accepted, receipts int)
}
