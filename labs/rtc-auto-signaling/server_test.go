package main

import (
	"bytes"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"testing"
)

func TestSignalStoreRoutesOnlyToReceiver(t *testing.T) {
	store := newSignalStore()
	payload := json.RawMessage(`{"description":{"type":"offer","sdp":"v=0"}}`)
	message, err := store.add("demo", signalInput{From: "A", To: "B", Type: "description", Payload: payload})
	if err != nil || message.Seq != 1 {
		t.Fatalf("add = %#v, %v", message, err)
	}
	if got := store.after("demo", "A", 0); len(got) != 0 {
		t.Fatalf("message routed to sender: %#v", got)
	}
	if got := store.after("demo", "B", 0); len(got) != 1 || got[0].Type != "description" {
		t.Fatalf("message not routed to receiver: %#v", got)
	}
	if got := store.after("demo", "B", message.Seq); len(got) != 0 {
		t.Fatalf("after cursor did not advance: %#v", got)
	}
}

func TestSignalHandlerRejectsWrongRole(t *testing.T) {
	store := newSignalStore()
	handler := signalHandler(store)
	body := bytes.NewBufferString(`{"from":"A","to":"A","type":"candidate","payload":{}}`)
	request := httptest.NewRequest(http.MethodPost, "/signal?room=demo", body)
	recorder := httptest.NewRecorder()
	handler.ServeHTTP(recorder, request)
	if recorder.Code != http.StatusBadRequest {
		t.Fatalf("status = %d, body = %s", recorder.Code, recorder.Body.String())
	}
}
