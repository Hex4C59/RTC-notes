---
tags: [rtc/learning, rtc/tutorial]
type: learning-guide
status: growing
---

# Go 实验怎样运行和复测

你能运行一次程序，接下来要证明它在边界条件下仍按约定工作。今天先改坏一处比较，亲眼看到测试报错，然后恢复。先学 [[第一次运行程序]]，约 20 分钟。示例只需 Go 标准库，模块声明最低 1.22，本轮用 1.26.3。单独跑竞态检查还要有 Go 支持的 C 编译器。

## 在新目录操作

从知识库根目录开始。先复制整组文件，以下命令都在新副本里做。终端关闭以前记下打印的副本路径。

Windows PowerShell 用下面这组。

```powershell
$w = Join-Path $env:TEMP ("gostudy-" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $w
Copy-Item -Recurse labs/go-path "$w/go-path"
Set-Location "$w/go-path"
Get-Location
Get-ChildItem
go version
go env GOMOD
go run ./join
go test -count=1 ./...
```

Linux、WSL 的 Bash 用这组。

```bash
w=$(mktemp -d)
cp -R labs/go-path "$w/go-path"
cd "$w/go-path"
pwd
ls
go version
go env GOMOD
go run ./join
go test -count=1 ./...
```

`go env GOMOD` 应指向副本里的 `go.mod`。模块已经有名字，别在这里重复初始化。`./join` 指当前文件夹里的一个包，`./...` 是 Go 工具匹配当前模块下各个包的真实写法。`-count=1` 要求本次再执行一次测试。末尾应有七个包的 ok。编译器第一次准备标准库可能比第二次慢。

## 先失败，再恢复

用 Windows 的 `notepad .\join\main.go` 或 Linux 的 `nano join/main.go` 打开练习副本。把 `used > capacity` 改为 `used >= capacity`。保存，再执行下行，两边一样。

```bash
go test -run TestLeft -count=1 -v ./join
```

正常情况下这次会出现 FAIL。看 `limit=2 used=2`，得到 `(0,false)`，预期 `(0,true)`。前一个是程序给出的值，后一个是测试根据规则写下的值。还有容量 0 的边界。改回去，运行 `go fmt ./join` 整理代码，再运行刚才的测试。只在自己的副本做格式化。若测试一直没变，先核对改动和命令是否在同一份目录下。

| 输入命令 | 解决的问题 | 接着看 |
|---|---|---|
| `go run ./join` | 输入不合法和满员的区别 | [[用 Go 写第一个房间程序]] |
| `go run ./view` | 为何成员快照被改了 | [[成员名单为什么会跟着改]] |
| `go run ./api` | 失败原因怎样传给调用方 | [[怎样让调用方知道哪里失败]] |
| `go run ./pipeline` | 读者中途停止，发送者如何退出 | [[把工作送到另一条执行路径]] |
| `go run ./seat` | 多人同时申请一个位置 | [[两个人同时抢最后一个麦位]] |
| `go run ./httpdemo` | 处理超时并正常关闭 | [[一条请求怎样超时和结束]] |
| `go test -bench . -benchmem ./perf` | 按输入规模观察耗时和分配 | [[用数据判断 Go 程序慢在哪里]] |

## 从空文件建立自己的模块

另开一个新终端，确保目录是一个全新的练习目录。Windows 使用前三行，Linux 用随后三行。

```powershell
$blank = Join-Path $env:TEMP ("blank-" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $blank
Set-Location $blank
```

```bash
blank=$(mktemp -d)
cd "$blank"
pwd
```

在空目录运行 `go mod init example.org/myroom`，它会创建 go.mod。新建 `main.go`，PowerShell 用 `notepad main.go`，Bash 用 `nano main.go`。照 [[用 Go 写第一个房间程序]] 写入包名、导入、left 和 main。没有网络依赖。执行 `go run .`。再新建 `main_test.go`，从下面这个问题起步。

```go
package main

import "testing"

func TestFull(t *testing.T) {
    free, ok := left(2, 2)
    if !ok || free != 0 {
        t.Fatalf("full: got %d, %v", free, ok)
    }
}
```

执行 `go test -v .`。`TestFull` 名字以 Test 开始，括号里接收的 t 用来报告失败。`%d` 位置填整数，`%v` 填一个值的通常文本形式。再补一个 used=3 的失败输入。只测正常输入，不能发现把超占当作满员的错误。

## 怎样看竞态

回到前一个练习副本，先查 `go env CGO_ENABLED CC`。教学机使用 64 位 Windows 和 Linux，启用了与 C 工具链协作的 cgo。若 Windows 保存了失效的 CC 路径，先用 `Get-Command gcc` 确认编译器可用，只在当前 PowerShell 输入 `$env:CC='gcc'` 和 `$env:CGO_ENABLED='1'`。Linux 用 `command -v gcc`，再执行 `export CC=gcc CGO_ENABLED=1`。检测器可用的平台与 Windows 工具链要求以 [Go 官方说明](https://go.dev/doc/articles/race_detector) 为准。缺条件仍能做普通测试，记录竞态项未测。

```bash
go test -race -count=1 -timeout 30s ./...
go test -race -tags raceexample -run TestUnsynchronized -count=1 ./seat
go test -race -run TestCompete -count=5 ./seat
```

第一行跑正常版本。第二行才启用故意出错的文件，预期 `WARNING: DATA RACE` 和失败。找两段访问的是哪一行、谁读谁写、两个任务在哪里创建。第三行只跑受保护的版本。把故意失败和正常通过分别记录。没有报警只说明当前运行没有检测到，不能代替检查所有可能的调度。

**独立题。** 一个测试偶尔停到超时，用了互斥锁且竞态检查没发现问题。下一步看什么？

> [!answer]- 核对
> 看超时附带的 goroutine 调用栈，逐条标出谁在等发送、等接收、等锁、等其他人结束，有没有人还能改变条件。两个任务互相等也可能完全没有数据竞争。回 [[把工作送到另一条执行路径]]。

参考 [Go 创建模块教程](https://go.dev/doc/tutorial/create-module) 和 [go test 的测试参数](https://pkg.go.dev/cmd/go#hdr-Testing_flags)。
