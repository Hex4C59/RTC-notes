---
tags: [rtc/learning, rtc/tutorial]
type: learning-guide
status: growing
---

# C++ 小程序怎样运行和改写

上一课你用编译器生成一个程序。现在让另一个小程序替你核对“运行结果是否和推算相同”。先做 [[第一次运行程序]]，知道怎样打开终端和查看版本。这里约 15 分钟，每次只选一行练习。

在知识库根目录，`labs/cpp-path` 里每个 `.cpp` 都是从头到尾能单独编译的文件。`check.py` 调用编译器，把临时程序放到系统临时目录，运行后检查它的文字输出和退出状态。它不替你改代码。先写预测，再运行。

| 想观察什么 | 输入名 | 关键观察 |
|---|---|---|
| 判断与减法 | count | 只有 1 帧时最多送走 1 帧 |
| 循环和队列 | frames | 超限时留下最后两帧 |
| 指针、引用 | borrow | 改副本不会改原图，重新分配后要重新找 |
| 资源归还 | lifetime | 异常退出也应把占用数降回 0 |
| 拷贝和移动 | ownership | 最后一位读者离开才释放 |
| 延迟执行 | dispatch | 旧窗口、新画面、窗口已关闭分三种结果 |
| 线程 | threads | 两个申请只有一个能占用 |
| 生产和消费 | queue | 关闭后排空，拒绝新写入 |
| 原子操作与停止请求 | publish | 确认写完再读到 42，需要 C++20 |
| 调试 | debug | 正确下标和错误下标两条路径 |

## 先跑一份，再改副本

Windows PowerShell 逐行执行。从这里开始，`$w` 只在当前窗口有效。

```powershell
$w = Join-Path $env:TEMP ("cpp-" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $w
python -B labs/cpp-path/check.py count
Copy-Item labs/cpp-path/count.cpp "$w/mine.cpp"
notepad "$w/mine.cpp"
```

WSL 或 Linux 用 Bash。

```bash
w=$(mktemp -d)
python3 -B labs/cpp-path/check.py count
cp labs/cpp-path/count.cpp "$w/mine.cpp"
nano "$w/mine.cpp"
```

首次会看到三行 `3`、`0`、`-1`，再显示 `PASS count x1`。这里 x1 指运行了一轮。把副本中 `if (ready < budget) sent = ready;` 整行去掉。第二个输入只有 1 帧，允许送 3 帧，预测会输出什么。保存后用副本接受同一组检查。

Windows PowerShell 用下面这组。

```powershell
python -B labs/cpp-path/check.py count --file "$w/mine.cpp"
g++ -std=c++17 -O0 -g -pthread "$w/mine.cpp" -o "$w/mine.exe"
& "$w/mine.exe"
```

Linux 或 WSL 用下面这组。

```bash
python3 -B labs/cpp-path/check.py count --file "$w/mine.cpp"
g++ -std=c++17 -O0 -g -pthread "$w/mine.cpp" -o "$w/mine"
"$w/mine"
```

这时 `FAIL` 才符合预期。第二行会是 −2。恢复“实际能送多少”的限制再执行检查。只想看变式结果时，用下面两行手动编译运行即可。`-O0` 先关闭大部分优化，`-g` 留下定位源码所需的信息，`-pthread` 用于线程支持。编译 publish 时把 `-std=c++17` 换成 `-std=c++20`。

## 从空白文件重做

选一个名字，照题目写输入、输出和边界。另建 `mine.cpp`，从空文件重写，把题目给的输入放进 `main`。用 `--file` 指向自己的版本。检查器不读取你的实现，只对照进程输出。然后自己加一组没见过的输入，手动运行、解释结果。只打印固定答案无法证明会做。

运行全组，把 `count` 换成 `all`，去掉 `--file`。Linux GCC 支持相应检测库时可追加 `--sanitize --repeat 5`，检查内存访问和部分未定义行为。重复五次也不排除所有线程问题。

| 现象 | 怎么处理 |
|---|---|
| 找不到 g++ 或 Python | 回 [[准备编程工具]]。有多份编译器时给检查命令追加 `--cxx` 和可执行文件完整路径 |
| 没有 jthread 或 atomic::wait | 先编译 count 排除目录问题，再核对编译器的 C++20 标准库和语言选项 |
| 报超时 | 检查有没有线程仍在等数据或等空位，先读 [[关闭队列时怎样唤醒等待者]] |
| 编译成功却失败 | 对照第一处不同的输出，分清期望和实得，必要时用 [[怎样从错误现场找到那一行]] |

**验收。** 向同事说明为什么检查一份故意改坏的副本也有价值。它能验证测试会发现这个具体错误。若删掉关键条件测试仍通过，先补覆盖该条件的输入。对照 [GCC 的构建选项](https://gcc.gnu.org/onlinedocs/gcc/Overall-Options.html) 和 [检测选项](https://gcc.gnu.org/onlinedocs/gcc/Instrumentation-Options.html)。
