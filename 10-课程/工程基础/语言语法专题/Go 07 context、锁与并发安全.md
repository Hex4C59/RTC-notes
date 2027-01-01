---
tags: [rtc/learning, rtc/tutorial, go]
type: learning-guide
status: growing
---

# Go 07 context、锁与并发安全

> [!tip] 本课场景
> 直播间用户请求加入房间，后台要同时查 Redis 房间信息、调转码服务分配机器、写数据库成员表。前端用户 3 秒后关掉页面走了，或者整个请求超过 800 ms 预算——这三步里正在排队的查询必须**立刻被取消**，不能继续白白占用服务器资源。与此同时，多个处理连接 goroutine 共用的房间在线人数表必须加锁防并发写坏。本课把 Go 服务端最核心的 **context 取消传播**与**锁/竞态控制**讲透。

## 1. `context.Context`：超时、取消与截止时间的传递

Go 的 `context` 是一套在 goroutine 调用链之间传递“停止信号 + 截止时间 + 请求级元数据”的标准接口。核心方法：
- `ctx.Done()`：返回一个只读 channel，一旦超时或被主动取消，这个 channel 被关闭（`<-ctx.Done()` 立即返回）。
- `ctx.Err()`：返回取消的具体原因（`context.Canceled` 表示被主动取消，`context.DeadlineExceeded` 表示超时）。
- `ctx.Deadline()`：返回该 ctx 设定的截止时间（如果有的话）。

**使用规范（面试和 Code Review 必查）**：
1. **作为函数的第一个参数传入**，参数名统一叫 `ctx`，类型写成接口类型 `ctx context.Context`（不要写 `*context.Context` 指针）。
2. **不要把 `context` 存进结构体字段里长期保存**（request-scoped 的请求取消上下文随一次请求生灭，挂在长命 struct 上会串生命周期；少数长命后台 worker 例外但谨慎）。
3. **调用 `WithTimeout` / `WithCancel` 创建的子 context 必须配对 `defer cancel()`**：`ctx, cancel := context.WithTimeout(parent, 500*time.Millisecond)`，用完立刻 `defer cancel()`。这不仅释放计时器，还能避免上下文树泄漏子节点占内存。
4. **`context.WithValue` 只用来传少量请求范围的附加元数据**（如 trace id、request id），类型用自定义未导出 key 类型避免字符串撞名；**绝不拿 `WithValue` 传普通函数参数或依赖注入组件**，那样会把隐式依赖藏得谁也看不清。
5. **传给 `select` 阻塞分支响应取消**：子函数里如果收到取消，应尽快清理并返回错误。例如 `select { case res := <-workCh: return res; case <-ctx.Done(): return ctx.Err() }`。注意：如果子函数在取消后还往**无缓冲 channel `workCh`** 里发结果，而调用方收到 `ctx.Done()` 已经先走了，子 goroutine 就会永远卡在 `workCh <- result` 上造成 goroutine 泄漏——解决办法是把 `workCh` 做成容量 1 的缓冲 channel（够放下本次结果就不阻塞），或在发送端也写 `select { case workCh <- res: case <-ctx.Done(): }`。这是并发题里极高频的考点！

另外 `signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)` 可以把操作系统的 Ctrl+C / SIGTERM 信号转成 context 取消信号：信号一到，根 context 取消，所有子任务收到取消信号依次退出，配合 `http.Server.Shutdown(ctx)` 完成优雅关闭（见下文第 3 节）。

## 2. `sync.Mutex`、`RWMutex` 与原子变量

- **`sync.Mutex` 互斥锁**：Go 里锁是值类型，拷贝一个已使用过的 `Mutex` 会导致锁失效或 panic，所以**包含锁的结构体通常用指针接收者方法**，不要按值拷贝结构体。标准配对写法：

```go
package main

import (
	"fmt"
	"sync"
)

type Counter struct {
	mu sync.Mutex
	n  int
}

func (c *Counter) Inc() {
	c.mu.Lock()
	defer c.mu.Unlock() // 函数返回前无论哪条路退出都会解锁
	c.n++
}

func main() {
	c := &Counter{}
	c.Inc()
	c.Inc()
	fmt.Println("count =", c.n)
}
```

- **`sync.RWMutex` 读写锁**：读多写少的缓存表适用。`RLock()` 多个读者可同时进入；`Lock()` 写者会等所有读者退出，且新读者在写者等待时会被挡住。注意：**读锁持有期间不要尝试升级为写锁**（`mu.RLock()` 后又调 `mu.Lock()` 会死锁），也不要在持写锁时嵌套 `RLock()`。修改临界区极短的场景直接用普通 `Mutex` 更简单可靠。
- **原子操作 `sync/atomic`（Go 1.19+ 泛型类型）**：`var count atomic.Int64` 调 `count.Add(1)`、`count.Load()`、`count.Store(0)` 比锁轻量，适合独立计数器（如收包数、在线人数快照展示）。多个字段必须“一起改或一起不改”时不能用单个原子变量替代锁。
- **不要在锁内做慢 I/O 或长时间 `sleep`**：拿着 `mu` 去发网络请求，一旦对方卡住，所有其它想进临界区的 goroutine 全部排队堵死，小锁变成全服务瓶颈。能先在锁外准备好数据、锁内只改内存指针，就尽量缩短临界区。

## 3. 竞态检测与优雅退出

Go 自带竞态检测器：把测试或程序加 `-race` 参数跑一遍：

```powershell
go test -race ./...
go run -race main.go
```

如果存在数据竞争，程序会打印 `WARNING: DATA RACE` 和读写两端的完整堆栈并把退出码设为非 0。**不要把 `-race` 跑通当成证明“绝对没有并发 bug”**（它只检测运行时实际跑到的执行交错），但开发自测能 100% 抓出被触发的竞争。

环境小提示：`-race` 底层依赖 cgo 和系统 C 编译器（Windows 下需要 gcc/clang）。如果跑 `-race` 时报 `cgo: C compiler ... not found`，用 `go env CC` 查看当前指向的编译器路径，再用 `go env -w CC=gcc`（确保 `gcc` 在 PATH 中）或指向本机实际存在的 clang/gcc 路径即可，不需要改 Go 代码。

后端优雅退出的标准骨架（`http.Server`）：
1. `srv := &http.Server{Addr: ":8080", Handler: mux}`，用 goroutine 跑 `srv.ListenAndServe()`。
2. `ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM); defer stop()`，阻塞等 `<-ctx.Done()` 收到退出信号。
3. 收到信号后创建带超时预算的新 context（**注意 `signal.NotifyContext` 的根 ctx 已经取消了，不能再把它直接传给 `Shutdown` 当超时参数**！要重新用 `context.WithTimeout(context.Background(), 5*time.Second)`），调用 `srv.Shutdown(shutdownCtx)` 拒绝新连接并等待存量请求处理完。

下面两个完整可运行程序演示 context 超时取消传播（含防泄漏缓冲 1 channel）与 `Mutex`/`atomic` 并发计数对照（可加 `-race` 自测）。

```go
package main

import (
	"context"
	"errors"
	"fmt"
	"time"
)

// 模拟一个慢查询：用容量 1 的缓冲 channel 回传结果，即使上层超时先走也不会把 worker 卡死在发送上
func querySlowDB(ctx context.Context, delay time.Duration) (string, error) {
	resultCh := make(chan string, 1)
	go func() {
		select {
		case <-time.After(delay):
			resultCh <- "room info ok"
		case <-ctx.Done():
			// 发现上层已经取消，直接放弃慢操作退出 goroutine
		}
	}()

	select {
	case v := <-resultCh:
		return v, nil
	case <-ctx.Done():
		return "", ctx.Err()
	}
}

func handleJoinRequest(parent context.Context, dbDelay time.Duration) error {
	// 给整个处理流程设 50ms 预算，记得 defer cancel()
	ctx, cancel := context.WithTimeout(parent, 50*time.Millisecond)
	defer cancel()

	res, err := querySlowDB(ctx, dbDelay)
	if err != nil {
		// 包装并保留错误链，方便用 errors.Is 判断
		return fmt.Errorf("query room config: %w", err)
	}
	fmt.Println("join succeeded:", res)
	return nil
}

func main() {
	// 1) 查询耗时 10ms < 50ms 预算：成功
	err1 := handleJoinRequest(context.Background(), 10*time.Millisecond)
	fmt.Println("fast query err:", err1)

	// 2) 查询耗时 200ms > 50ms 预算：超时并拿到 context.DeadlineExceeded
	err2 := handleJoinRequest(context.Background(), 200*time.Millisecond)
	fmt.Println("slow query is deadline exceeded:", errors.Is(err2, context.DeadlineExceeded))

	// 3) 手动取消：主动 cancel 后 err 为 context.Canceled
	ctx, cancel := context.WithCancel(context.Background())
	cancel()
	fmt.Println("manual cancel err is canceled:", errors.Is(ctx.Err(), context.Canceled))
	time.Sleep(5 * time.Millisecond) // 给被取消的慢查询 goroutine 一点退出收尾时间
}
```

第二个示例对比加 `Mutex` 保护共享 map/计数器 vs `atomic.Int64` 独立计数器，输出完全确定（固定累加次数）：

```go
package main

import (
	"fmt"
	"sync"
	"sync/atomic"
)

type RoomState struct {
	mu        sync.Mutex
	peers     map[int]bool // 每个成员 ID 一条在线记录：必须加锁保护的共享 map
	joinCount int          // 累计加入人次，也可以由 mu 一起保护
}

func (s *RoomState) AddPeer(uid int) {
	s.mu.Lock()
	defer s.mu.Unlock() // 离开函数前一定解锁，即使以后中间加 return 也不会漏
	s.peers[uid] = true
	s.joinCount++
}

func (s *RoomState) Stats() (online int, total int) {
	s.mu.Lock()
	defer s.mu.Unlock()
	return len(s.peers), s.joinCount
}

func main() {
	st := &RoomState{peers: make(map[int]bool)}
	var atomicPackets atomic.Int64 // 不需要额外锁的简单原子计数

	var wg sync.WaitGroup
	for w := 0; w < 10; w++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			for i := 0; i < 100; i++ {
				st.AddPeer(i % 25) // 25 个不同成员反复进出计数，最终在线数固定是 25，总加入 1000
				atomicPackets.Add(1)
			}
		}()
	}
	wg.Wait()

	online, total := st.Stats()
	fmt.Printf("online=%d totalJoin=%d atomicPackets=%d\n", online, total, atomicPackets.Load())
}
```

## 自测题

1. `context.WithTimeout(parent, time.Second)` 返回的 `cancel` 函数为什么即使超时时间很短也必须 `defer cancel()`？长时间大量请求忘记写会发生什么？
2. 某 goroutine 调 `query(ctx)`，在 `case <-ctx.Done():` 里返回了，为什么里面启动的计算子 goroutine 有时还是会泄漏？怎么从 channel 设计上根治？
3. `sync.RWMutex` 在“每秒写一次、读几千次”的场景通常比 `sync.Mutex` 吞吐好；那“写一个字段时顺手删掉过期 key”的函数里已经拿了 `RLock()`，能不能直接在同一处调 `mu.Lock()` 升级成写锁？

> [!answer]- 参考答案
> 1. 提前 `cancel()` 能让子 context 从父 context 的子节点列表里立即摘除并释放定时器资源；如果只靠 1 秒自然超时或完全忘了调 cancel，在那些因提前完成而早已返回的请求里，这些 context 会一直挂在父节点树上存活到超时时刻（若用 `WithCancel` 不超时则永远挂着），造成上下文链和子节点内存累积泄漏。
> 2. 子 goroutine 算完后往一个**无缓冲 channel**（或已满 channel）回传结果；外层收到 `ctx.Done()` 提前返回后没人再接收，子 goroutine 就永远阻塞在 `workCh <- res`。根治方法：回传结果的 channel 用容量 ≥1 的缓冲（一次性任务容量 1 足够），让子 goroutine 发完就能离开；或在子 goroutine 发送时也监听 `<-ctx.Done()`。
> 3. 不能，会死锁。持有读锁时再申请写锁，写锁会等待其它所有读者（包括它自己持有的这把读锁）释放，自己等自己永远解不开。正确做法：释放 `RLock()` 后重新调 `Lock()`（注意加锁后要复查一次数据状态是否已变化，即 double-check），或这段逻辑一开始就用写锁 `Lock()`。

## 深入阅读与下一课

- context 与请求预算：[[10-课程/岗位与面试/面试八股文/04 Go 并发编程与服务端开发/Q04-04 context 与请求预算|Q04-04 context 与请求预算]]
- 锁与原子：[[10-课程/岗位与面试/面试八股文/04 Go 并发编程与服务端开发/Q04-05 锁与原子|Q04-05 锁与原子]]
- 竞态检测：[[10-课程/岗位与面试/面试八股文/04 Go 并发编程与服务端开发/Q04-09 竞态检测|Q04-09 竞态检测]]
- 服务优雅退出：[[10-课程/岗位与面试/面试八股文/04 Go 并发编程与服务端开发/Q04-08 服务优雅退出|Q04-08 服务优雅退出]]
- 工作池与背压：[[10-课程/岗位与面试/面试八股文/04 Go 并发编程与服务端开发/Q04-12 工作池与背压|Q04-12 工作池与背压]]

**阅读导航**：上一课：[[10-课程/工程基础/语言语法专题/Go 06 goroutine、channel 与 select|Go 06]] · 返回 [[00-知识地图/专题说明/Go 语法专题|Go 语法专题]] · 下一课：[[10-课程/工程基础/语言语法专题/Go 08 内存、GC 与运行时性能排查|Go 08 内存、GC 与运行时性能排查]]
