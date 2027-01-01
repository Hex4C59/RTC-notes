---
tags: [rtc/learning, rtc/tutorial, go]
type: learning-guide
status: growing
---

# Go 08 内存、GC 与运行时性能排查

> [!tip] 本课场景
> 信令服务跑了三天后内存从 80 MB 涨到 1.5 GB，重启一下又好使了——典型“内存没释放/对象被意外拽住”，不一定是 GC 坏了，而是你的代码还在引用本该丢弃的内存，或者 goroutine 阻塞泄漏拖着引用不放。要查这类问题，得先懂栈和堆怎么分配、逃逸分析是什么、GC 怎么回收，以及怎么用 benchmark 和 pprof 定位热点。

## 1. 栈分配与堆分配：逃逸分析

- **栈（stack）**：函数内部的局部变量如果生命周期不超过本次函数调用，编译器把它分配在 goroutine 自己的栈上，函数返回时指针一挪就回收了，**不需要 GC 参与，开销接近零**。
- **堆（heap）**：如果一个变量的地址被返回到函数外部、存进全局变量、被不确定何时执行的闭包捕获、或者通过接口动态装箱传递，编译器发现它活得可能比当前函数调用更久，就把它放到**堆**上——这叫**逃逸（escape）**。堆上的内存必须靠 GC 追踪回收，分配和回收都要付出 CPU 成本。
- 查看编译器的逃逸分析决策（不用装额外工具，自带参数）：

```powershell
go build -gcflags="-m" main.go
```

编译输出里会明确写出 `moved to heap: ...`（移到堆上）和 `does not escape`（不逃逸留在栈上）。注意：**值语义转接口 `any`** 经常导致小值逃逸（把 `int` 存进 `interface{}` 盒子要有一块能指内存）；切片/map 底层数据本来就在堆上。编译器还会做**内联（inlining）**：把小函数直接展开到调用处，有时原本看起来返回指针的短函数经内联后反而不逃逸了。

## 2. GC 与内存限制的基本概念

- Go 的垃圾回收器（GC）采用**并发三色标记 + 混合写屏障**：GC 开始后从根对象（goroutine 栈、全局变量等）出发，沿引用关系标记活着（可达）的对象，没标到的对象视为垃圾并回收。GC 和应用程序 goroutine **并发执行**，大部分时间不需要“全进程暂停（STW）”，只有标记开始和结束有极短暂的停顿。
- 判断“活不活”的标准是**可达性（reachability）**，而不是引用计数——循环引用在 Go 里只要从根节点出发走不到，GC 照样回收（所以 Go 不需要像 C++ `shared_ptr` 那样担心循环引用造成内存泄漏，但注意**循环引用本身不妨碍 GC**，妨碍 GC 的是外部持有入口）。
- **`GOGC`（垃圾回收触发目标比例）**：默认值为 `100`，含义是“当上次 GC 后存活的堆内存增长了 100%（即翻倍）时，触发下一次 GC”。调大 `GOGC`（如设为 200）会更少触发 GC、CPU 花在 GC 上的时间更少，但峰值内存更高；设成 `off` 则彻底关闭 GC（仅限特殊内存预算明确的批处理场景，服务端慎用）。
- **`GOMEMLIMIT`（Go 1.19 引入的运行时软内存上限）**：通过环境变量（如 `GOMEMLIMIT=512MiB`）或 `debug.SetMemoryLimit` 设置。当进程运行内存逼近这个软限制时，GC 会更积极地提前运行，防止因内存突然飙升触发 Linux OOM Killer 把进程直接杀掉。它是**软限制**：如果存活对象本身确实就超过这个数，运行时不能强行抹掉活对象，只会拼命 GC 甚至影响吞吐。
- 减少不必要内存分配的实用手法：`sync.Pool` 复用临时 `[]byte` 缓冲或高频短命对象（音视频转发里收发缓冲池常用）；切片/map 提前 `make` 预分配容量；避免把大量小对象频繁装箱成 `any`；热点路径少拼临时字符串。

## 3. GMP 调度模型与 4 类常见内存/goroutine 泄漏

Go 调度器常用 **GMP** 概括：
- **G（Goroutine）**：要执行的任务单元。
- **M（OS Thread，系统线程）**：真正在 CPU 上跑指令的内核线程，Go 一个进程可以有很多 M。
- **P（Processor，逻辑处理器，执行上下文）**：运行 Go 代码需要的调度资源，数量默认等于机器 CPU 核数（可用 `GOMAXPROCS` 调整）。M 必须绑定一个 P 才能执行 G。

当某个 G 在系统调用（如阻塞读 socket）上卡住时，Go 运行时能把 M 和 P 解绑（或创建新 M 来接管该 P），让 **P 去服务其它排队的 G**，不至于一颗 CPU 核被一个慢系统调用拖死。

内存和 goroutine 最常见的 4 种“越跑越涨”原因：
1. **goroutine 阻塞在无人收发的 channel 上**：如前面提到的无缓冲回传、或 `select` 漏写 `ctx.Done()` 退出分支。goroutine 不退出，栈上引用的所有变量都可达、GC 一个都收不掉！用 `runtime.NumGoroutine()` 或 pprof 的 goroutine profile 看是不是随请求数只增不减。
2. **HTTP 客户端忘了关闭 response body**：`http.Get` 返回的 `resp.Body` 必须 `defer resp.Body.Close()` 并读取完（或按库要求处理），否则底层 TCP 连接不能复用且资源一直占着。
3. **定时器泄漏**：循环或每次请求都 `time.NewTicker(d)` 却忘了 `defer ticker.Stop()`， ticker 内部引用未释放时一直触发。版本注意：Go 1.23 起改进了未引用 `Ticker` 和 `Timer` 的垃圾回收（未引用的 timer/ticker 在到期或永不触发时可被 GC 回收），**但显式 `defer t.Stop()` 依然是好习惯**，因为循环内变量若仍被栈引用就没脱离可达链。同理 `time.After` 在超时前 channel 和 timer 仍然存活，高频大超时循环慎用。
4. **切片截断拽住超大底层数组**：从 100 MB 大切片 `s` 里取 `sub := s[10:20]` 保存到缓存里，虽然 `len(sub)` 只有 10，但它指向 `s` 的底层数组，整个 100 MB 都不能被 GC 回收！只要 `sub` 生命周期长，就用 `slices.Clone(sub)`（或 `append([]byte(nil), sub...)`）拷一份独立小内存，让大数组其余部分能被回收。

**pprof 定位内存与 CPU 热点**：用 `net/http/pprof`（在运维端口注册路由）或压测程序导出 profile。heap profile 里两个最常看的指标别混：
- `alloc_space`：程序**历史上一共分配过**多少内存（包含早已回收的），适合找“分配速率太高、GC 压力大”的源头。
- `inuse_space`：当前采样时刻**仍在使用中、尚未回收**的内存，适合查“内存一直涨、不释放”的驻留点。

下面第一个完整程序演示“截断切片克隆脱离大数组”、用同步确保 worker 退出后 `NumGoroutine` 回落（输出不依赖 GC 概率，稳定可测）。

```go
package main

import (
	"fmt"
	"runtime"
	"slices"
	"sync"
	"time"
)

func holdBigBackingSlice() []byte {
	big := make([]byte, 10*1024*1024) // 模拟 10MB 大缓冲
	big[10] = 42
	// 反面写法：sub := big[10:20] 会拽住整块 10MB 数组
	// 正面做法：slices.Clone 复制出独立的小切片，函数返回后 big 立刻不可达可被 GC 回收
	small := slices.Clone(big[10:20])
	fmt.Printf("small len=%d cap=%d\n", len(small), cap(small))
	return small
}

func main() {
	_ = holdBigBackingSlice()
	runtime.GC() // 主动触发一次 GC（示例演示用，正常业务不要手动乱调 GC）
	fmt.Println("inuse big backing array after clone: only small slice returned")

	// 观察 goroutine 数：用 wg 等待所有 worker 明确退出
	before := runtime.NumGoroutine()
	var wg sync.WaitGroup
	const workers = 5
	wg.Add(workers)
	for i := 0; i < workers; i++ {
		go func() {
			defer wg.Done()
			time.Sleep(10 * time.Millisecond) // 模拟短暂任务
		}()
	}
	during := runtime.NumGoroutine() // worker 全在运行时启动，数量至少比 before 多 workers（主 goroutine 还没 Sleep）
	wg.Wait()
	after := runtime.NumGoroutine()

	fmt.Printf("goroutines before=%d during>=before+workers:%v after=%d\n",
		before, during >= before+workers, after)
}
```

第二个代码块是基准测试文件（首行标文件名），对比 `strings.Builder` 预分配/普通拼接分配差异，运行 `go test -bench=. -benchmem`：

```go
// file: alloc_bench_test.go
package bench

import (
	"strings"
	"testing"
)

func joinWithPlus(parts []string) string {
	s := ""
	for _, p := range parts {
		s += p
	}
	return s
}

func joinWithBuilder(parts []string) string {
	var b strings.Builder
	// 提前按总字节长度 Grow 预分配，避免 Builder 扩容分配
	total := 0
	for _, p := range parts {
		total += len(p)
	}
	b.Grow(total)
	for _, p := range parts {
		b.WriteString(p)
	}
	return b.String()
}

var benchmarkParts = []string{"opus", "h264", "rtp", "rtcp", "ice", "dtls", "srts", "av1"}

func BenchmarkJoinPlus(b *testing.B) {
	b.ReportAllocs() // 报告每次迭代平均分配几次堆内存、分配多少字节
	for i := 0; i < b.N; i++ {
		_ = joinWithPlus(benchmarkParts)
	}
}

func BenchmarkJoinBuilder(b *testing.B) {
	b.ReportAllocs()
	for i := 0; i < b.N; i++ {
		_ = joinWithBuilder(benchmarkParts)
	}
}
```

把上面测试块存为 `alloc_bench_test.go`（`package` 名改成与你所在目录其它源码一致；若独立放在空目录保持 `package bench` 也可）执行：
`go test -bench=. -benchmem` 就会看到 `BenchmarkJoinPlus` 分配次数明显多于预分配 Grow 后的 `BenchmarkJoinBuilder`。在本课编写验证用的机器（Go 1.26、`-benchtime=10x`）上实测两组结果约为：

```text
BenchmarkJoinPlus-16        152 B/op   7 allocs/op   （每次 `+=` 都新建字符串并分配一次）
BenchmarkJoinBuilder-16      32 B/op   1 allocs/op   （Grow 一次预分配整段，8 段共 32 字节）
```

你的机器绝对耗时数字会随 CPU 不同而变化，但“7 次分配降到 1 次分配”是稳定的结构性差异——**这就是用数据而不是凭感觉判断性能差异的证据链**。

## 自测题

1. `sub := bigBuf[100:200]` 之后只把 `sub` 存进全局 map，原始的 `bigBuf` 10 MB 局部切片变量已经出作用域了，这 10 MB 为什么一直没被 GC 回收？怎么写避免？
2. `alloc_space` 高和 `inuse_space` 高分别说明什么问题？如果 `alloc_space` 很高但 `inuse_space` 平稳，主要优化方向是什么？
3. 已知一段解析逻辑每次调用大约会分配 50 次小对象到堆上，写出一条能找到“具体是哪几行代码分配最多”的工具命令或方法。

> [!answer]- 参考答案
> 1. Go GC 按可达性回收底层数组，不按切片 `len` 计算保留多少内存。`sub` 内部指针指向那块 10 MB 底层数组的偏移处，GC 扫描到 `sub` 就会标记整块底层对象存活。改用 `slices.Clone(bigBuf[100:200])` 或 `append([]byte(nil), bigBuf[100:200]...)` 复制出独立内存再存进 map 即可让原大数组失去引用。
> 2. `alloc_space` 高说明分配频繁（对象存活周期短，分完很快又变成垃圾），主要压力是给 GC 制造频繁扫描回收工作；`inuse_space` 高说明有很多分配出来的对象**还活着被人引用着**，重点查谁持有引用（泄漏或缓存无上限）。若 `alloc_space` 高而 `inuse_space` 平稳，说明没有明显泄漏、但分配太频繁，优化方向是减少分配次数（`sync.Pool` 复用缓冲、预分配 slice 容量、少拼接字符串、避免不必要装箱 `any`）。
> 3. 在测试或运行服务里采集堆 profile：测试里可加一行 `b.ReportAllocs()` 配合 `go test -bench=. -benchmem -memprofile=mem.out` 生成 profile，再用 `go tool pprof -alloc_space mem.out`（或 `-inuse_space`）交互查看按函数/代码行聚合的内存分配点；线上服务可开启 `net/http/pprof` 通过 `/debug/pprof/heap` 拉取后用 `go tool pprof -http=:8080 http://127.0.0.1:6060/debug/pprof/heap` 看火焰图。若要直接看栈/堆逃逸原因，编译时加 `-gcflags="-m"` 看哪行报了 `moved to heap`。

## 深入阅读与下一课

- 逃逸分析：[[10-课程/岗位与面试/面试八股文/03 Go 语言基础、底层原理与运行时/Q03-09 逃逸分析|Q03-09 逃逸分析]]
- GC、可达性和内存限制：[[10-课程/岗位与面试/面试八股文/03 Go 语言基础、底层原理与运行时/Q03-10 GC、可达性和内存限制|Q03-10 GC、可达性和内存限制]]
- 调度与阻塞（GMP 细节）：[[10-课程/岗位与面试/面试八股文/03 Go 语言基础、底层原理与运行时/Q03-11 调度与阻塞|Q03-11 调度与阻塞]]
- 并发标记与写屏障：[[10-课程/岗位与面试/面试八股文/03 Go 语言基础、底层原理与运行时/Q03-16 并发标记与写屏障|Q03-16 并发标记与写屏障]]
- `pprof` 与基准测试：[[10-课程/岗位与面试/面试八股文/04 Go 并发编程与服务端开发/Q04-10 pprof 与基准|Q04-10 pprof 与基准]]
- 流水线和泄漏：[[10-课程/岗位与面试/面试八股文/04 Go 并发编程与服务端开发/Q04-06 流水线和泄漏|Q04-06 流水线和泄漏]]

**阅读导航**：上一课：[[10-课程/工程基础/语言语法专题/Go 07 context、锁与并发安全|Go 07]] · 返回 [[00-知识地图/专题说明/Go 语法专题|Go 语法专题]] · 继续工程方向：[[10-课程/工程基础/Go直播后台学习入口|Go 直播后台学习入口]] · [[00-知识地图/学习路线/Go 直播业务后台与云服务|Go 直播业务后台与云服务]]
