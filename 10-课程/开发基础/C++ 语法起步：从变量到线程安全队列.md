---
tags: [rtc/learning, rtc/tutorial, rtc/cpp]
type: learning-guide
status: growing
---

# C++ 语法起步，从变量到线程安全队列

这页面向第一次写 C++ 的读者。每一节都围绕一个 RTC 工程任务展开。代码使用 C++17，先在副本中运行，再修改。

## 开始前的准备

先完成 [[第一次运行程序]] 和 [[准备编程工具]]。在知识库根目录确认：

```powershell
g++ --version
```

Linux 或 WSL 使用 `g++ --version`。下面的 C++ 文件可以保存为 `syntax.cpp`，Windows 编译命令是：

```powershell
g++ -std=c++17 syntax.cpp -o syntax.exe
.\syntax.exe
```

Linux 或 WSL 把输出文件改成 `syntax`，再运行 `./syntax`。

## 第一步，变量和输出

RTC 任务是记录已经生成和已经发送的帧。

```cpp
#include <iostream>

int main() {
    int made = 5;
    int sent = 3;
    int left = made - sent;
    std::cout << "left=" << left << '\n';
    return 0;
}
```

- `#include <iostream>` 让程序可以使用终端输出工具。
- `int` 表示整数类型。
- `made`、`sent` 和 `left` 是变量名。
- `=` 把右侧的值放进左侧变量。
- `-` 做减法。
- `std::cout` 把内容写到终端。
- `<<` 把多个内容接到一次输出中。
- `;` 表示这一条语句结束。
- `{}` 包住一组语句。
- `main` 是程序开始执行的函数。

把 `made = 5` 改成 `made = 9`，重新编译，再运行。输出应变成 `left=6`。只修改源文件而不重新编译，旧的可执行文件不会自动改变。

## 第二步，条件和比较

发送端不能发送负数帧。把输入检查写成函数：

```cpp
int left_after(int made, int sent) {
    if (made < 0 || sent < 0 || sent > made) {
        return -1;
    }
    return made - sent;
}
```

函数头可以拆成四部分。`int` 是返回值类型，`left_after` 是函数名，括号里是两个参数，函数体是大括号中的语句。

`if` 在条件为真时进入大括号。`<` 表示小于，`>` 表示大于，`||` 表示至少一个条件为真。`return` 立即结束当前函数并交回一个值。

调用它：

```cpp
std::cout << left_after(5, 3) << '\n';
std::cout << left_after(2, 4) << '\n';
```

第一行输出 `2`。第二行输出 `-1`，因为发送数超过了产生数。这里用 `-1` 作为错误标记只适合结果不可能合法为负数的情况。延迟可以是负数时，应改用单独的成功标志或 `std::optional`。

## 第三步，循环和容器

接收端经常要依次处理一组帧。`std::vector` 是一种可以按顺序保存多个值的容器。

```cpp
#include <iostream>
#include <vector>

int main() {
    std::vector<int> sequence{10, 11, 13};
    for (int number : sequence) {
        std::cout << "sequence=" << number << '\n';
    }
}
```

`std::vector<int>` 表示保存整数的连续容器。花括号里的三个数是初始内容。`for` 让程序重复执行。每一轮把一个元素放进变量 `number`。本例输出 10、11、13，因此可以发现缺少 12。

改成下面的代码，模拟按序播放：

```cpp
int expected = 10;
for (int number : sequence) {
    if (number != expected) {
        std::cout << "gap before=" << number << '\n';
    }
    expected = number + 1;
}
```

`!=` 表示不相等。`expected = number + 1` 把下一轮期望的序列号保存下来。真实 RTP 接收器还要处理乱序、重复、等待截止和丢包恢复，这段代码只练习最小的顺序判断。

## 第四步，结构体表示一帧

一个媒体帧不只有序列号，通常还会带时间戳和数据。用结构体把相关字段放在一起。

```cpp
#include <iostream>
#include <string>

struct Frame {
    int sequence;
    int timestamp_ms;
    std::string payload;
};

int main() {
    Frame frame{12, 100, "encoded-bytes"};
    std::cout << frame.sequence << ' '
              << frame.timestamp_ms << ' '
              << frame.payload << '\n';
}
```

`struct Frame` 定义一种新的数据形状。`frame.sequence` 通过点号读取成员。`std::string` 保存一段文字，本例只用文字代替真实编码字节。实际工程里，媒体数据通常使用字节数组或专门的缓冲对象。

## 第五步，引用和所有权

处理一帧时常常只想读取它，不想复制整个数据。引用可以给已有对象起一个别名。

```cpp
void print_frame(const Frame& frame) {
    std::cout << frame.sequence << '\n';
}
```

`const Frame&` 表示函数借用一个已有的 `Frame`，不修改它，也不负责销毁它。调用方必须保证函数运行期间对象仍然存在。

如果一个对象需要明确由一个管理者负责释放，优先使用智能指针：

```cpp
#include <memory>

auto frame = std::make_unique<Frame>(Frame{1, 20, "data"});
print_frame(*frame);
```

`std::unique_ptr` 表示唯一所有者。离开作用域时对象会自动释放。`*frame` 取出它管理的对象。不要把指向已经释放对象的裸指针继续交给发送线程或回调。

## 第六步，一个最小的线程安全队列

采集线程产生帧，发送线程取走帧。两个线程同时读写同一个队列时，需要同步访问，并且要规定关闭行为。

```cpp
#include <condition_variable>
#include <iostream>
#include <mutex>
#include <optional>
#include <queue>

class FrameQueue {
public:
    void push(int sequence) {
        {
            std::lock_guard<std::mutex> lock(mutex_);
            if (closed_) return;
            queue_.push(sequence);
        }
        ready_.notify_one();
    }

    std::optional<int> pop() {
        std::unique_lock<std::mutex> lock(mutex_);
        ready_.wait(lock, [this] {
            return closed_ || !queue_.empty();
        });
        if (queue_.empty()) return std::nullopt;
        int value = queue_.front();
        queue_.pop();
        return value;
    }

    void close() {
        {
            std::lock_guard<std::mutex> lock(mutex_);
            closed_ = true;
        }
        ready_.notify_all();
    }

private:
    std::mutex mutex_;
    std::condition_variable ready_;
    std::queue<int> queue_;
    bool closed_ = false;
};

int main() {
    FrameQueue queue;
    queue.push(7);
    auto value = queue.pop();
    if (value) std::cout << "sequence=" << *value << '\n';
    queue.close();
}
```

这段程序只保存序列号，便于先看懂语法。

- `class` 把数据和操作放在一起。
- `private` 让外部不能直接改队列内部状态。
- `std::mutex` 保护队列和关闭标记。
- `std::lock_guard` 在离开大括号时自动释放锁。
- `std::condition_variable` 让取数据的线程等待，而不是一直占用 CPU 循环检查。
- `std::optional<int>` 表示结果可能有一个整数，也可能没有值。空值在本例表示队列关闭且没有剩余数据。
- `close()` 先改变关闭状态，再唤醒等待者。只改变状态而不唤醒，等待线程可能永远停着。

真实发送队列还需要容量限制、满队列策略、时间截止、丢弃原因和统计字段。可以继续做 [[关闭队列时怎样唤醒等待者]]、[[线程为什么会改错同一个数]] 和 [[怎样确认另一条线程已经写完]]。

## 编译、测试和排错

| 现象 | 先查什么 |
| --- | --- |
| `g++` 找不到 | 运行 `g++ --version`，回 [[准备编程工具]] |
| `expected ';'` | 先看报错行上一行是否缺分号 |
| `was not declared` | 检查变量是否在当前大括号范围内，拼写是否一致 |
| 运行结果没有变化 | 确认保存了源文件，并重新执行编译命令 |
| 程序卡住 | 画出哪个线程在等哪个条件，检查是否调用了 `notify_one` 或 `notify_all` |
| 退出时崩溃 | 检查线程是否仍使用已经销毁的对象 |

## 练习

1. 把 `Frame` 增加 `duration_ms`，打印一帧从 100 ms 播放到 120 ms 的时长。
2. 让 `FrameQueue` 最多保存两个序列号。第三次放入时返回失败，并说明丢弃原因。
3. 让一个线程放入 1、2、3，另一个线程取完后调用 `close()`。写出正常结束条件。

参考答案的判断重点是字段单位一致、满队列行为明确、关闭后等待者能被唤醒。不要只看程序退出码，还要记录输入、输出和关闭顺序。

## 学完这页后回到 RTC

你应当能够读懂媒体帧结构、发送队列、序列号检查和线程关闭的基本代码。下一步按 [[C++工程学习入口]] 学习对象生命周期、网络发送、慢读者隔离和调试器，再进入 Native WebRTC 与 FFmpeg 实验。
