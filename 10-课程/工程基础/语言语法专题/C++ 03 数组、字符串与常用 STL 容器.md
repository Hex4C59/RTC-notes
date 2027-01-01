---
tags: [rtc/learning, rtc/tutorial, cpp]
type: learning-guide
status: growing
---

# C++ 03 数组、字符串与常用 STL 容器

> [!tip] 本课场景
> 网络线程收到一个 UDP 数据报，前 12 字节是 RTP 固定头，后面是 Opus 编码载荷。我们要把载荷字节存下来，按序号放进缓存，统计每个 SSRC（同一路媒体流的标识）收了多少包。C++ 标准库（STL）已经提供了这些容器，不需要手写链表和动态数组。

## 1. 连续容器怎么选

| 容器 | 底层与特点 | 适用场景 | 主要代价 |
| --- | --- | --- | --- |
| `std::array<T, N>` | 固定长度、编译期确定大小的栈上数组 | 长度永远固定的结构（如 RTP 前 12 字节固定头） | 长度不能运行期改变 |
| `std::vector<T>` | 连续内存动态数组，尾部增删快 | 一帧字节、一列表格、缓存窗口、批量数据（**默认首选**） | 中间插入/删除要搬动后面的元素；扩容会使旧指针/迭代器失效 |
| `std::deque<T>` | 分段连续的双端队列，两端 `push`/`pop` 都快 | 两端进出的播放缓冲队列 | 内存不保证整体连续，随机访问常数略大于 vector |
| `std::list<T>` | 双向链表 | 需要频繁在迭代器处 `O(1)` 摘除节点且位置稳定 | 不能下标随机访问，缓存局部性差，RTC 里多数场景 vector/deque 更快 |

原生数组 `int a[5]` 越界访问（如 `a[5]`）在 C++ 里叫**未定义行为（UB）**：编译器不保证报错，可能直接读到别的变量，也可能程序崩溃。用 `std::vector` 的 `at(i)` 越界会抛出 `std::out_of_range` 异常，调试阶段更容易定位（`operator[]` 不检查边界，追求速度）。

## 2. `std::vector` 和 `std::string` 的日常操作

- 大小与容量：`size()` 是当前元素个数，`capacity()` 是不重新分配内存就能装下的元素上限。`reserve(n)` 提前把容量开到 `n`，连续 `push_back` 时避免多次扩容复制。
- 添加与删除：`push_back(x)` 尾插一个已有值，`emplace_back(构造参数...)` 直接在尾部原地构造；`pop_back()` 只删尾部（不返回值，先 `back()` 读值再 `pop_back()`）。
- 查找下标：`vec[index]` 读改元素，`vec.front()` / `vec.back()` 首尾元素（空容器调用它们是 UB）。
- 迭代器失效：`vector` 扩容后，原来保存的迭代器、指针、引用**全部失效**；即使没扩容，`insert`/`erase` 也会使插入点及之后的迭代器失效。扩容后重新取下标或重新 `.begin()`。

`std::string` 可以当成一串字节来用：
- `s.size()` / `s.length()` 是字节长度；`s.empty()` 判断是否为空。
- `s.substr(pos, count)` 从字节下标 `pos` 截取最多 `count` 个字节（`count` 不写就截到末尾）。
- `s.find(sub)` 找不到时返回 `std::string::npos`（一个很大的无符号值），**不要拿它当 `-1` 直接和 `<` 比**，要用 `auto pos = s.find(x); if (pos != std::string::npos)`。
- 拼接用 `+` 或 `+=`，`operator+` 要求左右至少一边是 `std::string`（`"a" + "b"` 是拿两个指针地址相加，会编译报错或出怪结果，要写 `std::string("a") + "b"`）。

## 3. 关联容器：`map`、`unordered_map`、`set`

| 需求 | 用哪个 | 说明 |
| --- | --- | --- |
| 按键查值，不要求按键顺序，追求平均 O(1) | `std::unordered_map<K, V>` | 哈希表；遍历顺序不固定，想按顺序输出必须先拷出 key 排序 |
| 按键查值且需要自动按 key 有序（如按序列号排序待重排包） | `std::map<K, V>` | 红黑树，查找插入 O(log N)，遍历时天然升序 |
| 只记录“见过没有”做去重 | `std::unordered_set<K>` 或 `std::set<K>` | `count(k)` / `find(k)` 判断在不在 |

两个常用写法细节：
- `map[key]` 在 `key` 不存在时会**自动插入一个默认值**（如 `int` 插 `0`）。只想“看一眼有没有、不想顺手插进去”，要用 `find` 或 `contains`（C++20）。
- C++17 结构化绑定让遍历键值对很直观：`for (const auto& [key, val] : m)`。

下面两个完整示例演示字节解析、扩容失效、SSRC 计数和有序排序。

```cpp
#include <cstdint>
#include <iostream>
#include <map>
#include <string>
#include <unordered_map>
#include <vector>

int main() {
    // 1) 模拟 RTP 包：前 12 字节是头，后面是载荷
    std::vector<std::uint8_t> packet{0x80, 0x60, 0x00, 0x01};
    for (int i = 0; i < 8; ++i) packet.push_back(0);
    packet.push_back(0xAB);
    packet.push_back(0xCD);

    if (packet.size() >= 12) {
        // string_view 式只读借用后面第 4 课细讲，这里先展示直接建子容器
        std::vector<std::uint8_t> payload(packet.begin() + 12, packet.end());
        std::cout << "payload_bytes=" << payload.size() << " first=0x" << std::hex << static_cast<int>(payload[0]) << std::dec << "\n";
    }

    // 2) unordered_map 统计 SSRC 包数
    std::unordered_map<unsigned, int> counts;
    for (unsigned ssrc : {100, 200, 100, 300, 100}) {
        ++counts[ssrc]; // key 不存在时自动插入 0，然后加 1
    }
    std::cout << "ssrc 100 packets=" << counts[100] << " contains 999=" << (counts.find(999) != counts.end()) << "\n";

    // 3) map 自动按键升序输出（适合按序号打印缓存）
    std::map<int, std::string> by_seq{{12, "twelve"}, {3, "three"}, {10, "ten"}};
    for (const auto& [seq, name] : by_seq) {
        std::cout << seq << ":" << name << " ";
    }
    std::cout << "\n";

    // 4) vector 扩容导致指针失效的演示：扩容后绝不能用旧指针
    std::vector<int> v{1, 2, 3};
    v.reserve(10); // 先预留容量，这次 push_back 不会扩容
    v.push_back(4);
    std::cout << "size=" << v.size() << " capacity=" << v.capacity() << "\n";
    return 0;
}
```

再给一个完整示例，演示把哈希表的键值对拷进 `vector` 后用 `<algorithm>` 的 `std::sort` 自定义排序，以及 `string::find` 的正确判法：

```cpp
#include <algorithm>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>

int main() {
    std::unordered_map<std::string, int> ssrc_count{{"video-a", 5}, {"audio-b", 3}, {"video-c", 8}};

    // 想按数值排序输出：先收集到 vector，再用 sort 加比较 lambda
    std::vector<std::pair<std::string, int>> rows(ssrc_count.begin(), ssrc_count.end());
    std::sort(rows.begin(), rows.end(), [](const auto& a, const auto& b) {
        return a.second > b.second; // 按第二项从大到小排
    });

    for (const auto& kv : rows) {
        std::cout << kv.first << "=" << kv.second << "\n";
    }

    std::string sdp = "m=audio 49170 RTP/AVP 111\r\na=rtpmap:111 opus/48000/2\r\n";
    std::size_t pos = sdp.find("opus");
    if (pos != std::string::npos) {
        std::cout << "found opus at byte " << pos << ": " << sdp.substr(pos, 4) << "\n";
    }
    return 0;
}
```

## 常见坑速查

| 写法 | 结果 | 改法 |
| --- | --- | --- |
| `if (s.find("opus") >= 0)` | `npos` 是无符号最大值，永远满足 `>= 0` | 判断 `pos != std::string::npos` |
| `vec.pop_back()` 返回值赋给变量 | `pop_back()` 返回 `void` | `auto x = vec.back(); vec.pop_back();` |
| 在 `for (auto x : vec)` 里 `vec.push_back(...)` | 扩容后范围循环内部迭代器失效，UB | 换普通下标循环或循环外收集后再插入 |
| 用 `map[key]` 判断 key 是否存在 | 顺手插入了一个默认值，之后 `map.size()` 变大 | 用 `map.find(key)` 或 C++20 `map.contains(key)` |

## 自测题

1. `std::vector<int> a{1,2,3}; auto it = a.begin(); a.push_back(4);` 之后还能安全地用 `*it` 吗？为什么？
2. 收到一个 1200 字节的包，要把第 20 到第 40 字节（共 21 字节）拷出来单独保存，写出构造 `std::vector<uint8_t>` 的表达式（用迭代器区间）。
3. 为什么面试和工程里常说“默认选 `vector` 而不是 `list`”？

> [!answer]- 参考答案
> 1. 不一定安全。如果 `capacity` 不足以容纳第 4 个元素，会发生扩容和内存重分配，旧迭代器指向的内存已被释放；如果提前 `reserve` 了足够容量则未失效。工程上不依赖 `capacity` 的碰巧足够，扩容后重新取迭代器。
> 2. `std::vector<uint8_t> sub(buf.begin() + 20, buf.begin() + 41);`（左闭右开区间 `[20, 41)`，结束迭代器指向最后一个元素的后一位）。
> 3. `vector` 元素连续存放，CPU 缓存友好、可随机下标访问、整体拷贝/遍历快；`list` 每个节点分散在堆上，遍历要不断跳指针，缓存未命中多。只有在确有需要“任意迭代器处 O(1) 插入删除且地址绝对稳定”时才考虑 `list`。

## 深入阅读与下一课

- 容器选型与内存布局：[[10-课程/岗位与面试/面试八股文/02 C++ STL、多线程、并发与现代 C++/Q02-01 容器选型与连续内存|Q02-01 容器选型与连续内存]]
- 扩容与迭代器失效：[[10-课程/岗位与面试/面试八股文/02 C++ STL、多线程、并发与现代 C++/Q02-02 扩容与迭代器失效|Q02-02 扩容与迭代器失效]]
- 哈希冲突与有序查找：[[10-课程/岗位与面试/面试八股文/02 C++ STL、多线程、并发与现代 C++/Q02-03 哈希冲突与有序查找|Q02-03 哈希冲突与有序查找]]

**阅读导航**：上一课：[[10-课程/工程基础/语言语法专题/C++ 02 条件、循环与函数参数传递|C++ 02]] · 返回 [[00-知识地图/专题说明/C++ 语法专题|C++ 语法专题]] · 下一课：[[10-课程/工程基础/语言语法专题/C++ 04 指针、引用、内存布局与生命周期|C++ 04 指针、引用、内存布局与生命周期]]
