package httporder

import (
	"fmt"
	"io"
	"net"
	"testing"
	"time"
)

// 一条教学消息的第一字节是长度，随后是正文。服务端并不知道客户端写了几次。
func receive(listener *net.TCPListener) error {
	if err := listener.SetDeadline(time.Now().Add(6 * time.Second)); err != nil {
		return err
	}
	c, err := listener.AcceptTCP()
	if err != nil {
		return err
	}
	defer c.Close()
	if err := c.SetDeadline(time.Now().Add(5 * time.Second)); err != nil {
		return err
	}
	var head [1]byte
	if _, err := io.ReadFull(c, head[:]); err != nil {
		return err
	}
	body := make([]byte, int(head[0]))
	if _, err := io.ReadFull(c, body); err != nil {
		return err
	}
	if string(body) != "mute" {
		return fmt.Errorf("bad command %q", body)
	}
	// 这条应用答复说明已经拼出完整消息。它与 TCP 的字节确认是两件事。
	_, err = c.Write([]byte("OK"))
	return err
}

func TestTiny(t *testing.T) {
	for _, tc := range []struct{ noDelay, split bool }{{false, true}, {true, true}, {false, false}, {true, false}} {
		t.Run(fmt.Sprintf("nodelay=%t/split=%t", tc.noDelay, tc.split), func(t *testing.T) {
			l, err := net.ListenTCP("tcp4", &net.TCPAddr{IP: net.IPv4(127, 0, 0, 1)})
			if err != nil {
				t.Fatal(err)
			}
			defer l.Close()
			finished := make(chan error, 1)
			go func() { finished <- receive(l) }()
			raw, err := net.DialTimeout("tcp4", l.Addr().String(), 5*time.Second)
			if err != nil {
				t.Fatal(err)
			}
			c := raw.(*net.TCPConn)
			defer c.Close()
			if err := c.SetDeadline(time.Now().Add(5 * time.Second)); err != nil {
				t.Fatal(err)
			}
			if err := c.SetNoDelay(tc.noDelay); err != nil {
				t.Fatal(err)
			}
			chunks := [][]byte{[]byte("\x04mute")}
			if tc.split {
				chunks = [][]byte{{4}, []byte("mute")}
			}
			for _, chunk := range chunks {
				if n, err := c.Write(chunk); n != len(chunk) || err != nil {
					t.Fatalf("write n=%d err=%v", n, err)
				}
			}
			var answer [2]byte
			if _, err := io.ReadFull(c, answer[:]); err != nil {
				t.Fatal(err)
			}
			if err := <-finished; err != nil {
				t.Fatal(err)
			}
			if string(answer[:]) != "OK" {
				t.Fatalf("reply=%q", answer)
			}
			t.Logf("writes=%d bytes=5 reply=%s", len(chunks), answer)
		})
	}
}
