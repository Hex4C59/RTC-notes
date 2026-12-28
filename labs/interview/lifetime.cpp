// C++20。只模拟资源编号，不碰真实设备。异常从子对象构造期间返回时也要能检查归还顺序。
#include <array>
#include <atomic>
#include <cstddef>
#include <future>
#include <iostream>
#include <memory>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

struct Slot {
    char name;
    std::string& events;
    Slot(char n, std::string& e) : name(n), events(e) { events += n; }
    Slot(const Slot&) = delete;
    Slot& operator=(const Slot&) = delete;
    // I 表示借输入，i 表示还输入。事件字符串已预留足够空间。
    ~Slot() { events += (name == 'I' ? 'i' : 'o'); }
};

struct Session {
    Slot input;
    Slot output;
    std::string& log;
    Session(std::string& events, bool fail)
        : input('I', events), output('O', events), log(events) {
        if (fail) throw std::runtime_error("open");
    }
    ~Session() { log += 'S'; }  // 构造函数体抛出时这里不会执行
};

struct Base {
    std::string& log;
    explicit Base(std::string& out) : log(out) { log += name(); }
    virtual char name() const { return 'B'; }
    virtual ~Base() { log += name(); }
};
struct Display final : Base {
    explicit Display(std::string& out) : Base(out) { log += name(); }
    char name() const override { return 'D'; }
    ~Display() override { log += name(); }
};

struct Trace {
    std::string& log;
    explicit Trace(std::string& out) : log(out) {}
    Trace(const Trace& x) : log(x.log) { log += 'C'; }
    Trace(Trace&& x) noexcept : log(x.log) { log += 'M'; }
};
template<class T>
void deliver(T&& value) {
    // 有名字的 value 本身是左值。按调用者传进来的类别转交。
    [[maybe_unused]] Trace target(std::forward<T>(value));
}

bool fits(std::size_t size, std::size_t offset, std::size_t length) {
    // 避免先求可能溢出的和，也不在 offset > size 时做减法。
    return offset <= size && length <= size - offset;
}

int main() {
    std::string ok, fail, phases, transfer;
    for (auto* s : {&ok, &fail, &phases, &transfer}) s->reserve(16);
    { Session session(ok, false); }
    try { Session session(fail, true); }
    catch (const std::runtime_error&) { fail += '!'; }
    std::cout << "resources " << ok << " " << fail << '\n';

    {
        std::unique_ptr<Base> p = std::make_unique<Display>(phases);
        phases += p->name();
    }
    std::cout << "dispatch " << phases << '\n';

    Trace x(transfer);
    deliver(x);
    deliver(std::move(x));
    const Trace y(transfer);
    deliver(std::move(y));  // const 来源不能选中 Trace(Trace&&)，走复制构造
    std::cout << "forward " << transfer << '\n';
    std::cout << "ranges " << fits(10, 8, 2) << fits(10, 10, 0)
              << fits(10, 11, 0) << fits(10, 8, static_cast<std::size_t>(-1)) << '\n';

    // 只发布不可修改的帧号。用两个单次信号固定“读旧帧、换新帧、结束读取”顺序。
    using Frame = std::shared_ptr<const int>;
    std::atomic<Frame> current(std::make_shared<const int>(7));
    std::weak_ptr<const int> old = current.load();
    std::promise<void> borrowed, proceed;
    auto has_frame = borrowed.get_future();
    auto resume = proceed.get_future();
    auto slow = std::async(std::launch::async, [&] {
        Frame frame = current.load(std::memory_order_acquire);
        borrowed.set_value();
        resume.wait();
        return *frame;
    });
    has_frame.wait();
    current.store(std::make_shared<const int>(8), std::memory_order_release);
    bool still_held = !old.expired();
    proceed.set_value();
    int preview = slow.get();
    std::cout << "frames " << preview << " " << *current.load() << " "
              << still_held << " " << old.expired() << '\n';
}
