// Package video models a single room and member a. The trusted room loop
// supplies a fresh view and monotonically nondecreasing server milliseconds.
// No camera, login handler, external video publisher or persistent store.
package video

type Request struct {
	ID      string `json:"id"`
	Actor   string `json:"actor"`
	Action  string `json:"action"` // block (host), on or off (member a)
	Version int    `json:"version"`
	Session int    `json:"session"`
	Grant   int    `json:"grant"`
	Seq     int    `json:"seq"`   // monotonic accepted decisions per actor, per grant
	Epoch   int    `json:"epoch"` // permission revision last seen by a
}

type Reply struct {
	Code   string `json:"code"`
	Replay bool   `json:"replay"`
	Camera bool   `json:"camera"`
	Epoch  int    `json:"epoch"`
	Until  int64  `json:"until_ms"`
}

const DurationMS int64 = 30000
