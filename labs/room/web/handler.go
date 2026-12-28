// Package web maps a trusted test identity to the single room r8.
// principal must be supplied by the caller. This package does not implement login.
package web

import (
	"encoding/json"
	"errors"
	"example.org/roomlab/contract"
	"io"
	"mime"
	"net/http"
)

type input struct {
	ID      string `json:"id"`
	Action  string `json:"action"`
	Session int    `json:"session"`
	Target  string `json:"target,omitempty"`
	Grant   int    `json:"grant,omitempty"`
}

func Handler(s contract.Service, e *contract.Env, principal func(*http.Request) string) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		send := func(status int, body any) {
			w.Header().Set("Content-Type", "application/json")
			w.Header().Set("Cache-Control", "no-store")
			w.WriteHeader(status)
			// The operation can have committed even if the client has gone away.
			_ = json.NewEncoder(w).Encode(body)
		}
		reject := func(status int, code string) { send(status, contract.Reply{Code: code}) }
		user := principal(r)
		if user == "" || user == "system" {
			reject(403, "denied")
			return
		}
		var method string
		switch r.URL.Path {
		case "/v1/rooms/r8/me":
			method = http.MethodGet
		case "/v1/rooms/r8/commands":
			method = http.MethodPost
		default:
			reject(404, "route")
			return
		}
		if r.Method != method {
			w.Header().Set("Allow", method)
			reject(405, "method")
			return
		}
		if method == http.MethodGet {
			state := e.Inspect(user)
			view := map[string]any{"session": state.Session, "watch": state.Watch, "publish": state.Publish}
			if state.Holder == user {
				view["grant"] = state.Grant
				view["phase"] = state.Phase
			}
			send(200, view)
			return
		}
		media, _, err := mime.ParseMediaType(r.Header.Get("Content-Type"))
		if err != nil || media != "application/json" {
			reject(415, "type")
			return
		}
		body, err := io.ReadAll(http.MaxBytesReader(w, r.Body, 2048))
		if err != nil {
			var tooBig *http.MaxBytesError
			if errors.As(err, &tooBig) {
				reject(413, "size")
			} else {
				reject(400, "read")
			}
			return
		}
		c, err := decode(body)
		if err != nil {
			reject(400, "invalid")
			return
		}
		if c.Action == "repair" {
			reject(403, "denied")
			return
		}
		reply, err := s.Do(r.Context(), contract.Command{ID: c.ID, Actor: user, Action: c.Action,
			Target: c.Target, Session: c.Session, Grant: c.Grant})
		if err != nil {
			if errors.Is(err, contract.ErrBusy) || errors.Is(err, contract.ErrClosed) {
				reject(503, "unavailable")
			} else {
				reject(503, "unknown")
			}
			return
		}
		status := 409
		switch reply.Code {
		case "ok":
			status = 200
		case "pending":
			status = 202
		case "denied":
			status = 403
		case "invalid":
			status = 400
		}
		send(status, reply)
	})
}
