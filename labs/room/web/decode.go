package web

import (
	"bytes"
	"encoding/json"
	"errors"
	"io"
	"unicode/utf8"
)

// Accept one object with exactly the documented field names and kinds.
func decode(body []byte) (input, error) {
	bad := errors.New("want one command object")
	if !utf8.Valid(body) {
		return input{}, bad
	}
	d := json.NewDecoder(bytes.NewReader(body))
	open, err := d.Token()
	if err != nil || open != json.Delim('{') {
		return input{}, bad
	}
	var cmd input
	keys := map[string]any{"id": &cmd.ID, "action": &cmd.Action, "session": &cmd.Session, "grant": &cmd.Grant, "target": &cmd.Target}
	for d.More() {
		t, err := d.Token()
		name, ok := t.(string)
		dest, known := keys[name]
		if err != nil || !ok || !known {
			return input{}, bad
		}
		delete(keys, name)
		var val json.RawMessage
		if d.Decode(&val) != nil || bytes.Equal(val, []byte("null")) || json.Unmarshal(val, dest) != nil {
			return input{}, bad
		}
	}
	if end, err := d.Token(); err != nil || end != json.Delim('}') {
		return input{}, bad
	}
	if _, err := d.Token(); err != io.EOF {
		return input{}, bad
	}
	if cmd.ID == "" || cmd.Session <= 0 || cmd.Action == "" || cmd.Grant < 0 {
		return input{}, bad
	}
	return cmd, nil
}
