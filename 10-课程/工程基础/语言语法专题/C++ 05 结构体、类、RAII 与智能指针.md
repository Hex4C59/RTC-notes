---
tags: [rtc/learning, rtc/tutorial, cpp]
type: learning-guide
status: growing
---

# C++ 05 结构体、类、RAII 与智能指针

> [!tip] 本课场景
> 播放器解码一帧画面要申请一块 1920×1080×3 字节的像素缓冲（约 6 MB）。如果某个分支提前 `return` 忘了释放，或者丢包重试时反复 `new` 不 `delete`，播一会儿内存就会涨爆。C++ 的核心解法是 **RAII**：把资源交给对象管，对象出生时拿资源，析构时自动还资源，不管函数从哪一行退出。

## 1. 结构体 `struct` 和类 `class`

在 C++ 里 `struct` 和 `class` 几乎是一回事，唯一默认区别是**默认访问权限**：`struct` 成员默认 `public`，`class` 成员默认 `private`。习惯约定：
- `struct` 用来装一组直接读写的数据（如 `FrameInfo { width, height, pts_ms }`），不带复杂内部不变量。
- `class` 用来封装行为和内部状态（如 `PacketBuffer` 管着一块缓冲，外部只能通过它的方法读写）。

一个类的构造函数负责把对象初始化到合法状态；析构函数 `~类名()` 在对象离开作用域或被销毁时自动执行，负责清理。**成员初始化列表**写在构造函数参数表后面、函数体 `{` 之前（`PacketBuffer(int n) : size_(n), data_(n, 0) {}`），它比在函数体内再赋值更高效也更适合 `const` 成员和引用成员。

- `const` 成员函数：`int size() const` 末尾的 `const` 承诺不改成员变量，因此 `const PacketBuffer&` 也能调用 `size()`。
- **浅拷贝陷阱**：如果一个类内部有裸指针指向堆内存，编译器默认生成的拷贝构造/拷贝赋值只复制指针值（两份对象指向同一块内存，析构时释放两次）。只要你的类手动管理了资源，要么禁止拷贝（`PacketBuffer(const PacketBuffer&) = delete;`），要么按深拷贝实现。Rule of Three/Five 说的就是这个：手写析构/拷贝/移动其中之一时，要考虑整套特殊成员函数是否都需要自定义或显式 `= delete`。

## 2. 智能指针：让指针也有 RAII 寿命

需要把一个对象的所有权放进 `vector` 或跨函数传来传去时，用智能指针（需 `#include <memory>`）：

| 智能指针 | 所有权语义 | 常见用法 | 注意点 |
| --- | --- | --- | --- |
| `std::unique_ptr<T>` | **独占**：同一时刻只能有一个 `unique_ptr` 拥有该对象 | `auto p = std::make_unique<Frame>(...);` 函数返回、工厂函数创建对象 | 拷贝被禁用，只能用 `std::move(p)` **移动**转移所有权，转移后 `p` 为空 |
| `std::shared_ptr<T>` | **共享**：引用计数，最后一个 `shared_ptr` 销毁时释放对象 | 多个模块确实共同拥有同一个对象（如共享一份解码参数配置） | 两个对象互相持有对方的 `shared_ptr` 会形成循环引用，谁也释放不了 |
| `std::weak_ptr<T>` | **弱引用**：观察 `shared_ptr` 管的对象但不增加计数 | 打破循环引用；缓存“有就用、没了不强留” | 不能直接解引用，必须先调 `.lock()` 得到一个临时的 `shared_ptr`，返回非空才安全使用 |

判断对象是否还在：调用 `weak_ptr.lock()`。若原对象已销毁，返回的 `shared_ptr` 是空的（`if (auto sp = wp.lock())` 判断）。

下面两个完整程序演示自定义 RAII 缓冲类（禁拷贝、允许移动或按需使用）与智能指针所有权、循环引用打破。

```cpp
#include <cstdint>
#include <iostream>
#include <utility>
#include <vector>

class FrameBuffer {
public:
    // 构造函数：一次申请好 n 个字节
    explicit FrameBuffer(std::size_t n) : data_(n, 0) {
        std::cout << "[alloc] " << data_.size() << " bytes\n";
    }
    // 析构函数：对象销毁时 vector 成员自动释放内存，这就是 RAII
    ~FrameBuffer() {
        std::cout << "[free] " << data_.size() << " bytes\n";
    }

    // 禁止拷贝，防止两个对象误以为自己独占同一资源
    FrameBuffer(const FrameBuffer&) = delete;
    FrameBuffer& operator=(const FrameBuffer&) = delete;

    void fill(std::uint8_t value) {
        for (auto& b : data_) b = value;
    }
    std::size_t size() const { return data_.size(); }
    std::uint8_t at(std::size_t i) const { return data_.at(i); }

private:
    std::vector<std::uint8_t> data_;
}; // 离开函数作用域时析构自动运行

void make_frame() {
    FrameBuffer buf(6); // 栈上的 RAII 对象，离开本函数时自动释放
    buf.fill(0x7F);
    std::cout << "buf[0]=" << static_cast<int>(buf.at(0)) << "\n";
}

int main() {
    make_frame();
    // 即使这里再 new 一个大对象放进 vector，也由 vector 自动析构
    std::vector<std::vector<int>> frames;
    frames.emplace_back(10, 1);
    std::cout << "outer vector holds " << frames.size() << " frame\n";
    return 0;
}
```

第二个例子看 `unique_ptr`、`shared_ptr`、`weak_ptr` 的行为和计数变化：

```cpp
#include <iostream>
#include <memory>
#include <vector>

struct Node {
    int id;
    std::weak_ptr<Node> weak_peer; // 弱引用对方，不增加对方的引用计数，避免互相锁住寿命
    explicit Node(int i) : id(i) { std::cout << "create node " << id << "\n"; }
    ~Node() { std::cout << "destroy node " << id << "\n"; }
};

std::unique_ptr<int> make_value(int x) {
    return std::make_unique<int>(x);
}

int main() {
    // unique_ptr：所有权通过 move 单向转移
    auto a = std::make_unique<int>(42);
    std::unique_ptr<int> b = std::move(a);
    std::cout << "after move: a=" << (a ? "non-null" : "null") << " b=" << *b << "\n";
    auto from_func = make_value(7);
    std::cout << "from_func=" << *from_func << "\n";

    // weak_ptr 打破 shared_ptr 环：离开作用域后两个节点都能正常析构
    {
        auto n1 = std::make_shared<Node>(1);
        auto n2 = std::make_shared<Node>(2);
        n2->weak_peer = n1; // n2 弱引用 n1；若改成让 n2 用 shared_ptr 持有 n1，同时 n1 也持有 n2，就会循环泄漏
        if (auto locked = n2->weak_peer.lock()) {
            std::cout << "n2 sees peer id=" << locked->id << " n1 use_count=" << n1.use_count() << "\n";
        }
    }
    std::cout << "scope exited cleanly\n";
    return 0;
}
```

## 常见坑速查

| 写法 | 问题 | 正确做法 |
| --- | --- | --- |
| 函数返回后把 `unique_ptr` 按原值赋值给另一个 `unique_ptr` | 编译报错：`unique_ptr` 不可拷贝 | `auto b = std::move(a);` 或让函数直接 `return` |
| `auto p = std::shared_ptr<T>(new T());` 混写裸 `new` | 容易在 `make_shared` 和普通 `new` 之间搞错异常安全 | 优先 `std::make_shared<T>(...)` 和 `std::make_unique<T>(...)` |
| 拿 `.get()` 得到的裸指针长期保存 | 智能指针销毁后裸指针悬垂 | 裸指针只在确定比所有者短命的局部临时计算里用 |
| 多线程共享同一个 `shared_ptr` 实例同时写它 | 对同一个 `shared_ptr` 变量本身的数据竞争 | 给每个线程各持有一个 `shared_ptr` 副本（或加锁保护该变量）；智能指针只保证引用计数线程安全，不保证指向对象内部线程安全 |

## 自测题

1. `std::unique_ptr` 为什么不能拷贝？在 C++ 里想把一个 `unique_ptr` 交给别的容器或函数继续持有，怎么做？
2. 两个 `shared_ptr` 互相指向对方，出了作用域为什么对象还没销毁？用哪个类型解决？
3. 类里已经有一个 `std::vector<int>` 成员管理内存，我们还需要手写析构函数逐个 `delete` 吗？为什么？

> [!answer]- 参考答案
> 1. 独占所有权要求同一时刻只有一个拥有者；允许拷贝会产生两个都认为自己负责释放同一对象的所有者，导致二次释放。转移所有权用 `std::move` 移动（或把 `unique_ptr` 按值作为返回值交给调用方）。
> 2. 因为 A 的 `shared_ptr` 让 B 的引用计数 ≥ 1，B 的 `shared_ptr` 又让 A 的引用计数 ≥ 1，出了作用域两者计数都只降到 1 而不是 0。把其中一条边改成 `std::weak_ptr` 即可打破循环。
> 3. 不需要也不应该手写 `delete`。`vector` 自己就是 RAII 对象，析构时会自动释放它管理的内存；手写不存在的裸指针释放反而会引发编译错误或内存破坏。

## 深入阅读与下一课

- 构造析构顺序与 RAII：[[10-课程/岗位与面试/面试八股文/01 C++ 语言基础、面向对象与内存管理/Q01-04 构造析构顺序与 RAII|Q01-04 构造析构顺序与 RAII]]
- 深拷贝、赋值与异常：[[10-课程/岗位与面试/面试八股文/01 C++ 语言基础、面向对象与内存管理/Q01-05 深拷贝、赋值与异常|Q01-05 深拷贝、赋值与异常]]
- 独占、共享和弱引用：[[10-课程/岗位与面试/面试八股文/01 C++ 语言基础、面向对象与内存管理/Q01-07 独占、共享和弱引用|Q01-07 独占、共享和弱引用]]

**阅读导航**：上一课：[[10-课程/工程基础/语言语法专题/C++ 04 指针、引用、内存布局与生命周期|C++ 04]] · 返回 [[00-知识地图/专题说明/C++ 语法专题|C++ 语法专题]] · 下一课：[[10-课程/工程基础/语言语法专题/C++ 06 继承多态、模板与 lambda 表达式|C++ 06 继承多态、模板与 lambda 表达式]]
