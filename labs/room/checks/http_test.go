package checks

import (
	"encoding/json"
	"example.org/roomlab/web"
	"fmt"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

const route = "/v1/rooms/r8/commands"
const mine = "/v1/rooms/r8/me"

func (f *fixture) request(user, method, path, body string, expected int) map[string]any {
	f.t.Helper()
	// user belongs to the fixture, never to a header or JSON field.
	h := web.Handler(f.svc, f.e, func(r *http.Request) string { return user })
	req := httptest.NewRequest(method, path, strings.NewReader(body))
	req.Header.Set("Content-Type", "application/json; charset=utf-8")
	rec := httptest.NewRecorder()
	h.ServeHTTP(rec, req)
	var out map[string]any
	if rec.Code != expected || rec.Header().Get("Cache-Control") != "no-store" ||
		json.Unmarshal(rec.Body.Bytes(), &out) != nil {
		f.t.Fatalf("got %d %s want %d", rec.Code, rec.Body.String(), expected)
	}
	return out
}

func TestWire(t *testing.T) {
	f := setup(t)
	f.request("", "GET", mine, "", 403)
	f.request("system", "GET", mine, "", 403)
	f.request("a", "GET", route, "", 405)
	f.request("a", "GET", "/v1/rooms/r9/me", "", 404)
	f.request("a", "POST", route, strings.Repeat("x", 2049), 413)
	for _, body := range []string{
		`{"id":"s","action":"start","session":1,"actor":"host"}`,
		`{"id":"s","action":"start","session":1,"action":"join"}`,
		`{"id":"s","action":"start","session":1} {}`, `{}`, `{"id":null}`, `[]`} {
		f.request("a", "POST", route, body, 400)
	}
	start := `{"id":"s","action":"start","session":1}`
	f.request("a", "POST", route, start, 403)
	f.request("host", "POST", route, start, 200)
	f.request("a", "POST", route, `{"id":"j","action":"join","session":1}`, 200)
	f.request("a", "POST", route, `{"id":"a","action":"ask","session":1}`, 200)
	p := `{"id":"p","action":"approve","session":1,"target":"a"}`
	f.e.Lost.Store(true)
	f.request("host", "POST", route, p, 503)
	grant := f.request("host", "POST", route, p, 200)
	if grant["replay"] != true || grant["grant"] != float64(1) {
		t.Fatal(grant)
	}
	f.request("host", "POST", route, strings.Replace(p, `"a"`, `"b"`, 1), 409)
	d := fmt.Sprintf(`{"id":"d","action":"down","session":1,"target":"a","grant":%.0f}`, grant["grant"])
	f.e.Media.Down.Store(true)
	f.request("a", "POST", route, d, 202)
	if f.request("a", "GET", mine, "", 200)["publish"] != true {
		t.Fatal("timeout hidden")
	}
	f.e.Media.Down.Store(false)
	f.request("a", "POST", route, `{"id":"r","action":"repair","session":1}`, 403)
	f.want(command("r", "system", "repair", "", 1, 0), "ok")
	f.request("a", "POST", route, d, 202)
	now := f.request("a", "GET", mine, "", 200)
	if now["publish"] != false || now["watch"] != true || f.e.Media.Changes() != 2 {
		t.Fatal(now)
	}
	t.Logf("historical=202 current: watch=%v publish=%v changes=%d", now["watch"], now["publish"], f.e.Media.Changes())
}
