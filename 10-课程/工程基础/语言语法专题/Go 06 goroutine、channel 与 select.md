---
tags: [rtc/learning, rtc/tutorial, go]
type: learning-guide
status: growing
---

# Go 06 goroutine、channel 与 select

> [!tip] 本课场景
> 一个 SFU（多人会议转发服务器）的房间里有 20 位参会者，每个人的下行链路速度不一样。网络收包线程不能一个个等慢观众发完再发给下一位，而是给每个观众配一个独立的发送循环（goroutine），收包线程只负责把包往各自的队列（channel）里投递，快的人不积压、慢的人满了触发丢弃或背压策略。Go 的并发原语就是为此设计的。

## 1. goroutine 与 `sync.WaitGroup`

`go f(x)` 一行代码就能启动一个 goroutine——Go 运行时调度的轻量级执行单元（初始栈很小，几 KB 起，一个进程跑成千上万个很正常）。但 **`main()` 函数一旦 return，整个进程立即退出，所有还没跑完的 goroutine 都会被直接杀掉**，不管它们干没干完活。所以 `main` 必须等子任务完成才能退出，最标准的工具是 **`sync.WaitGroup`**：

```go
package main

import (
	"fmt"
	"sync"
)

func main() {
	var wg sync.WaitGroup
	for i := 0; i < 3; i++ {
		wg.Add(1) // 必须先 Add 再加计数（在启动 goroutine 之前调用）
		go func(id int) {
			defer wg.Done() // 函数结束时 Done 减 1（Done 是 Add(-1) 的快捷写法）
			fmt.Println("worker", id)
		}(i) // 把循环变量作为参数传进 goroutine，参数在启动时按值求值
	}
	wg.Wait() // 阻塞直到计数归零
	fmt.Println("all workers done")
}
```

- `wg.Add(1)` 要放在 `go` 语句**外面**、启动前执行，不要放进 goroutine 里写——否则主线程 `wg.Wait()` 可能在子 goroutine 还没跑到 `Add` 时就因为计数为 0 直接通过，白等了！
- 每个 goroutine 内部 `defer wg.Done()` 保证即使中途 panic（只要被 recover 或正常 defer 链执行）也会减计数，避免 `Wait()` 永久卡死。
- Go 1.25 起标准库新增了 `wg.Go(func() { ... })` 一行搞定 Add/启动/Done，本机 Go 1.26 可用；老版本写法 `Add` + `go func() { defer wg.Done() }()` 最通用，必须看懂。
- **循环变量捕获**：**Go 1.22 起** `for i := 0; i < 3; i++` 的 `i` 每轮是独立新变量，直接闭包捕获 `i` 不会串值；但如果代码要在 Go 1.21 及更早环境编译或复习面试题，把 `i` 作为参数传给 goroutine（如上例）在所有版本都绝对安全。

## 2. channel：用于通信和同步的管道

`ch := make(chan int)` 创建无缓冲通道，`make(chan int, 16)` 创建容量 16 的缓冲通道。常用规则如下：

| 操作 | 写法与行为 | 注意 |
| --- | --- | --- |
| 发送 | `ch <- v` | **无缓冲通道**发送方会阻塞，直到有接收方准备好接收；**缓冲通道**在队列没满时立即返回，满了才阻塞 |
| 接收 | `v := <-ch` 或 `v, ok := <-ch` | 通道为空时接收方阻塞（有缓冲时拿缓冲里的元素不阻塞） |
| 关闭 | `close(ch)` | **只能由发送方关闭，且只关一次**！重复 close 或向已关闭的 channel 发送值都会触发 **panic**；接收方从已关闭 channel 接收是合法的 |
| 从关闭通道读到什么 | `v, ok := <-ch` | 已经排空关闭通道里的剩余缓存数据后，再读会立即返回**该类型的零值**，且 `ok == false`；不带 `ok` 的话分不清是收到了一个 `0` 还是通道已关 |
| 用 `for range` 读完通道 | `for v := range ch { ... }` | 一直读到通道**被关闭且缓冲数据已取空**才自动退出循环；若发送方忘了 `close(ch)`，这里的 `range` 会**永远卡死**！ |
| 往 nil channel 发送/接收 | `var ch chan int` 对 `nil` channel 收发 | **永久阻塞**（goroutine 死锁/泄漏的常见元凶之一，select 里特殊场景可用来禁用某个分支） |

**谁来 close channel？**
- 由**生产者（发送方）在确认不会再发数据后关闭**；如果有多个生产者同时往一个 channel 发，谁单独 close 都可能让其他生产者踩到“向已关闭通道发送”而 panic。多个生产者时通常用一个 `sync.WaitGroup` 等全部生产者退出后，由一个专门的收尾 goroutine 统一 `close(ch)`（或者干脆**不关闭**某些一次性任务通道，因为无人引用的 goroutine 和 channel 终会被 GC 回收——只要没有 goroutine 卡在等待上）。下游消费者用 `for v := range ch` 或 `v, ok := <-ch` 检测关闭信号。

## 3. `select`：多路复用、超时与非阻塞收发

`select` 语法像多分支 switch，每个 `case` 是一次通道收发操作：

- 多个 `case` 同时就绪时，Go **随机挑一个**执行（不是按从上到下优先级）。
- **`default:`** 分支：没有任何 case 能立即就绪时**立刻执行 default 不阻塞**——这就是“非阻塞收发”（`select { case ch <- msg: default: /* 队列满了立即丢弃或返回 */ }`）。
- **超时控制**：用 `select { case v := <-ch: ...; case <-time.After(200 * time.Millisecond): ... }`，200 ms 还没收到数据就执行超时分支不再傻等。`time.After` 每次都会新建一个定时器，高频循环里用 `time.NewTimer` + `Reset` 更高效（第 8 课提 ticker/timer 回收细节）。

两个完整可运行示例，演示 `WaitGroup` 多生产者 + `range` 消费 channel、`select` 超时与非阻塞投递。

```go
package main

import (
	"fmt"
	"sync"
)

func main() {
	const producers = 3
	const perProducer = 4

	ch := make(chan string, 2) // 小缓冲通道，容量只有 2，靠阻塞协调多生产者
	var wg sync.WaitGroup

	wg.Add(producers)
	for p := 0; p < producers; p++ {
		// id 作为参数传入，任何 Go 版本都不会捕获错循环变量
		go func(id int) {
			defer wg.Done()
			for k := 0; k < perProducer; k++ {
				ch <- fmt.Sprintf("p%d-seq%d", id, k) // 缓冲满时发送方在此阻塞等待消费者
			}
		}(p)
	}

	// 关键模式：再开一个 goroutine 等所有生产者结束后 close(ch)，主线程 range 消费完自动退出
	go func() {
		wg.Wait()
		close(ch)
	}()

	received := 0
	for msg := range ch {
		received++
		_ = msg // 消息内容不逐个打印，保证输出干净稳定
	}
	// 收尾再验证读取已关闭已排空通道的 ok == false
	_, ok := <-ch
	fmt.Printf("received=%d expected=%d extra_ok=%v\n", received, producers*perProducer, ok)
}
```

第二个示例演示 `select` 非阻塞投递（模拟慢观众队列满丢弃策略）与超时等待：

```go
package main

import (
	"fmt"
	"time"
)

// 模拟向一个容量有限的慢观众队列投递：队列满时立即丢弃并返回 false，绝不拖慢全局
func tryEnqueue(ch chan int, pkt int) bool {
	select {
	case ch <- pkt:
		return true
	default:
		return false
	}
}

func main() {
	queue := make(chan int, 2)
	fmt.Println("enqueue 1:", tryEnqueue(queue, 1)) // 成功
	fmt.Println("enqueue 2:", tryEnqueue(queue, 2)) // 成功
	fmt.Println("enqueue 3 when full:", tryEnqueue(queue, 3)) // 队列满 -> false，不阻塞
	<-queue // 消费掉一个腾出位置
	fmt.Println("enqueue 3 after pop:", tryEnqueue(queue, 3)) // 腾出位置 -> 成功

	// select 超时控制：上游 50ms 后才发数据，但本函数只等 10ms
	slowSource := make(chan string, 1)
	go func() {
		time.Sleep(50 * time.Millisecond)
		slowSource <- "late packet"
	}()

	select {
	case data := <-slowSource:
		fmt.Println("got data:", data)
	case <-time.After(10 * time.Millisecond):
		fmt.Println("timeout after 10ms: give up waiting for this packet")
	}
}
```

## 常见坑速查

| 坑 | 后果 | 改法 |
| --- | --- | --- |
| `for v := range ch` 但生产者从不 `close(ch)` | 消费者永远卡在 `range` 上，goroutine 泄漏 | 生产者结束必须 close，或给消费者加 `select` + 退出信号/context |
| 向已 close 的 channel 再发一次数据 | 立即 panic 崩进程 | 明确“只有发送方关闭通道”，关闭后不再发送；必要时加退出标志位/锁保护 |
| 以为有缓冲通道容量够，多生产少消费就能无限堆 | 缓冲满了发送方照样全部阻塞；无界需求会耗尽内存 | 显式给缓冲上限，用非阻塞 `select/default` 或丢弃/降级策略应对慢消费者 |
| 主函数用 `time.Sleep` 假装等 goroutine 跑完 | Sleep 太短结果没出来就退出，Sleep 太长白白拖慢延迟 | 用 `sync.WaitGroup` 或 channel 精确同步，不用 Sleep 碰运气 |

## 自测题

1. 无缓冲 channel `ch := make(chan int)`，主线程依次写 `go func() { fmt.Println(<-ch) }()` 和 `ch <- 42`，能不能正常跑完退出？如果去掉 `go` 关键字（同一主线程内写 `fmt.Println(<-ch)` 下一行 `ch <- 42`）呢？
2. 往已经 `close` 的 channel 读数据会不会 panic？往已经 `close` 的 channel 写数据呢？
3. 5 个 goroutine 同时往一个 channel 发送数据，能不能让每个 goroutine 结束时都调一次 `close(ch)`？应该怎样正确地关闭？

> [!answer]- 参考答案
> 1. 能跑完。无缓冲 channel 的发送方 `ch <- 42` 会阻塞直到另一个 goroutine 执行 `<-ch` 接收，两边会合后各自继续。如果去掉 `go` 在同一个主 goroutine 里先执行 `<-ch`（或先执行 `ch <- 42`）会**永远自己等自己**，运行时检测到所有 goroutine 都在睡眠时直接抛出 `fatal error: all goroutines are asleep - deadlock!` 崩溃。
> 2. 读已 close 的 channel 不会 panic（先读出剩余缓存值，`ok` 为 true；排空后返回零值和 `ok=false`）。写已 close 的 channel **会 panic**。
> 3. 绝对不能每个都 close，重复 close 会 panic。正确做法是用一个 `sync.WaitGroup` 跟踪这 5 个生产者，再启动一个收尾 goroutine 执行 `wg.Wait()` 后统一 `close(ch)`。

## 深入阅读与下一课

- goroutine、WaitGroup 和退出：[[10-课程/岗位与面试/面试八股文/03 Go 语言基础、底层原理与运行时/Q03-11 调度与阻塞|Q03-11 调度与阻塞]] · [[10-课程/岗位与面试/面试八股文/04 Go 并发编程与服务端开发/Q04-01 goroutine、WaitGroup 和退出|Q04-01 goroutine、WaitGroup 和退出]]
- channel 与关闭：[[10-课程/岗位与面试/面试八股文/04 Go 并发编程与服务端开发/Q04-02 channel 与关闭|Q04-02 channel 与关闭]]
- `select`、超时和取消：[[10-课程/岗位与面试/面试八股文/04 Go 并发编程与服务端开发/Q04-03 select、超时和取消|Q04-03 select、超时和取消]]
- 通道的缓冲、等待和唤醒：[[10-课程/岗位与面试/面试八股文/04 Go 并发编程与服务端开发/Q04-04 context 与请求预算|Q04-04 context 与请求预算]]（下一课衔接 context 取消传播）

**阅读导航**：上一课：[[10-课程/工程基础/语言语法专题/Go 05 包、模块、泛型与单元测试|Go 05]] · 返回 [[00-知识地图/专题说明/Go 语法专题|Go 语法专题]] · 下一课：[[10-课程/工程基础/语言语法专题/Go 07 context、锁与并发安全|Go 07 context、锁与并发安全]]
