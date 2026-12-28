package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"net/http"
	"strconv"
	"sync"
)

type signalMessage struct {
	Seq     int64           `json:"seq"`
	Room    string          `json:"room"`
	From    string          `json:"from"`
	To      string          `json:"to"`
	Type    string          `json:"type"`
	Payload json.RawMessage `json:"payload"`
}

type signalInput struct {
	From    string          `json:"from"`
	To      string          `json:"to"`
	Type    string          `json:"type"`
	Payload json.RawMessage `json:"payload"`
}

type signalStore struct {
	mu     sync.Mutex
	rooms  map[string][]signalMessage
	nextID int64
}

func newSignalStore() *signalStore {
	return &signalStore{rooms: make(map[string][]signalMessage)}
}

func validSide(side string) bool { return side == "A" || side == "B" }

func (s *signalStore) add(room string, input signalInput) (signalMessage, error) {
	if room == "" || len(room) > 80 {
		return signalMessage{}, fmt.Errorf("invalid room")
	}
	if !validSide(input.From) || !validSide(input.To) || input.From == input.To {
		return signalMessage{}, fmt.Errorf("invalid sender or receiver")
	}
	if input.Type != "description" && input.Type != "candidate" && input.Type != "candidate-complete" {
		return signalMessage{}, fmt.Errorf("invalid message type")
	}
	if len(input.Payload) == 0 || len(input.Payload) > 256*1024 {
		return signalMessage{}, fmt.Errorf("invalid payload")
	}

	s.mu.Lock()
	defer s.mu.Unlock()
	s.nextID++
	message := signalMessage{
		Seq: s.nextID, Room: room, From: input.From, To: input.To,
		Type: input.Type, Payload: append(json.RawMessage(nil), input.Payload...),
	}
	s.rooms[room] = append(s.rooms[room], message)
	return message, nil
}

func (s *signalStore) after(room, to string, after int64) []signalMessage {
	s.mu.Lock()
	defer s.mu.Unlock()
	result := make([]signalMessage, 0)
	for _, message := range s.rooms[room] {
		if message.Seq > after && message.To == to {
			result = append(result, message)
		}
	}
	return result
}

func writeJSON(w http.ResponseWriter, value any) {
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	_ = json.NewEncoder(w).Encode(value)
}

func signalHandler(store *signalStore) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Cache-Control", "no-store")
		room := r.URL.Query().Get("room")
		if r.Method == http.MethodPost {
			var input signalInput
			if err := json.NewDecoder(http.MaxBytesReader(w, r.Body, 256*1024)).Decode(&input); err != nil {
				http.Error(w, "invalid JSON", http.StatusBadRequest)
				return
			}
			message, err := store.add(room, input)
			if err != nil {
				http.Error(w, err.Error(), http.StatusBadRequest)
				return
			}
			writeJSON(w, map[string]int64{"seq": message.Seq})
			return
		}
		if r.Method != http.MethodGet {
			w.Header().Set("Allow", "GET, POST")
			http.Error(w, "method not allowed", http.StatusMethodNotAllowed)
			return
		}
		to := r.URL.Query().Get("side")
		if !validSide(to) {
			http.Error(w, "invalid side", http.StatusBadRequest)
			return
		}
		after := int64(0)
		if text := r.URL.Query().Get("after"); text != "" {
			parsed, err := strconv.ParseInt(text, 10, 64)
			if err != nil || parsed < 0 {
				http.Error(w, "invalid after", http.StatusBadRequest)
				return
			}
			after = parsed
		}
		writeJSON(w, store.after(room, to, after))
	})
}

func main() {
	addr := flag.String("addr", "127.0.0.1:8766", "HTTP listen address")
	dir := flag.String("dir", ".", "directory containing index.html and app.js")
	flag.Parse()

	store := newSignalStore()
	mux := http.NewServeMux()
	mux.Handle("/signal", signalHandler(store))
	mux.Handle("/", http.FileServer(http.Dir(*dir)))
	server := &http.Server{Addr: *addr, Handler: mux}
	fmt.Printf("READY http://%s/\n", *addr)
	if err := server.ListenAndServe(); err != nil && err != http.ErrServerClosed {
		panic(err)
	}
}
