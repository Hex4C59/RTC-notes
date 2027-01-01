---
tags: [rtc/learning, rtc/tutorial, go]
type: learning-guide
status: growing
---

# Go 02 数组、切片与 map 的底层共享

> [!tip] 本课场景
> 信令服务器要维护一个房间里的成员列表、每条连接最近 100 个心跳时间的滑动窗口，以及一张“房间 ID → 成员数”的表。Go 里这三样东西分别是**切片 `slice`** 和 **`map`**。它们用起来简单，但切片和 map 都是“描述底层数据的句柄”：两个变量可能指向同一块底层内存，改了一个另一个也跟着变，或者 `append` 之后一个改了一个没改。这是 Go 新手最容易踩的坑，没有之一。

## 1. 数组 vs 切片：值拷贝和引用句柄

- **数组 `[N]T`**（如 `[3]int`）长度是类型的一部分：`[3]int` 和 `[4]int` 是完全不同的类型。Go 的数组是**值类型**：赋值或传给函数时，会把整个数组的元素**原样复制一份**，改副本不影响原数组。日常开发直接用数组的场景较少，主要用它的“句柄”——切片。
- **切片 `[]T`** 内部是一个三元组结构（指针 `ptr` 指向底层数组的某个位置 + 长度 `len` + 容量 `cap`）。赋值 `s2 := s1` 只复制这三元组（24 字节左右），**`s1` 和 `s2` 仍然共享同一个底层数组**！
- 截取切片 `b := s[a:b]` 得到的切片区间是左闭右开 `[a, b)`，长度是 `b-a`；`b[0]` 对应的是 `s[a]`。如果直接改 `b[0] = 99`，`s[a]` 也会变成 99。

**`append` 什么时候共享、什么时候分叉（核心考点）**：
- 向 `s` 追加元素时，若 `len(s) < cap(s)`，底层数组**还有剩余容量**，`append` 直接把新值写到那块共享内存的下一格，返回的切片长度加 1。此时如果别的切片也指着这块底层内存同一区域，原数据可能被覆盖。
- 若容量不够（`len(s) == cap(s)`），`append` 会申请一块更大的新底层数组、把旧元素拷过去再追加，返回**指向新数组**的切片。此时旧切片和新切片彻底**分叉**，各自独立。
- 所以**永远写 `s = append(s, x)` 接住返回值**，不要写裸 `append(s, x)`（编译器甚至会报未使用返回值错误）。只共享不越界、或想完全独立的子切片，可以用三点截取 `s[a:b:c]`：它把新切片的容量上限强制限制为 `c - a`，之后对子切片 `append` 一旦超过 `c-a` 就会去申请新底层数组，不会覆盖原切片后面 `s[b:c]` 的元素。

`copy(dst, src)` 会真正按两者较小长度逐元素复制数据，返回复制的元素个数——想要互不干扰的快照副本，就用 `make` + `copy`（或直接 `slices.Clone(s)`，Go 1.21+ 标准库 `slices`）。

## 2. 创建、遍历与 nil 切片

- `var s []int`：声明的切片是 `nil`（指针为 nil，长度为 0，容量为 0）。**`nil` 切片可以直接 `append`、可以直接 `range`、可以直接 `len(s)`**，和空切片 `[]int{}` 在 `len` 和 `append` 上几乎一样；`slices.Equal(nil, []int{})` 也是 true。只有在 `encoding/json` 序列化时 nil 切片会变成 `null`、空切片变成 `[]`（做接口返回 JSON 时要注意这个差别！）。
- `make([]int, len, cap)`：分配好底层数组并清零。已知大约会收多少个包时写 `make([]Packet, 0, 64)` 预分配容量，减少扩容次数。
- `for i, v := range s`：`i` 是下标，`v` 是元素值的**拷贝**！如果元素是结构体，循环里改 `v.Field` 不会改到切片里的元素；要改原元素写 `s[i].Field = ...` 或用 `for i := range s { s[i]... }`。

## 3. `map[K]V`：引用语义、双返回值与并发限制

`map` 也是引用型句柄：`m2 := m1` 之后 `m1` 和 `m2` 指的是同一张表，改 `m2[k]` 会改到 `m1`。

| 操作 | 写法 | 注意 |
| --- | --- | --- |
| 创建 | `m := make(map[string]int)` 或字面量 `map[string]int{"a": 1}` | **`var m map[string]int` 声明的是 `nil` map：读和遍历安全，直接写入 `m["a"] = 1` 会 panic！**（赋值给 nil map 报错：`assignment to entry in nil map`） |
| 读取并区分“不存在”和“值恰好是零值” | `v, ok := m[k]` | 不要只写 `if m[k] == 0` 判断不存在，因为值类型为 `int` 时 key 不存在返回的默认零值也是 `0` |
| 删除 | `delete(m, k)` | 删不存在的 key 不报错、不 panic |
| 遍历 | `for k, v := range m` | **顺序不保证，每次运行顺序都可能不一样**！需要稳定输出时把 key 收集进切片排序后再遍历 |
| 长度 | `len(m)` | 元素对数 |
| 并发读写 | **禁止不加锁并发读写** | 两个 goroutine 同时读写同一个普通 map 会直接抛不可恢复的 `fatal error: concurrent map read and map write`（不是普通 panic，不能 recover，整个进程直接死） |

下面两个完整程序分别验证切片共享/扩容分叉/`nil` map 写入，以及 map 双返回值与排序遍历。

```go
package main

import "fmt"

func main() {
	s1 := make([]int, 3, 5)
	copy(s1, []int{10, 20, 30})
	// b 从 s1 下标 1 截到末尾，容量受限于 s1 的剩余容量
	b := s1[1:]

	// 1) b 改第一个元素，即 s1 的下标 1，原切片同步改变
	b[0] = 99
	fmt.Println("after b[0]=99: s1 =", s1, "b =", b)

	// 2) 现在 len(b)=2, cap(b)=4，尚未超容量，append 会写到 s1 背后的底层数组第 3 格（覆盖原有值）
	_ = append(b, 77)
	fmt.Println("append within cap: s1 becomes", s1)

	// 3) 三点切片限制容量为 b[0:2:2]，再往 b2 里 append 超过 cap=2 时会重新分配底层数组，不会碰 s1
	b2 := s1[1:3:3]
	b2 = append(b2, 1234)
	fmt.Printf("after limited append: b2=%v cap(b2)=%d, s1 still %v\n", b2, cap(b2), s1)

	// 4) nil 切片安全操作
	var empty []int
	fmt.Println("nil slice len:", len(empty), "after append len:", len(append(empty, 1)))

	// 5) map 是共享句柄
	m1 := map[string]int{"a": 1}
	m2 := m1
	m2["b"] = 2
	fmt.Println("shared map m1 len:", len(m1))

	// nil map 只能读，写会 panic（这里只演示读，不触发崩溃）
	var nilMap map[string]int
	v, ok := nilMap["k"]
	fmt.Printf("read from nil map: v=%d ok=%v\n", v, ok)
}
```

第二个示例：map 的 `v, ok` 判断、删除与排序后稳定遍历：

```go
package main

import (
	"fmt"
	"sort"
)

func main() {
	counts := map[string]int{"video": 5, "audio": 3, "data": 0}

	// 不加 ok 时 "missing" 和 "data" 读出来都是 0，无法区分
	vMissing := counts["missing"]
	v, ok := counts["missing"]
	fmt.Printf("without ok: missing=%d; with ok: v=%d ok=%v; zero-valued key 'data': %d\n",
		vMissing, v, ok, counts["data"])

	delete(counts, "audio")
	fmt.Println("after delete audio, audio ok:", func() bool { _, exists := counts["audio"]; return exists }())

	// 取出 key 排序，再按 key 顺序遍历得到稳定输出
	keys := make([]string, 0, len(counts))
	for k := range counts {
		keys = append(keys, k)
	}
	sort.Strings(keys)
	for _, k := range keys {
		fmt.Printf("%s=%d\n", k, counts[k])
	}

	// range 切片拿到的是元素副本：直接改 v 改不到原切片
	nums := []int{1, 2, 3}
	for _, n := range nums {
		n *= 10
		_ = n
	}
	fmt.Println("slice unchanged after value range:", nums)
	for i := range nums {
		nums[i] *= 10
	}
	fmt.Println("slice doubled via index:", nums)
}
```

## 常见坑速查

| 坑 | 现象 | 避免办法 |
| --- | --- | --- |
| `append` 后不改原变量：`append(s, x)` 然后继续读 `s` | `s` 长度没变；若扩容了原切片也没指向新数组 | 永远写 `s = append(s, x)` |
| 两个函数分别持有同一切片的两个别名，一边 `append` 覆盖未用尾部 | 另一个切片后续读到被悄悄覆盖的值 | 函数返回新切片前用 `slices.Clone` 或显式拷贝隔离所有权 |
| 用 `[]byte` 保存大切片的一小段作为长期缓存 key/消息体 | 小切片拽住整个几 MB 的底层数组不释放，内存涨高（切片内存泄漏） | 拷贝出小段：`b = slices.Clone(b)` 或 `copy` 到新切片 |
| 并发 goroutine 同时读写 `map` | 进程直接报 fatal error 退出 | 加 `sync.Mutex`/`sync.RWMutex`，或按场景用 `sync.Map`（第 7 课） |

## 自测题

1. 已知 `s := make([]int, 2, 4)` 且值为 `[1 2]`，执行 `t := s[0:1]` 后执行 `t = append(t, 9)`，打印 `s` 会是什么？如果把 `t` 的截取改成 `s[0:1:1]` 呢？
2. `var m map[string][]int` 之后直接执行 `m["a"] = append(m["a"], 1)` 会发生什么？为什么？
3. 为什么 map 遍历顺序不能用来保证用户看到的列表顺序固定？

> [!answer]- 参考答案
> 1. `t` 原本是 `s[0:1]`，长度 1、容量仍是 4（未超原容量），所以 `append` 直接在底层数组下标 1 位置写入 `9`，打印 `s` 是 `[1 9]`。改成三点切片 `s[0:1:1]` 后 `t` 容量上限被限制为 1，`append` 超出容量会分配新底层数组，`s` 保持 `[1 2]` 不变。
> 2. 会 panic：`assignment to entry in nil map`。`m` 没有 `make`，是 nil map，不能写入。先 `m = make(map[string][]int)` 即可（`m["a"]` 读到不存在的 key 时返回 `nil` 切片，对 nil 切片 `append` 本身合法）。
> 3. Go 标准库有意让 map 迭代顺序随机化，目的是防止开发者写出依赖哈希表内部桶排布顺序的代码；哈希表扩容或插入新 key 都会改变遍历顺序。需要固定顺序就必须显式提取 key 排序。

## 深入阅读与下一课

- 数组、切片与底层数组：[[10-课程/岗位与面试/面试八股文/03 Go 语言基础、底层原理与运行时/Q03-01 数组、切片与底层数组|Q03-01 数组、切片与底层数组]]
- `append` 扩容与别名：[[10-课程/岗位与面试/面试八股文/03 Go 语言基础、底层原理与运行时/Q03-02 append 扩容与别名|Q03-02 append 扩容与别名]]
- map 的查找、冲突和遍历：[[10-课程/岗位与面试/面试八股文/03 Go 语言基础、底层原理与运行时/Q03-03 map 的查找、冲突和遍历|Q03-03 map 的查找、冲突和遍历]]

**阅读导航**：上一课：[[10-课程/工程基础/语言语法专题/Go 01 基础类型、控制流与函数|Go 01]] · 返回 [[00-知识地图/专题说明/Go 语法专题|Go 语法专题]] · 下一课：[[10-课程/工程基础/语言语法专题/Go 03 字符串、结构体与方法|Go 03 字符串、结构体与方法]]
