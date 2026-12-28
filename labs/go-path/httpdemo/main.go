package main

import (
	"context"
	"errors"
	"fmt"
	"io"
	"net"
	"net/http"
	"time"
)

func room(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodGet {
		http.Error(w, "GET only", http.StatusMethodNotAllowed)
		return
	}
	if r.URL.Path != "/room/8" {
		http.NotFound(w, r)
		return
	}
	ctx, cancel := context.WithTimeout(r.Context(), 100*time.Millisecond)
	defer cancel()
	// A synthetic dependency that can stop replying.
	if r.URL.Query().Get("stall") == "1" {
		<-ctx.Done()
		if errors.Is(ctx.Err(), context.DeadlineExceeded) {
			http.Error(w, "room lookup timeout", http.StatusGatewayTimeout)
		}
		return
	}
	fmt.Fprintln(w, "room=8")
}
func run() error {
	ln, err := net.Listen("tcp", "127.0.0.1:0")
	if err != nil {
		return err
	}
	srv := &http.Server{Handler: http.HandlerFunc(room), ReadHeaderTimeout: time.Second, WriteTimeout: 3 * time.Second}
	defer srv.Close()
	done := make(chan error, 1)
	go func() { done <- srv.Serve(ln) }()
	client := &http.Client{Timeout: 2 * time.Second, Transport: &http.Transport{Proxy: nil}}
	defer client.CloseIdleConnections()
	for _, path := range []string{"/room/8", "/room/8?stall=1", "/room/8", "/room/9"} {
		response, err := client.Get("http://" + ln.Addr().String() + path)
		if err != nil {
			return err
		}
		data, readErr := io.ReadAll(io.LimitReader(response.Body, 1024))
		response.Body.Close()
		if readErr != nil {
			return readErr
		}
		fmt.Printf("%d %s", response.StatusCode, data)
	}
	ctx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
	defer cancel()
	if err := srv.Shutdown(ctx); err != nil {
		return err
	}
	if err := <-done; !errors.Is(err, http.ErrServerClosed) {
		return fmt.Errorf("serve returned %v", err)
	}
	fmt.Println("stopped")
	return nil
}
func main() {
	if err := run(); err != nil {
		panic(err)
	}
}
