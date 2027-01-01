---
tags: [rtc/learning, rtc/interview]
type: learning-guide
status: growing
---

# Redis 排序、过期与旧请求对照

房间标题明明改成第 2 版，手机却又查到第 1 版。先按 [[缓存里的房间标题为什么还是旧的#删除成功为什么仍会读旧|课程时间线]] 把读写顺序排好，再用本页的第 3 行输出核对。每次先选一个现象，别同时记五条。

## 在临时目录做一次

需要 Linux 上的普通用户、Python 3.10 以上、Redis 7.x 的 redis-server 和 redis-cli。临时目录需允许普通用户建立权限为 0700 的短路径和 Unix 本地套接字。在知识库根目录执行。程序不给外部提供 TCP 端口，只会操作本次创建的实例与临时数据。不要把其中的停止和保存命令单独拿到其他实例上执行。

```bash
python3 -B labs/interview/cache_cases.py
```

[程序与断言](../../../labs/interview/cache_cases.py) 在一个临时目录中启停两次，第二次需要用上第一次保存的快照。结尾应看到 `PASS Redis tcp=off`。如果只看到了版本号，先看它报告的是环境不符还是某一条比较失败。没有这些程序时可先手推，不给自己填写已运行。

## 只改成员数，再只改成员长度

在 `scores` 之前先看 `zset lab thresholds`。启动临时 Redis 时，程序把有序集合的两条紧凑编码上限分别设成 **4 个成员**和**单个成员 8 字节**，然后用 `CONFIG GET` 核对。它们只是本题为了少写数据选择的条件。换环境先查实际配置。Redis 7.0.15 的[配置样例](https://raw.githubusercontent.com/redis/redis/7.0.15/redis.conf)对应值为 128 和 64。

| 集合名 | 输入 | 先预测哪个条件会变化 |
| --- | --- | --- |
| small | 四个单字节成员，再加第五个 | 数量 |
| wide | 单个成员，ASCII 数字串 12345678 | 刚好 8 字节 |
| wider | 单个成员，ASCII 数字串 123456789 | 长度 |

> [!answer]- 看编码，再看占用
> Redis 7.0.15 本地对照里，small 先是 `listpack`，加入第五位后是 `skiplist`。wide 是 `listpack`，wider 是 `skiplist`。它们都能按分数排序。程序还检查了前两名是 e、d。
>
> `estimated_bytes` 是该次 `MEMORY USAGE` 报告的估计占用。不要给它写死一个通过值。即使成员刚过上限时字节数有明显变化，也不能推导所有有序集合都按同一倍数增长。
>
> 最后用 `UNLINK` 移除本次实验自己的 small，并用 `EXISTS` 确认找不到。键名消失不代表所有内存已返还给操作系统。回 [[Q08-17 Redis 有序集合编码与大键]]。

核对 [OBJECT ENCODING](https://redis.io/docs/latest/commands/object-encoding/) 和 [MEMORY USAGE](https://redis.io/docs/latest/commands/memory-usage/)。

## 选一条输出解释

| 输出提示 | 先预测什么 |
|---|---|
| scores | a、c 同为 8 分，b 是 6 分。倒序读取后，再把 b 提到 10 分。成员增加了吗？ |
| TTL | 先设 60 秒有效期，保留时限写一次，再普通覆盖。最后让键立即失效。剩余时间的特殊返回值各指什么？ |
| late refill | 旧请求读到 1，写者提交 2 并删缓存，旧请求才回来。谁知道不能再写 1？ |
| lease | 甲的临时资格结束，乙已接替。甲这时才来清理，能删掉乙的资格吗？ |
| snapshot | 保存值 1 后又写入 2，关掉时刻意不再保存。重启读到几？ |

> [!answer]- 先核对排序和时限
> 有序集合倒序结果从 c、a、b 变为 b、c、a，仍是三个成员。同分按成员字节次序反向取，和报名时间无关。保留 TTL 后仍有正的剩余秒数，普通覆盖后 TTL 为 −1，立即失效后查得 −2。这里没有制造内存压力。
>
> 对照 [ZRANGE](https://redis.io/docs/latest/commands/zrange/)、[SET](https://redis.io/docs/latest/commands/set/) 和 [TTL](https://redis.io/docs/latest/commands/ttl/)。

> [!answer]- 再看两个迟到的旧请求
> 第一轮允许旧值直接写回，读到 1。第二轮保留最低版本 2，用一段 Redis 脚本整体比较并写入，拒绝 1，允许 2。这里用很小的整数，模拟同一实例内的检查，未把数据库与缓存变成一个事务。还要处理最低版本更新失败、丢失和恢复。
>
> 另一轮主动让旧资格过期，模拟甲回来时乙已接替。比较当前值仍属于申请者才删除，甲得到 0，乙得到 1。把这两步拆开就存在中间被接替的机会。例子用固定名字便于阅读，实际应给每次获得资格分配不同标识。外部存储仍要核对操作版本。
>
> 对照 [原子执行脚本](https://redis.io/docs/latest/develop/programmability/eval-intro/) 和 [释放时核对标识](https://redis.io/docs/latest/develop/clients/patterns/distributed-locks/)。

> [!answer]- 最后只看恢复
> 只存了一份值为 1 的 RDB 快照，关闭自动快照与追加日志。写入 2 后以 NOSAVE 正常停机，重开只读到 1。这个测试刻意丢掉快照之后的变化。它没有模拟断电、磁盘损坏或者副本切换。对照 [Redis 持久化](https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/)。

## 换一次条件

假设标题缓存和最低版本都消失了，一个迟到的旧请求只带着版本 1。怎样才能决定能否回填？

> [!answer]- 要有判断依据
> 先拒绝无依据的旧回填，再从可信数据源重建当前版本。重建期间限制并发，要求新鲜的读走受控的权威读取。不能把“没有版本记录”当成“从未更新”。

回 [[技术面试题库]]，消息重投另练 [[隔离数据库与重启恢复#选做二，消息已处理，确认却没送达|消息已处理但没确认]]。
