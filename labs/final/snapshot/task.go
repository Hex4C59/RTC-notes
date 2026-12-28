// A display cache for a single room. Never grants permission.
package checkview

type Notice struct {
	Session int64
	Version int64
	Full    bool // true = complete count, false = signed delta
	Value   int64
}
type View struct {
	Session int64 // newest session observed
	Version int64 // version of last installed count in this session, or 0
	Count   int64 // last installed count in this session, 0 if none
	Need    int64 // 0 = display; otherwise require full snapshot at least this new
}
type Result struct {
	Code string // invalid, stale, load, applied
	View View
}
type Cache interface {
	Apply(Notice) Result
	Read() View
}
