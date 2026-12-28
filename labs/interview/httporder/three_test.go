//go:build h3

package httporder

import (
	"context"
	"crypto/tls"
	"crypto/x509"
	"errors"
	"net"
	"net/http"
	"net/http/httptest"
	"testing"

	"github.com/quic-go/quic-go"
	"github.com/quic-go/quic-go/http3"
)

func TestThree(t *testing.T) {
	// 使用 Go httptest 自带的测试身份，仅把这张证书加入本次测试的信任集合。
	// HTTP/3 数据都经过下面的本机 UDP 端点。没有关闭证书校验。
	identity := httptest.NewTLSServer(http.NotFoundHandler())
	defer identity.Close()
	roots := x509.NewCertPool()
	roots.AddCert(identity.Certificate())
	packet, err := net.ListenPacket("udp4", "127.0.0.1:0")
	if err != nil {
		t.Fatal(err)
	}
	defer packet.Close()
	s := newLesson()
	srv := &http3.Server{
		TLSConfig:   &tls.Config{Certificates: identity.TLS.Certificates},
		Handler:     s,
		ConnContext: func(ctx context.Context, _ *quic.Conn) context.Context { return s.number(ctx) },
	}
	exit := make(chan error, 1)
	go func() { exit <- srv.Serve(packet) }()
	defer func() {
		if err := srv.Close(); err != nil {
			t.Error(err)
		}
		if err := <-exit; err != nil && !errors.Is(err, http.ErrServerClosed) {
			t.Error(err)
		}
	}()
	transport := &http3.Transport{TLSClientConfig: &tls.Config{RootCAs: roots}}
	defer transport.Close()
	client := &http.Client{Transport: transport}
	multiplex(t, s, client, "https://"+packet.LocalAddr().String(), 3)
}
