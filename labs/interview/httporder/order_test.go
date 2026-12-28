// 核对顺序，不比较快慢。先让 /slow 等待明确的放行通知，再请求 /fast。
// 本例不制造丢包，不通过 sleep 或固定网络时延猜测谁先完成。
package httporder

import (
	"bufio"
	"context"
	"fmt"
	"io"
	"net"
	"net/http"
	"net/http/httptest"
	"sync"
	"sync/atomic"
	"testing"
	"time"
)

type connectionKey struct{}

type lesson struct {
	opened        atomic.Int32
	entered       chan struct{}
	release       chan struct{}
	start, finish sync.Once
}

func newLesson() *lesson {
	return &lesson{entered: make(chan struct{}), release: make(chan struct{})}
}

func (s *lesson) allowSlow() { s.finish.Do(func() { close(s.release) }) }

// 每建立一条连接只分配一次编号。不能只凭“两个请求访问了同一个地址”判定共用连接。
func (s *lesson) number(ctx context.Context) context.Context {
	return context.WithValue(ctx, connectionKey{}, s.opened.Add(1))
}

func (s *lesson) ServeHTTP(w http.ResponseWriter, r *http.Request) {
	if r.URL.Path == "/slow" {
		s.start.Do(func() { close(s.entered) })
		select {
		case <-s.release:
		case <-r.Context().Done():
			return
		}
	}
	fmt.Fprintf(w, "%s connection=%v", r.URL.Path, r.Context().Value(connectionKey{}))
}

func read(resp *http.Response, err error) (string, error) {
	if err != nil {
		return "", err
	}
	defer resp.Body.Close()
	data, err := io.ReadAll(resp.Body)
	if err != nil || resp.StatusCode != 200 {
		return "", fmt.Errorf("read=%v status=%d", err, resp.StatusCode)
	}
	return fmt.Sprintf("%d %s", resp.ProtoMajor, data), nil
}

func TestOne(t *testing.T) {
	s := newLesson()
	server := httptest.NewUnstartedServer(s)
	server.Config.ConnContext = func(ctx context.Context, _ net.Conn) context.Context { return s.number(ctx) }
	server.Start()
	defer server.Close()
	defer s.allowSlow()
	c, err := net.DialTimeout("tcp", server.Listener.Addr().String(), 5*time.Second)
	if err != nil {
		t.Fatal(err)
	}
	defer c.Close()
	if err = c.SetDeadline(time.Now().Add(8 * time.Second)); err != nil {
		t.Fatal(err)
	}
	// 写入第二条请求时没有等待第一条回答。两个 GET 共用一条 HTTP/1.1 连接。
	_, err = io.WriteString(c, "GET /slow HTTP/1.1\r\nHost: localhost\r\n\r\n"+
		"GET /fast HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n")
	if err != nil {
		t.Fatal(err)
	}
	select {
	case <-s.entered:
	case <-time.After(5 * time.Second):
		t.Fatal("slow never started")
	}
	s.allowSlow()
	buf := bufio.NewReader(c)
	// 按实际收到的响应顺序读两次，逐次核对正文、协议和服务端分配的连接号。
	for _, path := range []string{"/slow", "/fast"} {
		v, err := read(http.ReadResponse(buf, nil))
		if err != nil || v != "1 "+path+" connection=1" {
			t.Fatalf("got=%q err=%v", v, err)
		}
		t.Log(v)
	}
}

// 同一个检查分别用于 HTTP/2 和 HTTP/3。/fast 必须在放开 /slow 之前读完。
func multiplex(t *testing.T, s *lesson, client *http.Client, url string, major int) {
	t.Helper()
	defer s.allowSlow()
	client.Timeout = 8 * time.Second
	type result struct {
		body string
		err  error
	}
	slow := make(chan result, 1)
	go func() {
		v, err := read(client.Get(url + "/slow"))
		slow <- result{v, err}
	}()
	select {
	case <-s.entered:
	case x := <-slow:
		t.Fatalf("slow failed before handler: %v", x)
	case <-time.After(5 * time.Second):
		t.Fatal("slow never started")
	}
	fast, err := read(client.Get(url + "/fast"))
	// 即使快速请求失败，也先释放另一条流，避免测试本身泄漏任务。
	s.allowSlow()
	x := <-slow
	if err != nil || x.err != nil {
		t.Fatalf("fast=%v slow=%v", err, x.err)
	}
	if fast != fmt.Sprintf("%d /fast connection=1", major) ||
		x.body != fmt.Sprintf("%d /slow connection=1", major) || s.opened.Load() != 1 {
		t.Fatalf("got=%q then %q, opened=%d", fast, x.body, s.opened.Load())
	}
	t.Log(fast, "then", x.body)
}

func TestTwo(t *testing.T) {
	s := newLesson()
	server := httptest.NewUnstartedServer(s)
	server.EnableHTTP2 = true
	server.Config.ConnContext = func(ctx context.Context, _ net.Conn) context.Context { return s.number(ctx) }
	server.StartTLS()
	defer server.Close()
	multiplex(t, s, server.Client(), server.URL, 2)
}
