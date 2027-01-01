---
tags: [rtc/learning, rtc/tutorial, cpp]
type: learning-guide
status: growing
---

# C++ 06 继承多态、模板与 lambda 表达式

> [!tip] 本课场景
> 一个 RTC 引擎里有多种媒体处理模块：H.264 解码器、Opus 解码器，它们对外都暴露 `decode(bytes)` 接口，但内部算法完全不同。我们希望上层只写一个循环 `for (auto& codec : codecs) codec->decode(...)`，由运行时自动挑中对应的具体解码器——这叫**多态**。而缓冲区封装、日志统计这类“算法一样、数据类型不同”的需求，则用**模板**和 **lambda** 解决。

## 1. 继承与运行时多态

- 基类里的虚函数用 `virtual` 标记；派生类重写同名同参虚函数时写上 `override`（编译器帮你核对签名是否真的匹配，防止把重写写成了重载或隐藏）。
- **基类析构函数必须声明为 `virtual`**（`virtual ~Base() = default;`）：如果通过基类指针删除一个派生类对象而析构函数不是虚函数，派生类那部分的析构不会被调用，造成资源泄漏，属于未定义行为。
- **纯虚函数与抽象类**：`virtual int decode(...) = 0;` 末尾的 `= 0` 表示基类不提供默认实现，派生类必须实现才能实例化；带纯虚函数的类叫抽象类，不能直接 `new Base()`。
- **对象切片**：把 `Derived` 对象直接按值赋给 `Base`（如 `void f(Base b)` 按值传参），派生类新增的成员会被切掉，只剩 `Base` 部分。多态必须通过**指针或引用**（`Base*` 或 `Base&`）传递。
- **重载（overload）、重写（override）、隐藏（hiding）**：重载发生在同一个作用域、同名不同参数列表；重写发生在基类与派生类之间、虚函数签名一致；如果派生类定义了一个同名非虚函数或不同参数的函数，会把基类同名函数**隐藏**掉，调用时要加 `Base::` 限定（日常开发尽量让派生类同名函数全部加 `override` 避免混淆）。
- `dynamic_cast<Derived*>(ptr)` 可以在有虚函数的继承体系里做运行时类型检查：转换失败返回 `nullptr`。能用多态接口解决时优先用多态，少用 `dynamic_cast` 到处分支判断。

## 2. 模板与 lambda

**函数模板**写一份逻辑适配多种类型：`template <typename T> T max_of(T a, T b) { return a > b ? a : b; }`。编译器根据调用实参**在编译期**为每种用到的类型生成具体函数，不是运行时的多态，调用本身没有虚函数开销。模板代码通常放在头文件里，让包含它的每个 `.cpp` 都能看到定义。

**lambda 表达式**是随手写出来的小匿名函数对象，最常见用途是给 `std::sort`、线程、回调传行为：
- 基本写法：`[](int a, int b) { return a < b; }`——`[]` 里叫捕获列表，决定函数体里怎么使用外部局部变量；`()` 里是参数；`{ }` 里是实现；返回类型大多可自动推导，也可写 `-> int`。
- 捕获方式：
  - `[x]` **按值捕获**：拷贝一份当时的值，之后外面 `x` 再改不影响里面（只读按值捕获的副本在普通 lambda 里也不能改，除非加 `mutable`）。
  - `[&x]` **按引用捕获**：直接改外层的 `x`。**大坑**：如果把 lambda 保存下来以后异步执行（比如交给另一个线程或存进回调列表），而按引用捕获的那个局部变量已经离开作用域销毁了，回调一执行就是悬垂引用！异步回调要么按值捕获需要的值（C++14 起还能 `[p = std::move(p)]` 移动捕获），要么确保被引用对象寿命足够长。
  - `[=]` 全部按值捕获、`[&]` 全部按引用捕获：初学方便，工程里**推荐显式列出捕获哪些变量**（如 `[factor, &count]`），一眼看出谁被拷、谁被引用。
- `std::function<R(Args...)>` 是一种可以装任何匹配签名可调用对象（普通函数、函数对象、lambda）的类型，常用于回调字段；直接写模板参数 `template <typename F>` 则更灵活、无类型擦除开销。

下面两个完整程序分别演示多态接口 + 模板工具函数、lambda 捕获与生命周期安全做法。

```cpp
#include <iostream>
#include <memory>
#include <string>
#include <vector>

class Decoder { // 抽象基类
public:
    virtual ~Decoder() = default; // 虚析构：通过基类指针 delete 也能正确析构派生类
    virtual std::string name() const = 0; // 纯虚函数，接口契约
    virtual int decode_size(std::size_t input_bytes) const = 0;
};

class AudioDecoder : public Decoder {
public:
    std::string name() const override { return "opus"; }
    int decode_size(std::size_t input_bytes) const override {
        return static_cast<int>(input_bytes) * 16; // 仅作比例示意
    }
};

class VideoDecoder : public Decoder {
public:
    explicit VideoDecoder(int scale) : scale_(scale) {}
    std::string name() const override { return "h264"; }
    int decode_size(std::size_t input_bytes) const override {
        return static_cast<int>(input_bytes) * scale_;
    }
private:
    int scale_;
};

// 只读借用基类引用：多态发生在运行时，无虚切片
void report(const Decoder& dec, std::size_t bytes) {
    std::cout << dec.name() << " -> " << dec.decode_size(bytes) << "\n";
}

int main() {
    std::vector<std::unique_ptr<Decoder>> decoders;
    decoders.push_back(std::make_unique<AudioDecoder>());
    decoders.push_back(std::make_unique<VideoDecoder>(40));
    for (const auto& d : decoders) {
        report(*d, 100);
    }
    return 0;
}
```

第二个例子演示函数模板、lambda 捕获（含异步延迟执行场景的安全写法）：

```cpp
#include <functional>
#include <iostream>
#include <string>
#include <vector>

template <typename T>
T clamp_value(T value, T lo, T hi) {
    if (value < lo) return lo;
    if (value > hi) return hi;
    return value;
}

int main() {
    std::vector<int> scores{90, 40, 100, 65};
    int threshold = 60; // 按值捕获：即使后面改 threshold，lambda 里仍是 60
    auto above = [&scores](int t) {
        std::vector<int> out;
        for (int s : scores) if (s >= t) out.push_back(s);
        return out;
    };
    (void)threshold;

    // 用 std::function 保存一个回调：模拟“延迟 10 秒后才调用”的异步回调
    std::function<std::string()> callback;
    {
        std::string local_name = "room-77";
        int budget = 30;
        // 按值捕获 local_name 和 budget：即使外层局部变量销毁，副本还在 lambda 里
        callback = [local_name, budget]() {
            return local_name + " budget=" + std::to_string(budget);
        };
    } // local_name 和 budget 已销毁，但回调捕获的是副本，安全

    for (int v : above(60)) {
        std::cout << "pass " << v << " clamped=" << clamp_value(v, 0, 95) << "\n";
    }
    std::cout << callback() << "\n";
    return 0;
}
```

## 头文件和工程组织（简述）

- 头文件（`.h` / `.hpp`）顶部写 `#pragma once`（或传统 `#ifndef XXX_H` 宏守卫），防止同一个头文件在一个 `.cpp` 编译单元里被重复包含导致类重复定义。
- 普通非模板函数：声明放头文件，函数体定义放 `.cpp` 文件，链接器负责拼接；模板和 `inline` 函数的完整定义要放在头文件里。
- 头文件里**不要写 `using namespace std;`**：它会污染所有包含这个头文件的 `.cpp` 文件的命名空间。`using` 声明只写在 `.cpp` 文件内部或函数局部。

## 自测题

1. 为什么通过 `Base*` 指针 `delete` 一个 `Derived` 对象时，`Base` 的析构函数必须声明为 `virtual`？
2. 派生类写了一个 `void run(int x)`，基类里本来有 `virtual void run(int x)` 和 `void run()`。派生类对象 `d.run()` 能直接调用无参版本吗？这叫什么现象？
3. 把一个 lambda 交给另一个线程 100 ms 后执行，lambda 里捕获了栈上的局部 `std::string& name`，有什么风险？怎么改才安全？

> [!answer]- 参考答案
> 1. 若非虚析构，C++ 标准规定通过基类指针删除派生类对象是未定义行为，通常只执行基类析构，派生类新增的资源和成员不会释放。虚析构让 delete 按对象真实动态类型调用派生类析构链。
> 2. 不能（会编译报错说找不到匹配的无参 `run`）。派生类的 `run` 把基类所有同名函数都隐藏了，这叫“名字隐藏”（不是重写）；需要用 `d.Base::run()` 或在派生类里 `using Base::run;` 引入基类重载集。
> 3. 若外层栈帧在 100 ms 内退出或 `name` 先销毁，lambda 里的引用就指向失效内存（悬垂引用）。把捕获改为按值捕获字符串内容（`[name_copy = name]` 或直接 `[name]`）让 lambda 自己持有字符串副本，并确认线程退出前对象管理完整。

## 深入阅读与下一课

- 继承、多态与虚析构：[[10-课程/岗位与面试/面试八股文/01 C++ 语言基础、面向对象与内存管理/Q01-08 继承、多态与虚析构|Q01-08 继承、多态与虚析构]]
- 重载、重写、构造期分派：[[10-课程/岗位与面试/面试八股文/01 C++ 语言基础、面向对象与内存管理/Q01-09 重载、重写、构造期分派|Q01-09 重载、重写、构造期分派]]
- 函数模板、特化与转发：[[10-课程/岗位与面试/面试八股文/01 C++ 语言基础、面向对象与内存管理/Q01-10 函数模板、特化与转发|Q01-10 函数模板、特化与转发]]
- lambda 捕获与回调：[[10-课程/岗位与面试/面试八股文/01 C++ 语言基础、面向对象与内存管理/Q01-11 lambda 捕获与回调|Q01-11 lambda 捕获与回调]]
- 头文件、链接与静态成员：[[10-课程/岗位与面试/面试八股文/01 C++ 语言基础、面向对象与内存管理/Q01-14 头文件、链接与静态成员|Q01-14 头文件、链接与静态成员]]

**阅读导航**：上一课：[[10-课程/工程基础/语言语法专题/C++ 05 结构体、类、RAII 与智能指针|C++ 05]] · 返回 [[00-知识地图/专题说明/C++ 语法专题|C++ 语法专题]] · 下一课：[[10-课程/工程基础/语言语法专题/C++ 07 移动语义与现代 C++ 常用工具|C++ 07 移动语义与现代 C++ 常用工具]]
