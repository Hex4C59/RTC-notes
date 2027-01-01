---
tags: [rtc/learning, rtc/interview]
type: learning-guide
status: growing
---


# Go 回调与错误对照实验

同样是给 1、2、3 三间房登记回调，为什么有的输出三个不同的号，有的却连续输出三次 3？先预测，再核对。还不熟悉模块时先做 [[Go 实验怎样运行和复测#在新目录操作|第一次运行 Go 测试]]。

## 先运行再看代码

需要 Go 1.22 或更新工具链。教学模块的 go 行是 1.22。下面把 [主程序](../../../labs/interview/go-basics/main.go)、[测试](../../../labs/interview/go-basics/main_test.go) 和 [模块文件](../../../labs/interview/go-basics/go.mod) 复制到新目录。在知识库根目录开始，按系统选一组。约 15 分钟，不访问网络和设备。

Windows PowerShell

```powershell
$w = Join-Path $env:TEMP ("callbacks-" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $w
Copy-Item -Recurse labs/interview/go-basics "$w/go-basics"
Set-Location "$w/go-basics"
go run .
go test -count=1 ./...
```

Linux 或 WSL

```bash
w=$(mktemp -d)
cp -R labs/interview/go-basics "$w/go-basics"
cd "$w/go-basics"
go run .
go test -count=1 ./...
```

若没有读到教学模块，运行 `go env GOMOD` 确认落在副本。若测试报短声明结果不符合 1.22，检查实际的 go 行。工作区设置也可能影响执行。竞态检测条件具备时，另跑 `go test -race -count=3 ./...`。

## 四行结果分别检验什么

1. `loops` 的两组输出，哪一组能逐个打印原房间号？
2. `defer` 先保存了 7，又在变量改成 8 之后退出，哪个数先出现？
3. `jobs` 的第二项故意抛出异常，第三项还会运行吗？
4. `name` 依次列出“房A”的字节数、码点数，再给出“房A”和“A房”各自在 3 字节限制下的最长完整前缀。

> [!answer]- 核对输出、原因与题页
> - `loops [1 2 3] [3 3 3]`。短声明按本模块语言规则每轮产生新变量。另一个循环反复给外层变量赋值，所有回调在循环结束后才执行。回 [[Q03-12 循环变量和闭包版本]]。
> - `defer [8 7]`。后登记的闭包先运行，读到 8。早登记的普通调用已保存参数 7。回 [[Q03-07 defer 求值和执行顺序]]。
> - `jobs ok(1),failed(sample),ok(3)`。每个任务独自处理异常，第二个返回失败后外层循环还在。回 [[Q03-08 panic 与 recover]]。
> - `name 4 2 房 A`。最后两个值是各自能放下的完整前缀。测试还含空串、非法编码和组合字符。回 [[Q03-13 字符串、字节和字符]]。

## 只改一行再测

在**临时副本**中执行 `go mod edit -go=1.21`，再运行 `go run .`。它仍用本机编译器，只改变模块采用的语言版本。先预测两组编号，再执行 `go test -count=1 ./...`。测试仍要求新语义，应报失败。完成后执行 `go mod edit -go=1.22` 并重跑测试，核对恢复。

> [!answer]- 对照
> 两组都变成 `[3 3 3]`。这说明语言版本改变了第一组的变量创建方式。它没有让第二组自动改成每轮一份，也没有改变回调的调用顺序。两组所有动作都在同一条执行路径上完成，不能据此推断并发调度顺序。

**再试一个新问题。** 有三个回调都要指向同一份可修改房间记录，该用哪个版本解决并发写入？

> [!answer]- 检查边界
> 两个版本都不能替代同步。即使每个回调有独立的指针变量，它们仍能指向同一个对象。用 [[两个人同时抢最后一个麦位#一起开始，再等所有人收尾|同一把锁保护整次条件更新]]，或交给一个负责人依次执行。

[[技术面试题库]] · [[Go 实验怎样运行和复测]]
