// 本机教学服务器：一位视频发布者、两位独立订阅者，以及 UDP TURN。
// 固定实验账号、无房间鉴权；只监听 loopback，不作为公网部署配置。
package main

import (
	"context"
	"encoding/json"
	"flag"
	"fmt"
	"log"
	"net"
	"net/http"
	"os"
	"os/signal"
	"path/filepath"
	"sync"
	"sync/atomic"
	"time"

	"github.com/pion/ice/v4"
	"github.com/pion/rtcp"
	"github.com/pion/turn/v4"
	"github.com/pion/webrtc/v4"
)

type leg struct {
	id      string
	role    string
	pc      *webrtc.PeerConnection
	track   *webrtc.TrackLocalStaticRTP
	packets atomic.Uint64
	bytes   atomic.Uint64
	errors  atomic.Uint64
	writeNS atomic.Uint64
}
type room struct {
	mu          sync.Mutex
	api         *webrtc.API
	next        uint64
	publisher   *leg
	subscribers map[string]*leg
	sourceSSRC  atomic.Uint32
	packets     atomic.Uint64
	bytes       atomic.Uint64
}

func (r *room) pli() {
	r.mu.Lock()
	pub := r.publisher
	ssrc := r.sourceSSRC.Load()
	r.mu.Unlock()
	if pub != nil && ssrc != 0 {
		_ = pub.pc.WriteRTCP([]rtcp.Packet{&rtcp.PictureLossIndication{MediaSSRC: ssrc}})
	}
}
func (r *room) closeID(id string) {
	r.mu.Lock()
	var closing []*leg
	if r.publisher != nil && r.publisher.id == id {
		closing = append(closing, r.publisher)
		r.publisher = nil
		for _, sub := range r.subscribers {
			closing = append(closing, sub)
		}
		r.subscribers = make(map[string]*leg)
	} else if sub := r.subscribers[id]; sub != nil {
		closing = append(closing, sub)
		delete(r.subscribers, id)
	}
	r.mu.Unlock()
	for _, l := range closing {
		_ = l.pc.Close()
		log.Printf("closed id=%s role=%s", l.id, l.role)
	}
}
func (r *room) offer(w http.ResponseWriter, req *http.Request) {
	if req.Method != "POST" {
		http.Error(w, "POST required", 405)
		return
	}
	var input struct {
		Role        string                    `json:"role"`
		Description webrtc.SessionDescription `json:"description"`
	}
	if err := json.NewDecoder(http.MaxBytesReader(w, req.Body, 1<<20)).Decode(&input); err != nil || (input.Role != "publish" && input.Role != "subscribe") || input.Description.Type != webrtc.SDPTypeOffer {
		http.Error(w, "invalid role or offer", 400)
		return
	}
	pc, err := r.api.NewPeerConnection(webrtc.Configuration{})
	if err != nil {
		http.Error(w, err.Error(), 500)
		return
	}
	l := &leg{pc: pc, role: input.Role}
	r.mu.Lock()
	if input.Role == "publish" && r.publisher != nil {
		r.mu.Unlock()
		_ = pc.Close()
		http.Error(w, "publisher already exists", 409)
		return
	}
	r.next++
	l.id = fmt.Sprintf("pc-%d", r.next)
	if input.Role == "publish" {
		r.publisher = l
		r.sourceSSRC.Store(0)
		r.packets.Store(0)
		r.bytes.Store(0)
	} else {
		r.subscribers[l.id] = l
	}
	r.mu.Unlock()
	success := false
	defer func() {
		if !success {
			r.closeID(l.id)
		}
	}()
	pc.OnConnectionStateChange(func(s webrtc.PeerConnectionState) {
		log.Printf("id=%s role=%s connection=%s", l.id, l.role, s)
		if s == webrtc.PeerConnectionStateFailed {
			r.closeID(l.id)
		}
	})
	if input.Role == "publish" {
		pc.OnTrack(func(t *webrtc.TrackRemote, _ *webrtc.RTPReceiver) {
			if t.Kind() != webrtc.RTPCodecTypeVideo || t.Codec().MimeType != webrtc.MimeTypeVP8 {
				log.Printf("unexpected codec=%s", t.Codec().MimeType)
				r.closeID(l.id)
				return
			}
			r.mu.Lock()
			if r.publisher != l {
				r.mu.Unlock()
				return
			}
			r.sourceSSRC.Store(uint32(t.SSRC()))
			r.mu.Unlock()
			log.Printf("source id=%s ssrc=%d codec=%s", l.id, t.SSRC(), t.Codec().MimeType)
			r.pli()
			for {
				packet, _, e := t.ReadRTP()
				if e != nil {
					return
				}
				size := uint64(packet.MarshalSize())
				// 不把发布连接的 MID/TWCC 等扩展复制到独立下行传输。
				forwarded := packet.Clone()
				forwarded.Extension = false
				forwarded.Extensions = nil
				forwarded.ExtensionProfile = 0
				submittedSize := uint64(forwarded.MarshalSize())
				r.mu.Lock()
				// 发布者已经被关闭或换代时，旧读循环不能写入新房间的计数和订阅。
				if r.publisher != l {
					r.mu.Unlock()
					return
				}
				r.packets.Add(1)
				r.bytes.Add(size)
				subs := make([]*leg, 0, len(r.subscribers))
				for _, s := range r.subscribers {
					if s.track != nil {
						subs = append(subs, s)
					}
				}
				r.mu.Unlock()
				for _, s := range subs {
					start := time.Now()
					e = s.track.WriteRTP(forwarded)
					s.writeNS.Add(uint64(time.Since(start).Nanoseconds()))
					if e != nil {
						s.errors.Add(1)
					} else {
						s.packets.Add(1)
						s.bytes.Add(submittedSize)
					}
				}
			}
		})
	} else {
		track, e := webrtc.NewTrackLocalStaticRTP(webrtc.RTPCodecCapability{MimeType: webrtc.MimeTypeVP8, ClockRate: 90000}, "video", "publisher")
		if e != nil {
			http.Error(w, e.Error(), 500)
			return
		}
		sender, e := pc.AddTrack(track)
		if e != nil {
			http.Error(w, e.Error(), 500)
			return
		}
		r.mu.Lock()
		l.track = track
		r.mu.Unlock()
		go func() {
			for {
				packets, _, e := sender.ReadRTCP()
				if e != nil {
					return
				}
				for _, p := range packets {
					switch p.(type) {
					case *rtcp.PictureLossIndication, *rtcp.FullIntraRequest:
						r.pli()
					}
				}
			}
		}()
	}
	if err = pc.SetRemoteDescription(input.Description); err != nil {
		http.Error(w, err.Error(), 400)
		return
	}
	answer, err := pc.CreateAnswer(nil)
	if err != nil {
		http.Error(w, err.Error(), 500)
		return
	}
	gathered := webrtc.GatheringCompletePromise(pc)
	if err = pc.SetLocalDescription(answer); err != nil {
		http.Error(w, err.Error(), 500)
		return
	}
	select {
	case <-gathered:
	case <-req.Context().Done():
		return
	case <-time.After(10 * time.Second):
		http.Error(w, "gather timeout", 504)
		return
	}
	w.Header().Set("Content-Type", "application/json")
	if err = json.NewEncoder(w).Encode(map[string]any{"id": l.id, "description": pc.LocalDescription()}); err != nil {
		return
	}
	success = true
	if input.Role == "subscribe" {
		r.pli()
	}
}
func (r *room) stats(w http.ResponseWriter, _ *http.Request) {
	r.mu.Lock()
	defer r.mu.Unlock()
	legs := []map[string]any{}
	for _, s := range r.subscribers {
		legs = append(legs, map[string]any{"id": s.id, "connection": s.pc.ConnectionState().String(), "rtpPacketsSubmitted": s.packets.Load(), "rtpBytesSubmitted": s.bytes.Load(), "writeErrors": s.errors.Load(), "writeCallTotalMs": float64(s.writeNS.Load()) / 1e6})
	}
	pub := ""
	if r.publisher != nil {
		pub = r.publisher.id
	}
	w.Header().Set("Content-Type", "application/json")
	_ = json.NewEncoder(w).Encode(map[string]any{"publisher": pub, "sourceRtpPackets": r.packets.Load(), "sourceRtpBytes": r.bytes.Load(), "subscribers": legs})
}

// Both TURN peers and the SFU must stay on this computer. Adding a loopback
// candidate alone would still allow other network interfaces.
func localIP(ip net.IP) bool { return ip.Equal(net.IPv4(127, 0, 0, 1)) }

func teachingAPI() *webrtc.API {
	setting := webrtc.SettingEngine{}
	setting.SetNetworkTypes([]webrtc.NetworkType{webrtc.NetworkTypeUDP4})
	setting.SetIncludeLoopbackCandidate(true)
	setting.SetIPFilter(localIP)
	setting.SetRemoteIPFilter(localIP)
	setting.SetICEMulticastDNSMode(ice.MulticastDNSModeDisabled)
	return webrtc.NewAPI(webrtc.WithSettingEngine(setting))
}

func main() {
	root := flag.String("root", "../..", "知识库根目录")
	raw := flag.String("raw-dir", "", "仅提供该目录中的 sample.yuv 与 sample.pcm")
	flag.Parse()
	udp, err := net.ListenPacket("udp4", "127.0.0.1:3478")
	if err != nil {
		log.Fatal(err)
	}
	turnServer, err := turn.NewServer(turn.ServerConfig{Realm: "rtc-local-lab", AuthHandler: func(user, realm string, _ net.Addr) ([]byte, bool) {
		if user != "rtc-lab" {
			return nil, false
		}
		return turn.GenerateAuthKey(user, realm, "local-demo-password"), true
	}, PacketConnConfigs: []turn.PacketConnConfig{{
		PacketConn:            udp,
		PermissionHandler:     func(_ net.Addr, peer net.IP) bool { return localIP(peer) },
		RelayAddressGenerator: &turn.RelayAddressGeneratorStatic{RelayAddress: net.ParseIP("127.0.0.1"), Address: "127.0.0.1"}}}})
	if err != nil {
		_ = udp.Close()
		log.Fatal(err)
	}
	defer turnServer.Close()
	api := teachingAPI()
	r := &room{api: api, subscribers: make(map[string]*leg)}
	mux := http.NewServeMux()
	mux.HandleFunc("/api/offer", r.offer)
	mux.HandleFunc("/api/stats", r.stats)
	mux.HandleFunc("/api/close", func(w http.ResponseWriter, q *http.Request) {
		if q.Method != "POST" {
			http.Error(w, "POST required", 405)
			return
		}
		r.closeID(q.URL.Query().Get("id"))
		w.WriteHeader(204)
	})
	mux.Handle("/sfu/", http.StripPrefix("/sfu/", http.FileServer(http.Dir(filepath.Join(*root, "labs/rtc-sfu")))))
	mux.Handle("/two-tabs/", http.StripPrefix("/two-tabs/", http.FileServer(http.Dir(filepath.Join(*root, "labs/rtc-two-tabs")))))
	if *raw != "" {
		for _, name := range []string{"sample.yuv", "sample.pcm"} {
			filename := filepath.Join(*raw, name)
			mux.HandleFunc("/raw/"+name, func(w http.ResponseWriter, q *http.Request) { http.ServeFile(w, q, filename) })
		}
	}
	mux.Handle("/lessons/", http.StripPrefix("/lessons/", http.FileServer(http.Dir(filepath.Join(*root, "lessons")))))
	mux.Handle("/assets/", http.StripPrefix("/assets/", http.FileServer(http.Dir(filepath.Join(*root, "assets")))))
	for _, directory := range []string{"10-课程", "11-工程实验", "12-验证记录", "teaching-cards"} {
		prefix := "/" + directory + "/"
		mux.Handle(prefix, http.StripPrefix(prefix, http.FileServer(http.Dir(filepath.Join(*root, directory)))))
	}
	mux.HandleFunc("/11-工程实验/浏览器双端通话实验.md", func(w http.ResponseWriter, q *http.Request) {
		http.ServeFile(w, q, filepath.Join(*root, "11-工程实验/浏览器双端通话实验.md"))
	})
	server := &http.Server{Addr: "127.0.0.1:8090", Handler: http.HandlerFunc(func(w http.ResponseWriter, q *http.Request) {
		if q.Host != "127.0.0.1:8090" && q.Host != "localhost:8090" {
			http.Error(w, "use local host", http.StatusForbidden)
			return
		}
		if origin := q.Header.Get("Origin"); origin != "" && origin != "http://"+q.Host {
			http.Error(w, "use the local lab page", http.StatusForbidden)
			return
		}
		w.Header().Set("Cache-Control", "no-store")
		mux.ServeHTTP(w, q)
	}), ReadHeaderTimeout: 5 * time.Second}
	signals := make(chan os.Signal, 1)
	signal.Notify(signals, os.Interrupt)
	go func() {
		<-signals
		r.mu.Lock()
		ids := []string{}
		if r.publisher != nil {
			ids = append(ids, r.publisher.id)
		}
		for id := range r.subscribers {
			ids = append(ids, id)
		}
		r.mu.Unlock()
		for _, id := range ids {
			r.closeID(id)
		}
		ctx, cancel := context.WithTimeout(context.Background(), 3*time.Second)
		defer cancel()
		_ = server.Shutdown(ctx)
	}()
	log.Print("HTTP http://127.0.0.1:8090/sfu/ ; TURN udp 127.0.0.1:3478 ; user=rtc-lab password=local-demo-password")
	if err = server.ListenAndServe(); err != nil && err != http.ErrServerClosed {
		log.Fatal(err)
	}
}
