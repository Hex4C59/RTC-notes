---
tags: [rtc/learning, rtc/tutorial]
type: learning-guide
status: growing
---

# 用数据判断 Go 程序慢在哪里

观众名单里有重复编号。有人建议改用哈希表，说一定更快。先给两份程序同样的 8 个编号，再给 2048 个。结果会一样吗？今天用 30 到 45 分钟做一次性能对照。前置 [[成员名单为什么会跟着改]] 和 [[查重和淘汰最久没用的记录]]。

## 先保证两份程序做同一件事

[perf.go](../../../labs/go-path/perf/perf.go) 的 `Scan` 逐个和已留下的编号比较。`Index` 维护一张“是否见过”的表。目标都是第一次遇到编号才保留，顺序不变。例如 7、1、7、2、1 都要输出 7、1、2。改成排序后去重会把产品要求的顺序改掉，不能只比耗时。

在 `labs/go-path` 目录运行。PowerShell 与 Bash 的下面两条相同。若刚开始，先看 [[Go 实验怎样运行和复测]]。

```bash
go test -run TestSame -count=1 ./perf
go test -run '^$' -bench BenchmarkDistinct -benchtime=300ms -benchmem -count=3 ./perf
```

第一行核对输出。第二行只做名为 BenchmarkDistinct 的基准，意思是给定相同输入，重复执行并统计一次需要多少时间和分配。`-run '^$'` 排除通常命名的普通测试。每小组让工具调整迭代次数，目标测量时长 300 ms，重复 3 轮。测试在循环外准备好输入，循环里只调用待测函数并留下结果。这里全是不同编号，不能代表热门观众反复访问的负载。

## 怎样读一行数据

一份本机示例取自 Go 1.26.3、Windows amd64、Ryzen 7 9700X 的三轮未开采样对照。使用下面四行各自三次的中间值。它们用于学读表，不能套到另一台机器。`ns/op` 是每次调用平均多少纳秒，1000 ns = 1 微秒。`B/op` 是平均每次分配的字节，不是程序一直占着的内存。`allocs/op` 是平均分配次数。

| 输入 | 算法 | ns/op 的三轮中位值 | B/op | allocs/op |
|---|---|---:|---:|---:|
| 8 个 | 顺序比较 | 33.66 | 64 | 1 |
| 8 个 | 哈希表 | 94.04 | 64 | 1 |
| 2048 个 | 顺序比较 | 648434 | 16384 | 1 |
| 2048 个 | 哈希表 | 38224 | 90272 | 10 |

拿大组的顺序比较演算。三次是 638783、648434、710247 ns/op，排好取中间的 648434。大组中建表节约了查找时间，每次多分配 90272 − 16384 = 73888 B。小组建表还有管理成本，实际反而慢。不能据两点就算出精确的切换阈值。要在真实输入分布附近再测几组。

## 哪些函数在占用处理器

pprof 是用来查看采样结果的工具。下面另开一次测量，不把它当成上面的基准。只建立本地文件，不启动对外调试端口。

Windows PowerShell 用下面这组。

```powershell
$d = Join-Path $env:TEMP ("profiles-" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $d
go test -run '^$' -bench BenchmarkDistinct -benchtime=300ms -count=3 -cpuprofile "$d/cpu.out" -memprofile "$d/heap.out" -o "$d/perf.test.exe" ./perf
go tool pprof -top "$d/perf.test.exe" "$d/cpu.out"
go tool pprof -top -alloc_space "$d/perf.test.exe" "$d/heap.out"
```

Linux 或 WSL 用 Bash。

```bash
d=$(mktemp -d)
go test -run '^$' -bench BenchmarkDistinct -benchtime=300ms -count=3 -cpuprofile "$d/cpu.out" -memprofile "$d/heap.out" -o "$d/perf.test" ./perf
go tool pprof -top "$d/perf.test" "$d/cpu.out"
go tool pprof -top -alloc_space "$d/perf.test" "$d/heap.out"
```

处理器隔一段时间抽看一次哪里在运行。`flat` 是停在函数自身的样本，`cum` 包含由它调用的其他函数。一起测多组时，每组执行次数可能相差很大。不能用整个采样期的总分配字节，直接比较两种算法单次用量。要观察仍被占用的堆内存，把 `-alloc_space` 换成 `-inuse_space`，并注明采样时刻和采样误差。若 CPU 很空但请求一直等，接着看锁、阻塞和任务执行轨迹，CPU 采样看不到所有等待。

## 逃逸和垃圾回收怎样影响结果

在同一目录运行 `go build -gcflags='-m=2' ./perf`。这次只构建非 main 包。查 `escapes to heap`，意思是编译器判断某块数据需要在函数栈帧以外存活，安排到堆上。它可能因编译器版本和内联决定而变。返回切片仍需使用底层数组。别凭源码有没有 `&` 来判断是否分配。

Go 的运行时会追踪哪些对象仍然能从正在使用的数据找到，回收不再可达的堆对象，这叫垃圾回收（GC）。不断分配会增加回收工作，减少分配有时有益。若一个全局列表一直引用旧观众，GC 不能帮你猜出这些人已离开。先找持有者和保留时间，再考虑调整回收频率。

**补完。** 在副本里把 [perf_test.go](../../../labs/go-path/perf/perf_test.go) 的 `input[i] = i` 换成 `input[i] = i % 4`。改测试名，保留一份旧结果，再单独比较。这里 `% 4` 是除以 4 取余数。2048 项只有 4 个不同值。

> [!hint]- 顺序版在和谁比较
> 每次对比的是已经留下的不同编号。它的长度还会增长到 2048 吗？

> [!answer]- 合理预测
> 顺序版每次只需检查至多 4 个已有值，工作量大幅减少。建表时若仍按全部输入预分空间，可能浪费。先测再决定，不能直接引用上面全不重复的时间。若结果都为 0，检查是否还在保存运算结果，输入是否在计时前建立。回 [[#先保证两份程序做同一件事]]。

**独立题。** 线上平均时延下降了，最慢的那部分请求却更慢。下一次测试怎样改？

> [!answer]- 让对照对应用户问题
> 记录每次请求从进入到返回的用时，按输入规模和并发度分组，看有多少超过目标，并报告最慢那一小部分的分位数、错误率和未完成数。再核对锁等待、分配和回收时刻。平均基准不能证明所有用户都更快。回 [[统计增量、长尾与故障定位实验]]。

[Go 性能采样示例](https://go.dev/blog/pprof) 是较早的工作方法示范，命令按本实验版本核对。[Go GC 指南](https://go.dev/doc/gc-guide) 解释回收成本与内存条件。
