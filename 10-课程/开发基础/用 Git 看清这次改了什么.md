---
tags: [rtc/learning, rtc/tutorial]
type: learning-guide
status: growing
---

# 用 Git 看清这次改了什么

你把配置里的 3 改成 4，给同事看的版本却还是 3。今天只用一行文本重现一次。约 15 分钟。先装好 Git，用 `git --version` 确认。所有命令都在新建的独立练习目录运行，不在已有项目里试。

## 先区分三个位置

你正在编辑和保存的文件叫工作区内容。执行 `git add`，Git 把当时选中的文件内容记到暂存区，作为准备保存到下一版的内容。此后再改文件，暂存区不会自动跟着变。执行 `git commit` 才会用暂存区建立一份本地版本，叫一次提交。把提交发到共享仓库是另外的步骤。这次只练到比较，无需账号、联网或提交。

## 重现一次

PowerShell 每次新建一个独立目录。先看 `Get-Location` 确认进入了新目录，若切换失败就停下来。

```powershell
$dir = Join-Path $env:TEMP ("version-" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $dir
Set-Location -LiteralPath $dir
Get-Location
git init -q
Set-Content demo.txt 'frames=3' -Encoding ascii
git status --short
git add -- demo.txt
Set-Content demo.txt 'frames=4' -Encoding ascii
git status --short
git diff --cached
git diff
```

Linux 或 WSL 用 Bash。前两行进入一个新目录，若 `cd` 失败，不继续输入。

```bash
dir=$(mktemp -d)
cd "$dir"
pwd
git init -q
printf 'frames=3\n' > demo.txt
git status --short
git add -- demo.txt
printf 'frames=4\n' > demo.txt
git status --short
git diff --cached
git diff
```

`git init` 在这个空文件夹建本地仓库。`-q` 减少提示。`--` 后写明确的文件名，避免把别的练习和本机配置一并选进去。输出若停在浏览器一样的文字界面，按 q 退出查看。

| 何时观察 | 命令的关键输出 | 怎样读 |
|---|---|---|
| 第一次保存后 | `?? demo.txt` | 还没让 Git 跟踪 |
| 暂存 3 再改成 4 | `AM demo.txt` | 左边 A 表示准备新增，右边 M 表示暂存后又改过 |
| 比较已选内容 | `git diff --cached` 里有 `+frames=3` | 还没有历史提交，拿暂存区和空版本比 |
| 比较未选改动 | `git diff` 有 `-frames=3` 和 `+frames=4` | 对照暂存的 3，磁盘上现在是 4 |

## 自己补上最后一步

假设真正希望记录的是 4。只对 `demo.txt` 做一次动作，让 `git diff` 变空。然后再用另一个命令确认 4 在哪儿。

> [!hint]- 提示
> 你要刷新的是准备下一版的内容。无需丢掉文件里的新数字。

> [!answer]- 验证
> 再执行 `git add -- demo.txt`，随后 `git diff` 应没有内容。`git diff --cached` 应看到 `+frames=4`，`git status --short` 仍显示新增。比较为空只说明这两个位置相同，不能证明已经提交或已发给别人。回 [[#先区分三个位置]]。

## 真正合作时怎样用

一个分支记录一条开发线当前指向的提交。多人从同一版本出发，一人改容量，一人也改同一行，合并时可能需要选择最终值。先问两个改动各要解决什么问题，再决定保留哪个值，并在两组负载下复测。只消除文本冲突不保证程序满足需求。

在已经有历史的授权仓库中，`git log -3 --oneline` 看最近三次提交，`git show --stat HEAD` 看当前提交改了哪些文件。`HEAD` 表示当前检出的位置。问题报告至少写明版本、工作区是否还有差异、使用的测试命令。不要把本机路径、私有日志或密钥放进共享改动。

**新题。** `git diff` 空，运行结果却和同事不同。除了暂存区还查哪里？

> [!answer]- 逐项缩小
> 先对照 `git status --short` 的未跟踪文件、当前提交、依赖版本、启动命令和读入的配置。程序也可能仍在跑旧构建，回 [[源码怎样变成正在运行的程序]]。在刚才的练习仓库没有提交，不能用它测历史命令。

参考 [Pro Git 中文版第 2 章](https://git-scm.com/book/zh/v2/Git-基础-记录每次更新到仓库) 的“查看已暂存和未暂存的修改”和 [git diff 手册](https://git-scm.com/docs/git-diff) 的 `--cached`。完成后关掉练习终端，从知识库根目录新开窗口。
