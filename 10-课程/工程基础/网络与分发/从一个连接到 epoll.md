---
tags: [rtc/learning, rtc/tutorial]
type: learning-guide
status: growing
---

# 从一个连接到 epoll

观众已经连上直播服务器，但主播还没传来一帧。服务器现在去读观众的下一条消息，碰巧对方什么也没发。若这一读要等很久，同一线程还能及时照顾刚连进来的另一位观众吗？

先猜三次读取的结果。第一次，对方还没发任何数据。第二次，对方发了字母 A。第三次，A 已经取走，对方也结束了发送。第一次、第三次手里都没有新字节，它们应该给程序同一个答复吗？

## 用一台电脑把双方都演出来

先看 [[两条消息为什么要读五次]]，学过 [[对象什么时候释放]] 再读完整程序。一份 [one.cpp](../../../labs/relay/one.cpp) 同时扮演呼叫者和接收端。[platform.hpp](../../../labs/relay/platform.hpp) 把两个系统不一样的地方放在一起。运行时不需要另开窗口。

Windows PowerShell 在知识库根目录运行，使用带 Winsock 的 MinGW-w64 g++。`-lws2_32` 链接套接字功能，`-lpsapi` 供完整实验读取进程内存。

```powershell
$d = Join-Path $env:TEMP ("one-" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $d
g++ -std=c++17 -Wall -Wextra -O2 labs/relay/one.cpp -o "$d/one.exe" -lws2_32 -lpsapi
& "$d/one.exe"
```

WSL 或 Linux 从知识库根目录运行。

```bash
d=$(mktemp -d)
g++ -std=c++17 -Wall -Wextra -O2 labs/relay/one.cpp -o "$d/one"
"$d/one"
```

第一次编译先看 [[准备编程工具]]。出现 `undefined reference to WSAStartup`，先确认在 Windows 的命令末尾有库选项。出现找不到 platform.hpp，检查是不是只复制了 one.cpp。

```text
before: would block
read: A
after: eof
```

第一行是现在读会等，稍后可以再试。第二行读到 1 个字节。第三行表示这个方向的字节已经读完。字母 A 本身与业务无关，提前知道它的值，便于检查有没有读错。

## 操作系统保存连接，程序拿什么找它

Linux 给程序一个小整数指代已经打开的对象，叫文件描述符，常写成 fd。Windows 套接字用系统给的 SOCKET 值，不能假定它是连续的小整数。下面是程序内各对象的分工，箭头表示一次操作带来的结果。

```text
listen_local 得到 listener  → 继续等待新连接
caller 向 127.0.0.1 发起连接 → listener 提示可以接
accept 得到 client         → 只收发这一个连接的数据
caller 发送 A              → client 读到 A
caller 结束发送             → client 再读，得到 0
```

先有等待连接的 listener。调用 connect 的一端由本程序自己创建，采用阻塞连接，本机已经有人在等待。accept 取出这一个连接的端点 client。关闭 client 不代表要停止接待后来者。示例只有一位客人，所以主动停止关注 listener。三份对象离开作用域，各自关闭持有的资源。

## 三次读取为什么不同

接收端的 `nonblock` 把等待方式改为**非阻塞**。意思是当前没有可读数据，调用会尽快返回，让线程去做别的事。Linux 用 fcntl 读取原标志，再加 O_NONBLOCK。要对新得到的 client 再设一次，不能假设它继承了监听者的设置。

| 请求读取 1 个字节时 | Linux 常见结果 | 程序下一步 |
|---|---|---|
| 对方还要发，现在没数据 | 返回 −1，错误为 EAGAIN 或 EWOULDBLOCK | 保留连接和已经读到的半条消息，再等通知 |
| 有 A | 返回 1，写入 byte | 用这 1 个字节，别把缓冲没填的部分也算上 |
| 对方正常结束发送，旧数据也已读完 | 返回 0 | 结束这个方向，核对有没有半条消息 |
| 突然断开 | 可能有 ECONNRESET 等错误 | 登记原因，回收连接，别连带关掉其他人 |

Windows 会用 SOCKET_ERROR 和 WSAGetLastError 给出对应的错误。Linux 的 EINTR 表示调用被信号中断，可根据退出条件再试。练习把临时情况交给下一次等待。零长度读取和 UDP 的空数据报不适用上表。

## 许多人在等时，只处理能取得进展的人

先给操作系统一份名单，告诉它关心哪些连接可读、哪些需要写。线程在一个地方等。操作系统返回一组可能已有进展的连接，程序再逐一尝试读写。这类办法叫 I/O 多路复用，I/O 就是输入和输出。Linux 这份名单和取通知的接口叫 epoll。

| 读代码的顺序 | 真实动作 |
|---|---|
| `epoll_create1` | 创建一份可等待的事件集合 |
| `epoll_ctl(... ADD ...)` | 登记一个端点，附上本次连接的编号 |
| `epoll_wait` | 最多等本例设定的 50 毫秒，提前有事件就返回 |
| `epoll_ctl(... MOD ...)` | 队列从空到有值时增加写关注，发完后取消写关注 |
| `epoll_ctl(... DEL ...)` | 停止关注这次连接，再释放它 |

Windows 的练习改用 select，每轮重新建读写集合，数量有限。两种实现都只表示“可以试试”，实际结果仍看 recv 和 send。总是关注可写而手头没有数据，会让循环反复醒来空跑。

这个实验用**水平触发**。只要还有字节可读，下一轮仍可通知，所以每次只处理一部分，给其他连接机会。另一种叫边缘触发，重点通知就绪状态的变化。若只读 1 个字节后等下一次变化，已经到达的旧数据可能再也没人处理。常用非阻塞读到 EAGAIN，若为公平提前停，程序自己记下哪些端点还要继续处理。本例没有开启边缘触发。

> [!question] 练习
> 发送方连续送 A 和 B，接着结束发送。接收方每次最多读 1 个字节。假如收到“对方已结束发送”的通知，能马上丢弃这个连接吗？

> [!hint]- 哪些字节还在系统里
> 对方不再产生数据时，系统已经收到但程序还没取走的数据可能仍在。

> [!answer]- 合上后改代码验证
> 先读完 A、B，再读到 0。通知可能与可读同时出现。改副本，发送两个字节，核对实际发出的数量。再增加一次 wait_for 和 read_one，确认第二个字符。若只改发送一行却仍检查第三步为 0，会在读到 B 时失败。真实系统发送也可能少于要求，下一课 [[写出半帧后怎样继续]] 处理它。

独立追问，旧连接编号 17 已关闭，新连接又拿到描述符 17。上一轮返回的旧事件怎样防止错用到新人？查完整实验 server.cpp 里分配递增编号和重新查找连接的两处。若要回看线程为什么会被等住，读 [[Linux 怎样打开文件并安排程序运行]]。

核对 [Linux epoll 的水平和边缘触发](https://man7.org/linux/man-pages/man7/epoll.7.html) 以及 [Windows select 的就绪含义](https://learn.microsoft.com/en-us/windows/win32/api/winsock2/nf-winsock2-select)。
