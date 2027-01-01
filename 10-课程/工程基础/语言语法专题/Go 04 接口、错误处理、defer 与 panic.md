---
tags: [rtc/learning, rtc/tutorial, go]
type: learning-guide
status: growing
---

# Go 04 接口、错误处理、defer 与 panic

> [!tip] 本课场景
> 网关要从两种地方读配置：本地文件或远端 HTTP 接口。调用方不想关心具体来源，只想统一调 `Read(p []byte)`。同时网络读写随时会超时、连接中断，返回的错误要带着上下文一层层往上抛，函数退出前无论成功失败都必须把打开的文件句柄或锁释放掉。这就是 Go 的**接口**、**`error` 错误处理**和 **`defer`** 三件套。

## 1. 接口：隐式实现，面向小接口

Go 的接口实现**不需要写 `implements` 关键字**：只要一个类型（含其指针类型）拥有接口声明的全部方法，它就自动实现了该接口。

- **定义小接口**：Go 惯例推崇 1～3 个方法的小接口（标准库最经典的就是 `io.Reader` 只有一个 `Read(p []byte) (n int, err error)` 和 `io.Writer` 的 `Write`），而且常由**消费方（使用接口的包）定义自己需要什么接口**，而不是由实现方提前定义一个大而全的接口。
- **`any`（即 `interface{}` 的别名，Go 1.18+）**：能接受任何类型的值。
- **类型断言**：`v, ok := x.(string)` 判断接口 `x` 里装的具体类型是不是 `string`；如果 `x` 里是别的类型，`ok` 为 false（不带 `ok` 的单返回值写法 `x.(string)` 类型不对会 panic）。
- **类型开关（type switch）**：对 `any` 分支判断具体类型最干净的写法：

```go
package main

import "fmt"

func describe(x any) {
	switch v := x.(type) {
	case string:
		fmt.Println("字符串长度:", len(v))
	case int:
		fmt.Println("整数:", v)
	default:
		fmt.Printf("其他类型 %T 值 %v\n", v, v)
	}
}

func main() {
	describe("rtp")
	describe(1200)
	describe(true)
}
```

**Typed nil（带类型的 nil）大坑**：一个接口类型的值内部包含两部分——“具体类型信息（type）”和“具体值（value）”。只有当**两者都为 nil** 时，接口本身才 `== nil`。如果把一个 `*Room = nil` 的空指针赋值给一个 `io.Reader` 或自定义接口变量，`type` 是 `*Room`（非 nil）、`value` 是 `nil`，于是 **`if r == nil` 判断结果为 false（接口不为 nil）**，接着调方法可能在方法内部对 nil 指针字段解引用而 panic！

典型触发场景：函数声明返回接口类型，失败分支写了 `var r *MyReader = nil; return r, err`——调用方收到 `r != nil` 以为成功了！**避免办法**：函数失败时显式 `return nil, err`（直接返回裸 nil 接口），不要返回装着 nil 具体指针的接口。

## 2. 错误处理：`error`、`%w` 包装与 `errors.Is/As`

Go 把错误当成普通的值，用 `error` 接口返回（`error` 本质就是一个要求 `Error() string` 方法的接口），不走 try/catch 异常栈展开。

| 场景 | 写法 | 说明 |
| --- | --- | --- |
| 造一个新错误 | `errors.New("room not found")` 或 `fmt.Errorf("room %d: invalid state", id)` | 加上上下文信息方便排查 |
| **包装并保留原始错误原因** | `fmt.Errorf("open config: %w", err)` | `%w` 会把原错误装进新错误里形成一条链；用 `%v` 只是拼成字符串，原错误链断了 |
| 判断错误链里有没有某个特定错误 | `errors.Is(err, os.ErrNotExist)` / 自定义哨兵错误 `var ErrClosed = errors.New("closed")` 配 `errors.Is(err, ErrClosed)` | 比 `strings.Contains(err.Error(), "...")` 可靠得多 |
| 判断错误链里有没有某类具体类型错误 | `var ne net.Error; if errors.As(err, &ne) { ... }` | 取出具体类型的错误对象读它的字段（比如超时 `ne.Timeout()`） |

处理错误的基本节奏是：**函数返回 `err` 非 nil 就立刻处理或包装往上返回，绝不忽略 `err` 继续往下用结果**（`if err != nil { return fmt.Errorf("decode frame %d: %w", seq, err) }`）。自定义错误类型可以让 `type MyErr struct { Code int }` 实现 `func (e *MyErr) Error() string { ... }`，再用 `errors.As` 匹配。

## 3. `defer`、`panic` 与 `recover`

**`defer`** 把一条函数调用推迟到**当前所在函数返回前**执行：
- **后进先出（LIFO）**：连续写多个 `defer`，后注册的先执行（适合成对解锁/关文件：先 defer `Unlock` 后 defer 关内层资源按顺序释放）。
- **参数在注册 `defer` 那一刻立即求值**，不是等到执行时才算。例如 `i := 1; defer fmt.Println(i); i = 2` 打印的是 `1`；如果要在执行时读最新值，用闭包包一层 `defer func() { fmt.Println(i) }()` 打印 `2`。
- **循环里别乱堆 `defer`**：在 `for` 循环体里 `defer rows.Close()`，这些 Close **不会每轮结束就执行**，而是全部攒到整个外层函数返回时才执行——循环开 1 万个文件句柄会直接撑爆句柄上限！循环里用完应当显式关闭或包一个内层匿名函数让 defer 每轮及时执行。
- 常见用途：释放互斥锁（`mu.Lock(); defer mu.Unlock()`）、关闭文件或 HTTP response body、结束计时日志。

**`panic` / `recover`**：
- `panic(...)` 触发运行时崩溃：从当前 goroutine 调用栈向上逐层退出函数，途中执行各层已注册的 `defer`，若没有任何一层拦截，整个进程崩溃退出并打印调用栈。
- `recover()` **只在 `defer` 函数内部直接调用时才有效**，能拦截 panic 让当前函数恢复执行并返回；在普通代码或另一个 goroutine 里调 `recover` 是无效的。
- 工程铁律：**普通业务错误（参数不合法、房间不存在、网络超时）一律返回 `error`，不要拿 panic 当异常控制流**；`panic` 只留给程序自身逻辑不可能继续的编程错误（如启动时核心配置缺失）。`recover` 通常用在服务器每个请求 goroutine 的最外层兜底，防止某一个连接处理代码 panic 把整个网关进程搞崩；**注意子 goroutine 里发生的 panic，外层 goroutine 的 recover 是接不住的**，必须谁开 goroutine 谁在自己的 goroutine 内部 defer 里 recover。

下面两个完整程序演示接口与 typed nil 陷阱、错误包装 `%w` + `errors.Is/As`、defer LIFO 与 recover。

```go
package main

import (
	"fmt"
	"strings"
)

type Codec interface {
	Name() string
}

type OpusCodec struct{}

func (OpusCodec) Name() string { return "opus" }

type H264Codec struct {
	profile string
}

// 指针接收者实现接口
func (h *H264Codec) Name() string {
	// 如果 h 是 nil 指针，这里若直接访问 h.profile 会 panic；先做判空保护演示
	if h == nil {
		return "h264(nil)"
	}
	return "h264:" + h.profile
}

// 错误示范：返回装着 (*H264Codec)(nil) 的接口
func badFactory() Codec {
	var p *H264Codec = nil
	return p // 接口的 type 字段非空，所以返回值 != nil
}

// 正确示范：没有对象就返回字面 nil
func goodFactory() Codec {
	return nil
}

func main() {
	bad := badFactory()
	fmt.Println("badFactory() == nil ?", bad == nil)
	if bad != nil {
		fmt.Println("but Name() says:", bad.Name())
	}

	good := goodFactory()
	fmt.Println("goodFactory() == nil ?", good == nil)

	// 类型断言与 type switch（Name 是指针接收者，所以赋给接口时必须用指针 &H264Codec{...}）
	var c Codec = &H264Codec{profile: "high"}
	if hc, ok := c.(*H264Codec); ok {
		fmt.Println("asserted *H264Codec profile =", hc.profile)
	}
	switch v := any(123).(type) {
	case string:
		fmt.Println("string:", strings.ToUpper(v))
	case int:
		fmt.Println("int value:", v*2)
	}
}
```

第二个程序演示错误链 `errors.Is`、`defer` LIFO/参数立即求值、`panic/recover` 边界：

```go
package main

import (
	"errors"
	"fmt"
)

var ErrTimeout = errors.New("io timeout")

func readPacket() error {
	// 用 %w 包装原始 ErrTimeout，保留可判断的错误链
	return fmt.Errorf("read udp socket: %w", ErrTimeout)
}

func cleanupDemo() {
	i := 1
	defer fmt.Println("defer arg evaluated at registration, i =", i) // 打印 1（参数立即求值）
	defer func() { fmt.Println("defer closure reads latest i =", i) }() // 打印 2（闭包延迟读取）
	i = 2
	// LIFO 顺序：先执行上面注册的匿名闭包打印 2，再执行下面的打印 1
}

func safeDivide(a, b int) (result int, err error) {
	// 命名返回值 + defer 修改 result，recover 接住了 panic 后能让函数带着错误值正常返回
	defer func() {
		if r := recover(); r != nil {
			result = 0
			err = fmt.Errorf("recovered panic: %v", r)
		}
	}()
	if b == 0 {
		panic("divide by zero")
	}
	return a / b, nil
}

func main() {
	cleanupDemo()

	err := readPacket()
	fmt.Println("errors.Is(err, ErrTimeout):", errors.Is(err, ErrTimeout))
	fmt.Println("plain string match cannot be trusted, error text:", err)

	r1, err1 := safeDivide(10, 2)
	fmt.Printf("10/2 = %d err=%v\n", r1, err1)
	r2, err2 := safeDivide(10, 0)
	fmt.Printf("10/0 recovered -> result=%d err=%v\n", r2, err2)
}
```

## 自测题

1. `func getReader() io.Reader` 函数里声明了 `var p *MyPipe = nil; return p`，调用方写 `if r := getReader(); r == nil { ... }` 会进入 `if` 分支吗？为什么？
2. `defer fmt.Printf("%d", x)` 和 `defer func() { fmt.Printf("%d", x) }()` 在循环 `for x = 0; x < 3; x++` 里（且函数结束时 x 为 3）分别打印什么？
3. 一个 goroutine 里启动了另一个子 goroutine，子 goroutine 里 `panic("boom")`，父 goroutine 最外层写的 `defer recover()` 能阻止进程崩溃吗？

> [!answer]- 参考答案
> 1. 不会进入。因为 `p` 虽然值是 nil 指针，但它被装进 `io.Reader` 接口后，接口内部的“具体类型”字段记录为 `*MyPipe`（非空），只有类型和值都为 nil 接口才等于 nil。
> 2. 第一行 `defer fmt.Printf("%d", x)` 在每次循环**注册 defer 的当下**就把当时的 `x`（0、1、2）拷贝进 defer 参数，函数退出时按 LIFO 打印 `210`（或按三个顺序 LIFO 是 2,1,0 连写为 `210`）。第二行闭包在函数退出时读最新的 `x`（循环结束 `x == 3`），执行三次都打印 3，输出 `333`。
> 3. 不能。`recover` 只能捕获**同一个 goroutine 调用栈**上的 panic。子 goroutine 无人 recover 的 panic 会直接让整个 Go 进程崩溃退出。所以必须在子 goroutine 自己的函数开头写 `defer func() { recover() }()`。

## 深入阅读与下一课

- 接口和带类型的 nil：[[10-课程/岗位与面试/面试八股文/03 Go 语言基础、底层原理与运行时/Q03-05 接口和带类型的 nil|Q03-05 接口和带类型的 nil]]
- 错误包装与判断：[[10-课程/岗位与面试/面试八股文/03 Go 语言基础、底层原理与运行时/Q03-06 错误包装与判断|Q03-06 错误包装与判断]]
- `defer` 求值和执行顺序：[[10-课程/岗位与面试/面试八股文/03 Go 语言基础、底层原理与运行时/Q03-07 defer 求值和执行顺序|Q03-07 defer 求值和执行顺序]]
- panic 与 recover：[[10-课程/岗位与面试/面试八股文/03 Go 语言基础、底层原理与运行时/Q03-08 panic 与 recover|Q03-08 panic 与 recover]]

**阅读导航**：上一课：[[10-课程/工程基础/语言语法专题/Go 03 字符串、结构体与方法|Go 03]] · 返回 [[00-知识地图/专题说明/Go 语法专题|Go 语法专题]] · 下一课：[[10-课程/工程基础/语言语法专题/Go 05 包、模块、泛型与单元测试|Go 05 包、模块、泛型与单元测试]]
