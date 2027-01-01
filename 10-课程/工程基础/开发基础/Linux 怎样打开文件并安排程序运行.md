---
tags: [rtc/learning, rtc/tutorial]
type: learning-guide
status: growing
---

# Linux 怎样打开文件并安排程序运行

一段录像只有 5 个字节。程序每次想拿 3 个。第二次只读到 2 个，是硬盘损坏了吗？这次观察一次正在运行的程序，再跟踪它打开的文件。约 30 分钟，先会 [[第一次运行程序]]。

## 先把手指放在下一个没读的位置

文件写着 ABCDE，每个字母占 1 字节。用 0 表示还没读。读走 ABC 以后，下一次从第 4 个字母 D 开始。若从 0 编号，D 的位置叫偏移 3。

| 调用 | 最多想读 | 实际得到 | 下次开始的位置 |
|---|---:|---|---:|
| 第一次 | 3 B | ABC，3 B | 3 |
| 第二次 | 3 B | DE，2 B | 5 |
| 第三次 | 3 B | 空，0 B | 5 |

第二次读得少有明确原因，剩下的只有 2 B。对这个不再增长的普通文件，第三次才遇到文件末尾，叫 EOF。一般读操作可能得到比请求少的数据，程序要按实际长度处理。非阻塞网络暂时没有新内容、文件已读完、打开失败分别有不同的返回结果，不要都写成“读失败”。

## 让程序停在文件打开的时候

在知识库根目录执行。程序只新建一个文件，拒绝覆盖同名旧文件。最后的 `--hold` 让它等 20 秒供你观察，可以去掉。第一次来不及看，可以换一个新文件名再试。

Windows PowerShell 开一个窗口运行第一组，看到 `pid` 后在另一个窗口运行第二组。PID 是系统给这次运行分配的进程编号。

```powershell
$work = Join-Path $env:TEMP ("io-" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $work
python -B labs/first/process_io.py "$work/clip.bin" --hold
```

```powershell
$number = Read-Host "输入刚才打印的进程编号"
Get-Process -Id $number | Select-Object Id,ProcessName,CPU,WorkingSet64
```

Linux 或 WSL 的 Bash 可在同一窗口把程序放到后台。`&` 让你继续输入下一条命令，`$!` 是刚启动的后台进程号。等看到 `open for 20 seconds` 再看打开文件列表。

```bash
work=$(mktemp -d)
python3 -B labs/first/process_io.py "$work/clip.bin" --hold &
number=$!
ps -p "$number" -o pid,stat,time,rss,comm
ls -l "/proc/$number/fd"
wait "$number"
cat "$work/clip.bin"
```

`ps` 查看进程。`stat` 是当时的状态，`time` 是用过处理器的时间，`rss` 在这里按 KiB 表示驻留内存，`comm` 是命令名。1 KiB 是 1024 B。`/proc` 是 Linux 提供的运行信息入口，`fd` 里可以看到指向 clip.bin 的一项。数字是这次打开的文件描述符，像一个仅在本进程当前有效的索引。它可能被再次分配，不能当文件永久身份。看见 `No such file` 时先看 20 秒是否已经过去。

程序末尾应输出 `read 3 position 3`、`read 2 position 5` 和 `read 0 position 5`，每行还会显示读到的字节。`with` 让 Python 在离开对应代码块时关闭文件。再运行同一命令，会提示换新文件名。这是保护旧数据的检查。

## 等 20 秒，处理器也忙了 20 秒吗

CPU 是执行指令的处理器。操作系统把一个程序里能按顺序执行工作的一条路径称为线程，一个进程可以有多条线程。下载录像的线程等网络时，另一个线程可以继续显示已经准备好的画面。

| 发生的事 | 线程此时怎样 | 接下来由谁决定 |
|---|---|---|
| 有任务可做 | 就绪，等处理器 | 操作系统调度器选择它运行 |
| 开始执行 | 运行，占用某个处理器核心 | 可能主动等待，也可能暂时让给其他任务 |
| 要等一个计时器 | 睡眠，暂时不能继续 | 到时后重新就绪，仍可能等一会儿才执行 |
| 执行完毕 | 退出 | 其他线程可以等待它结束，再收尾 |

计时器到点表示可以继续争取执行机会。假设等到第 20 秒才重新就绪，又在第 20.003 秒才实际执行，相差 3 ms。机器忙、别的线程占着锁，都可能让显示错过计划。低 CPU 使用率也可能说明程序在等文件、网络或锁。

## 合上笔记试一轮

把脚本复制到练习目录，只改 `f.read(3)` 为 `f.read(2)`。循环仍做三次。先写出三次结果。现在能从最后一次返回值确认读到末尾了吗？

> [!hint]- 先按两格分组
> 圈出 AB，再圈 CD。判断最后一次拿到的内容是否为空。

> [!answer]- 核对
> 依次为 2、2、1 B，偏移到 2、4、5。知道这个文件共 5 B，可以从总量判断已经读完。只看第三次短读不能当作任意输入源的结束证明。再读一次才看到这个静态文件返回 0。改循环次数为 4 验证。回 [[#先把手指放在下一个没读的位置]]。

**排错题。** 第一次能打开，第二次报已存在，删除旧视频再试是否合适？

> [!answer]- 分清失败路径
> 这份实验要求使用新文件。先确认错误位置和现有文件的用途，用新目录重试。权限不足、目录不存在、文件已存在各自有不同的解决方法。遇到用户原件要保留它。

[Linux read(2) 的 RETURN VALUE](https://man7.org/linux/man-pages/man2/read.2.html) 说明短读与 EOF。[操作系统教材 OSTEP](https://pages.cs.wisc.edu/~remzi/OSTEP/) 的 Processes、Scheduling 和 Files and Directories 对应三处观察。Python 的缓冲读取可能合并底层系统调用，表格只统计程序看到的返回值。
