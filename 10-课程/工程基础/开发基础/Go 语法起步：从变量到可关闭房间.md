---
tags: [rtc/learning, rtc/tutorial, rtc/go]
type: learning-guide
status: growing
---

# Go 语法起步，从变量到可关闭房间

这页面向第一次写 Go 的读者。每一节都围绕信令服务或直播房间中的一个小任务展开。代码使用标准库和 Go 1.22 或更高版本。

## 开始前的准备

先完成 [[第一次运行程序]] 和 [[准备编程工具]]。在知识库根目录确认：

```powershell
go version
```

Windows、Linux 和 WSL 都可以在一个新目录里保存下面的文件。保存为 `syntax.go`，运行：

```text
go run syntax.go
```

## 第一步，变量和输出

RTC 房间要记录已经进入的成员数量。

```go
package main

import "fmt"

func main() {
	capacity := 2
	used := 1
	free := capacity - used
	fmt.Println("free", free)
}
```

- `package main` 表示这是可以运行的程序。
- `import "fmt"` 引入标准库里的格式化输出工具。
- `func main()` 是程序的入口。
- `:=` 创建变量并根据右侧值推断类型。
- `fmt.Println` 把值写到终端并换行。

把 `used := 1` 改成 `used := 2`，重新运行。输出应变成 `free 0`。

如果变量后面还要被赋值，可以先创建再修改：

```go
used := 1
used = used + 1
```

`=` 是赋值。`:=` 只能在至少有一个新变量的语句中使用。把已经存在的变量再次写成 `used := 2` 会得到编译错误。

## 第二步，函数和多个返回值

服务端要区分“确实没有空位”和“输入数据本身错误”。

```go
func freeSlots(capacity int, used int) (int, bool) {
	if capacity < 0 || used < 0 || used > capacity {
		return 0, false
	}
	return capacity - used, true
}
```

`func` 定义函数。括号里是输入参数，后面的括号是返回值类型。这个函数返回剩余数量和是否可信两个结果。

调用时接收两个结果：

```go
free, ok := freeSlots(2, 1)
if !ok {
	fmt.Println("invalid input")
	return
}
fmt.Println("free", free)
```

`!ok` 表示 `ok` 为假。`return` 结束当前函数。Go 常用显式返回错误或状态的方式，调用方必须处理它，不应假设每次调用都成功。

## 第三步，切片和循环

房间要依次检查多个成员。`[]int` 表示一组整数的切片。

```go
members := []int{101, 102, 104}
for index, id := range members {
	fmt.Println("index", index, "member", id)
}
```

`range` 每轮提供位置和元素值。若不需要位置，用 `_` 丢弃它：

```go
for _, id := range members {
	fmt.Println(id)
}
```

`append` 把元素追加到切片：

```go
members = append(members, 105)
```

切片可能和其他变量共享底层数组。把切片交给异步任务时，要说明任务何时读取，必要时复制数据，避免发送方修改后接收方看到另一份内容。

## 第四步，结构体和 map

房间成员不只有编号，还可能有名字和是否打开麦克风。

```go
type Member struct {
	ID       int
	Name     string
	MicOn    bool
}

func main() {
	members := map[int]Member{}
	members[101] = Member{ID: 101, Name: "A", MicOn: true}
	member, ok := members[101]
	if ok {
		fmt.Println(member.Name, member.MicOn)
	}
}
```

`type Member struct` 定义一种数据形状。`map[int]Member` 用整数编号找到一个成员。读取 map 可能找不到键，所以常同时接收值和 `ok`。这和“读取失败”必须被区分的房间业务直接相关。

## 第五步，goroutine 和 channel

信令服务可能把工作交给另一条执行路径。`goroutine` 是 Go 运行时管理的一条轻量执行路径，`channel` 用来传递值。

```go
package main

import "fmt"

func main() {
	result := make(chan string, 1)
	go func() {
		result <- "offer saved"
	}()
	message := <-result
	fmt.Println(message)
}
```

`make(chan string, 1)` 创建一个能保存一个字符串的通道。`go func() {}` 启动后台函数。`result <-` 发送值，`<-result` 接收值。主函数接收前，后台函数的结果没有被取走。

通道不是自动的业务确认。发送成功只说明值进入了通道，不能单独证明数据库已经提交或浏览器已经收到。业务需要确认时，要设计消息编号、处理结果和超时。

## 第六步，取消和关闭

房间停止时，正在等待的任务需要收到停止信号。使用 `context` 可以把取消向下传递。

```go
package main

import (
	"context"
	"fmt"
	"time"
)

func waitRoom(ctx context.Context) error {
	select {
	case <-time.After(100 * time.Millisecond):
		return nil
	case <-ctx.Done():
		return ctx.Err()
	}
}

func main() {
	ctx, cancel := context.WithCancel(context.Background())
	defer cancel()
	cancel()
	fmt.Println(waitRoom(ctx))
}
```

`context.WithCancel` 返回一个带取消能力的上下文和取消函数。`defer cancel()` 保证函数结束时释放关联资源。`select` 等待多个通道事件。这里主动调用 `cancel()`，所以输出通常是 `context canceled`。

真实服务还要关闭 HTTP 监听器、停止接收新请求、等待已登记任务结束，并记录仍未完成的任务。只让主函数返回，不能证明后台工作已经有序停止。

## 第七步，一个最小的可关闭房间

下面的代码把成员表和关闭状态放在同一个对象里。它没有网络，只练习状态和锁。

```go
package main

import (
	"fmt"
	"sync"
)

type Room struct {
	mu     sync.Mutex
	closed bool
	members map[int]struct{}
}

func NewRoom() *Room {
	return &Room{members: make(map[int]struct{})}
}

func (r *Room) Join(id int) error {
	r.mu.Lock()
	defer r.mu.Unlock()
	if r.closed {
		return fmt.Errorf("room is closed")
	}
	r.members[id] = struct{}{}
	return nil
}

func (r *Room) Close() {
	r.mu.Lock()
	r.closed = true
	r.mu.Unlock()
}

func main() {
	room := NewRoom()
	fmt.Println(room.Join(101))
	room.Close()
	fmt.Println(room.Join(102))
}
```

`sync.Mutex` 保护 `closed` 和 `members`。方法接收者 `r *Room` 表示方法操作一个 Room 对象。`defer r.mu.Unlock()` 确保函数离开时释放锁，即使中途返回错误。`struct{}` 是不占用成员数据的空值，适合只关心“编号是否存在”的集合。

这段代码还没有限制人数、处理重复加入、保存请求编号或落数据库。可以继续做 [[两个人同时抢最后一个麦位]]、[[让下麦请求得到可以核对的答复]] 和 [[提交以后消息还没发出去怎么办]]。

## 编译、测试和排错

| 现象 | 先查什么 |
| --- | --- |
| `go` 找不到 | 运行 `go version`，回 [[准备编程工具]] |
| `undefined` | 检查变量是否在当前函数范围内，以及名字大小写 |
| `declared and not used` | Go 不允许留下未使用的局部变量，删除它或真正使用它 |
| `assignment mismatch` | 检查函数返回值数量是否和左侧变量数量一致 |
| 程序提前结束 | 检查主函数是否在后台任务完成前返回 |
| 数据竞争 | 用 `go test -race ./...` 复查共享变量，补锁或改用通道 |

## 练习

1. 给 `Room` 增加容量，超过容量时返回 `room is full`。
2. 重复调用 `Join(101)` 时只保留一个成员，并返回一个可以区分重复的结果。
3. 增加 `Leave` 方法。关闭房间后，加入和离开都要返回明确错误。
4. 写一个带请求编号的 `Join`，同一编号重复提交时返回第一次结果，不要再次增加成员数量。

参考答案的重点是状态变化只有一个清晰的入口，错误能返回给调用方，关闭不会留下继续修改房间的路径。看到 `go test` 通过，还要再解释一次并发交错和关闭顺序。

## 学完这页后回到 RTC

你应当能够读懂房间服务、信令处理、取消和并发状态的基础 Go 代码。下一步按 [[Go直播后台学习入口]] 学习 HTTP、数据库、缓存、消息可靠性和高并发，再把服务端状态和 WebRTC 信令连接起来。
