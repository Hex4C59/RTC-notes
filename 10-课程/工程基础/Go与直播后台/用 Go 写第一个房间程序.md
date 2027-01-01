---
tags: [rtc/learning, rtc/tutorial]
type: learning-guide
status: growing
---

# 用 Go 写第一个房间程序

一个直播间有两个发言位置。现在坐了一个人，应该还能邀请一位。如果数据显示已经坐了三个人，界面是显示“满了”，还是提示数据有问题？这次用 Go 把这两种情况区分开。约 25 分钟，先跑过 [[第一次运行程序]] 的 Go 例子。

## 先看结果

在知识库根目录的 Windows PowerShell 输入 `Set-Location labs/go-path`，Linux 或 WSL 的 Bash 输入 `cd labs/go-path`。接下来的 Go 基础练习都从这个文件夹运行，两种终端使用相同的 Go 命令。

```bash
go version
go run ./join
go test -v ./join
```

预期依次看到 `free 1`、`free 0`、`invalid 3`。第三条命令会执行一组自动检查，末尾有 PASS 和 ok。若提示找不到 `go.mod`，先列当前目录。这个文件在 `labs/go-path`，写着 `module example.org/livelearn` 和 `go 1.22`。它说明这组代码的模块名和最低 Go 语言版本。这里不连接 example.org，实验只使用 Go 自带的库。

## 把第一段读懂

[完整 main.go](../../../labs/go-path/join/main.go) 以 `package main` 开头，表示这是可以构建成程序的包。同目录里属于同一个包的代码可以一起编译。`import "fmt"` 引入负责格式化和打印的标准库包。

```go
func left(capacity int, used int) (int, bool) {
    if capacity < 0 || used < 0 || used > capacity {
        return 0, false
    }
    return capacity - used, true
}
```

`func` 开始定义一段能被调用的计算，名字是 left。前一对括号写输入，容量 capacity 和已占用数 used 都是整数 int。后一对写返回两样东西，一个整数和一个只能为真或假的判断值 bool。`||` 表示有一个条件为真就进入分支。输入错误时立即返回 0、false。程序必须先看第二个值。0、true 表示确实坐满，0、false 表示数据不能用。

```go
for _, used := range []int{1, 2, 3} {
    free, ok := left(2, used)
    if !ok {
        fmt.Println("invalid", used)
        continue
    }
    fmt.Println("free", free)
}
```

这是 main 里的三轮动作。`[]int{1,2,3}` 表示一组可按顺序访问的整数。`range` 每次给出位置和值，`_` 说明此处不关心位置。`:=` 建立变量并用右边结果给它们初值。`!ok` 表示判断为假，`continue` 跳过本轮余下的语句，继续下一轮。打印不会自动退出函数。

| 第几轮 | 调用 | 返回 | 实际执行的打印 |
|---|---|---|---|
| 1 | left(2,1) | 1，true | free 1 |
| 2 | left(2,2) | 0，true | free 0 |
| 3 | left(2,3) | 0，false | invalid 3 |

**补完。** 把判断误写成 `used >= capacity` 会破坏哪两组输入？先看 [测试文件](../../../labs/go-path/join/main_test.go) 里的测试表，自己点名。

> [!answer]- 核对
> (2,2) 和 (0,0) 都合法，却会被拒绝。按 [[Go 实验怎样运行和复测]] 在独立副本中改动，再跑 `go test -count=1 ./join`。`_test.go` 是给测试工具编译的文件。`t.Errorf` 会记下不符合预期的输入和结果。回 [[#把第一段读懂]]。

**独立做。** 新建一份空程序，从 3 个位置、每人最多申请 1 个开始。连续尝试 4 次，前三次增加已占人数，第四次拒绝。每次打印剩余数。

> [!hint]- 满了要停止增加
> 只有 `ok && free > 0` 同时成立才能加一，`&&` 表示两个条件都要成立。

> [!answer]- 参考做法
> 在同一文件保留包声明、fmt 和 left，替换 main。
> ```go
> func main() {
>     used := 0
>     for i := 0; i < 4; i++ {
>         free, ok := left(3, used)
>         if !ok || free == 0 {
>             fmt.Println("reject", free)
>             continue
>         }
>         used++
>         fmt.Println("left", free-1)
>     }
> }
> ```
> 依次是 2、1、0 和拒绝 0。循环从 i 为 0 开始，每轮结束 i 加 1，i 到 4 就停。这版假设四个不同的人依次申请，没有解决同一个人重复加入。

**面试追问。** 程序只存人数，能撤掉某个人的位置吗？知道人数不能知道谁在上面。下一课用 [[成员名单为什么会跟着改]] 记录每个成员。

[Go 官方模块教程](https://go.dev/doc/tutorial/create-module) 讲创建模块，[Go 语言之旅中文版](https://go.dev/tour/welcome/1) 可按页面选择中文，回看函数、变量与循环。
