// Package origin models the lifetime of a shared pull at one edge process.
// 它只管理本进程内的订阅与连接身份，不拨号、不做鉴权、不保存媒体。
package origin

import "sync"

// Key 必须由完成鉴权的服务端产生。权限域不同、场次不同或编码不同就不能合并。
// 同一权限域的每位观众仍需各自通过观看检查。
type Key struct {
	Domain, Event, Track, Variant string
}

type State struct {
	Attempt uint64 // 同一路流在每次重新发起连接时也要更换编号。
	Viewers int
	Ready   bool // 表示上游已接通，不表示解出了首帧。
}

type Group struct {
	mu      sync.Mutex
	next    uint64
	entries map[Key]State
}

// Lease 的私有字段指向同一个订阅标志。即使按值复制，离开也只生效一次。
type Lease struct{ token *subscription }
type subscription struct {
	group *Group
	key   Key
	left  bool // 受 group.mu 保护
}

// Join 返回订阅凭据、当前状态和“本次是否负责发起连接”。
// 真正的连接由 Group 的拥有者管理，不从首位观众的请求继承取消信号。
func (g *Group) Join(k Key) (Lease, State, bool) {
	g.mu.Lock()
	defer g.mu.Unlock()
	if g.entries == nil {
		g.entries = make(map[Key]State)
	}
	s, exists := g.entries[k]
	if !exists {
		g.next++
		s.Attempt = g.next
	}
	s.Viewers++
	g.entries[k] = s
	return Lease{&subscription{group: g, key: k}}, s, !exists
}

// Connected 返回 false 时，调用者要关闭这次迟到的连接，不准把它挂到新状态。
// 同一连接的重复通知不创建新的资源。调用者必须确保每次尝试只启动一次。
func (g *Group) Connected(k Key, attempt uint64) bool {
	g.mu.Lock()
	defer g.mu.Unlock()
	s, ok := g.entries[k]
	if !ok || s.Attempt != attempt {
		return false
	}
	s.Ready = true
	g.entries[k] = s
	return true
}

// Ended 在仍有观众时只产生一份重试意图。实际执行前另做退避和次数限制。
// 调用方按旧编号归还旧资源，不能按流名关闭别的连接。
func (g *Group) Ended(k Key, attempt uint64) (State, bool) {
	g.mu.Lock()
	defer g.mu.Unlock()
	s, ok := g.entries[k]
	if !ok || s.Attempt != attempt {
		return State{}, false
	}
	g.next++
	s.Attempt = g.next
	s.Ready = false
	g.entries[k] = s
	return s, true
}

// Leave 在最后一位离开时给出需要停止的连接编号，其他情况返回 0。
// 本例没有保活期，实际关闭由外部按编号执行，不在持锁时等待 I/O。
func (l Lease) Leave() uint64 {
	t := l.token
	if t == nil {
		return 0
	}
	g := t.group
	g.mu.Lock()
	defer g.mu.Unlock()
	if t.left {
		return 0
	}
	t.left = true
	s := g.entries[t.key]
	s.Viewers--
	if s.Viewers == 0 {
		delete(g.entries, t.key)
		return s.Attempt
	}
	g.entries[t.key] = s
	return 0
}

func (g *Group) Snapshot(k Key) (State, bool) {
	g.mu.Lock()
	defer g.mu.Unlock()
	s, ok := g.entries[k]
	return s, ok
}
