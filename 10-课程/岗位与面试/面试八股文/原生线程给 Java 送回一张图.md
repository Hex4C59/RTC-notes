---
tags: [rtc/learning, rtc/interview]
type: learning-guide
status: growing
---

# 原生线程给 Java 送回一张图

播放器已经切到第 8 次播放。第 7 次播放的最后一张图此时才从 C++ 到达。怎样让旧图失效，同时保证 Java 接收对象还活着？

## 先看两条线程

| 顺序 | 发起调用的 Java 线程 | C++ 新建的工作线程 |
| --- | --- | --- |
| 1 | 拿到虚拟机句柄，找到接收方法，持有接收对象的全局引用 | 尚未启动 |
| 2 | 启动线程。在这个短测试里等待它退出 | 从虚拟机取得本线程的调用环境，必要时附着 |
| 3 | 等待时不持有接收对象的锁 | 构造 1 字节的测试图，调用 Java 方法，方法先检查播放编号 |
| 4 | 仍在等待 | 检查回调异常，释放本轮局部引用。结束前解除自己建立的附着 |
| 5 | 工作线程退出后释放接收对象的全局引用。有异常则在发起线程重新抛出 | 已退出 |

一张图在这里用 1 字节代替。回调的 Java 签名为 `boolean onFrame(long session, int index, byte[] data)`。在原生代码中写作 `(JI[B)Z`。括号内依次是长整数、整数、字节数组，括号后的 `Z` 是布尔返回值。

打开 [Java 端与断言](../../../labs/interview/jni/Dispatch.java) 和 [原生线程](../../../labs/interview/jni/dispatch.cpp)。先找 `if (!ignoreGeneration && session != current)`。这个条件只在过期时拒绝业务结果，不能代替释放引用。再沿 `interrupted` 看一遍异常路径。

## 编译与验证

在仓库根目录开始。用桌面 JDK 17，C++17。所有生成文件都进新建的临时目录。Android NDK 的 C++ 接口签名和打包方式另查对应版本，本例直接在桌面虚拟机上运行。

Windows 使用 Visual Studio 的 x64 开发者 PowerShell，`JAVA_HOME` 指向 JDK。

```powershell
$src = (Resolve-Path 'labs/interview/jni').Path
$out = Join-Path $env:TEMP ("jni-" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $out | Out-Null
Push-Location $out
javac -encoding UTF-8 --release 17 -h . -d . "$src/Dispatch.java"
cl.exe /nologo /std:c++17 /EHsc /utf-8 /I. "/I$env:JAVA_HOME/include" "/I$env:JAVA_HOME/include/win32" /W4 /WX /LD "$src/dispatch.cpp" /link /out:dispatch.dll
java -Xcheck:jni "-Djava.library.path=." Dispatch
java -Xcheck:jni "-Djava.library.path=." Dispatch --accept-old
java -Xcheck:jni "-Djava.library.path=." Dispatch
Pop-Location
```

Linux 用 g++ 和 JDK 17。先运行编译两行，再逐行观察运行结果。中间一次预期失败。

```bash
src="$PWD/labs/interview/jni"
jdk="$(dirname "$(dirname "$(readlink -f "$(command -v javac)")")")"
out="$(mktemp -d)"
cd "$out" || exit 1
javac -encoding UTF-8 --release 17 -h . -d . "$src/Dispatch.java"
g++ -std=c++17 -Wall -Wextra -Werror -O2 -shared -fPIC -pthread -I. -I"$jdk/include" -I"$jdk/include/linux" "$src/dispatch.cpp" -o libdispatch.so
java -Xcheck:jni -Djava.library.path=. Dispatch
java -Xcheck:jni -Djava.library.path=. Dispatch --accept-old
java -Xcheck:jni -Djava.library.path=. Dispatch
cd -
```

## 先预测，再读输出

1. 送来一张编号为 7 的旧图，当前播放编号是 8，接收几张？
2. 接收端在从 0 起算的第 3 号回调抛出异常。此前完成几次？之后新建一次播放还能不能收到图？
3. 中间那次运行让接收方忽略播放编号。虚拟机的接口检查会替我们拦下这张图吗？

> [!answer]- 对照
> 正常运行输出 `PASS stale=0 accepted=4096 beforeError=3 recovered=2`。第 8 次播放的 4096 次回调全部成功。另一次播放在 0、1、2 成功后抛异常。下一轮还能接收两张。
>
> 故意接纳旧图时，断言应报告 `old frame reached session 8`。这是应用的归属错误，接口检查无法理解房间编号。恢复条件后再次通过。严格检查无警告也不能证明没有所有寿命问题。

在应用里不能让界面线程长时间等解码，更不能让解码回调再同步等待被阻塞的界面线程。本例只隔离线程、引用和异常的关系。

[Java 17 调用接口](https://docs.oracle.com/en/java/javase/17/docs/specs/jni/invocation.html#attachcurrentthread) · [Android 线程与引用](https://developer.android.google.cn/training/articles/perf-jni?hl=zh-cn#threads)

[[Q14-06 JNI 与线程|回到这道题]] · [[Q02-10 退出、取消与线程寿命|复习线程退出]] · [[技术面试题库]]
