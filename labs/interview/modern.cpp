// 一次只跟一段代码。五段分别对应 Q01-16、Q01-17、Q02-16 到 Q02-18。
// 全程在主线程执行。没有并发修改，没有访问已经销毁的对象。
#include <array>
#include <cassert>
#include <coroutine>
#include <exception>
#include <iostream>
#include <optional>
#include <span>
#include <stdexcept>
#include <string>
#include <string_view>
#include <type_traits>
#include <utility>
#include <variant>
#include <vector>

struct Source {
    virtual ~Source() = default;
    virtual int read() const { return 3; }
};
struct CanStop {
    virtual ~CanStop() = default;
    virtual int stop() = 0;
};
struct Camera final : Source, CanStop {
    int stop() override { return 1; }
};

void interfaces() {
    Camera camera;
    Source plain;
    Source* in = &camera;
    // 已知这是一个来源，但只有部分来源支持主动停止。
    auto* control = dynamic_cast<CanStop*>(in);
    assert(control == static_cast<CanStop*>(&camera));
    assert(control->stop() == 1);
    assert(dynamic_cast<void*>(control) == static_cast<void*>(&camera));
    in = &plain;
    assert(dynamic_cast<CanStop*>(in) == nullptr);
    std::cout << "camera=can-stop plain=no-control\n";
}

struct Milliseconds {
    explicit Milliseconds(int n) : count(n) {}
    int count;
};

void initialize() {
    // 第一行要求两个副本，第二行直接列出了两个元素。
    const std::vector<int> a(2, 7);
    const std::vector<int> b{2, 7};
    assert(a.size() == 2 && a[0] == 7 && a[1] == 7);
    assert(b.size() == 2 && b[0] == 2 && b[1] == 7);
    static_assert(!std::is_convertible_v<int, Milliseconds>);
    static_assert(std::is_constructible_v<Milliseconds, int>);
    Milliseconds wait{20};
    std::cout << "copies=" << a[0] << ',' << a[1] << " list=" << b[0]
              << ',' << b[1] << " wait_ms=" << wait.count << '\n';
}

bool borrow(bool reuse) {
    std::array<char, 4> wire{'O', 'N', 'E', '!'};
    std::span<char> all(wire);
    std::string_view label(all.data(), 3);  // 不包含最后一个感叹号
    std::string saved(label);              // 独立保存这次消息
    if (reuse) {
        // 只改原来四个格子的内容，地址和对象寿命均未改变。
        wire[0] = 'T'; wire[1] = 'W'; wire[2] = 'O';
    }
    assert(all.size() == 4 && all.back() == '!' && saved == "ONE");
    std::cout << "view=" << label << " saved=" << saved << '\n';
    std::string delivered(label);  // 直到现在，窗口才把要显示的内容抄走
    std::cout << "delivered=" << delivered << '\n';
    return delivered == "ONE";
}

struct Wait {};
struct Picture { int number; };
struct End {};
using ReadResult = std::variant<Wait, Picture, End>;

void result() {
    std::optional<int> delay;
    assert(!delay.has_value());
    delay = 0;  // 量过，结果恰为 0 毫秒
    assert(delay.has_value() && *delay == 0);
    int pictures = 0;
    std::cout << "measured_ms=" << *delay << " results=";
    for (const ReadResult& r : std::array<ReadResult, 3>{Wait{}, Picture{0}, End{}}) {
        if (auto* f = std::get_if<Picture>(&r)) {
            std::cout << "frame-" << f->number << ' ';
            ++pictures;
        } else if (std::holds_alternative<Wait>(r)) {
            std::cout << "wait ";
        } else if (std::holds_alternative<End>(r)) {
            std::cout << "end\n";
        } else {
            throw std::logic_error("unexpected empty variant");
        }
    }
    assert(pictures == 1);
}

// 只有 Task 拥有协程帧。每次 step 最多执行到下一处挂起。
struct Task {
    struct promise_type {
        std::exception_ptr error;
        Task get_return_object() {
            return Task{std::coroutine_handle<promise_type>::from_promise(*this)};
        }
        std::suspend_always initial_suspend() noexcept { return {}; }
        std::suspend_always final_suspend() noexcept { return {}; }
        void return_void() noexcept {}
        void unhandled_exception() noexcept { error = std::current_exception(); }
    };
    using Handle = std::coroutine_handle<promise_type>;
    explicit Task(Handle h) : h_(h) {}
    Task(const Task&) = delete;
    Task& operator=(const Task&) = delete;
    Task(Task&& other) noexcept : h_(std::exchange(other.h_, {})) {}
    ~Task() { if (h_) h_.destroy(); }  // 唯一持有者销毁已挂起的帧
    bool step() {
        if (!h_ || h_.done()) return false;
        h_.resume();
        if (h_.promise().error) std::rethrow_exception(h_.promise().error);
        return !h_.done();
    }
private:
    Handle h_;
};

struct Guard {
    int& live;
    explicit Guard(int& count) : live(count) { ++live; }
    ~Guard() { --live; }
};

// 文本按值入帧。live 借用调用者的计数器，外层保证它活得更久。
Task display(std::string text, int& live, bool fail) {
    Guard slot(live);
    co_await std::suspend_always{};
    if (fail) throw std::runtime_error("frame rejected");
    std::cout << "shown=" << text << '\n';
    co_return;
}

void pause_and_resume() {
    int live = 0;
    {
        auto task = display("old", live, false);
        assert(live == 0);
        bool more = task.step();
        assert(more && live == 1);
        std::cout << "paused=" << live << '\n';
        // 任务在这里离开作用域。没有排队等待这个句柄的其他回调。
    }
    assert(live == 0);
    std::cout << "cancelled=" << live << '\n';
    auto original = display("new", live, false);
    auto task = std::move(original);
    bool more = original.step();
    assert(!more);
    more = task.step();
    assert(more && live == 1);
    more = task.step();
    assert(!more && live == 0);
    more = task.step();  // 到过最终挂起点，外层拒绝再次恢复
    assert(!more);
    auto failed = display("bad", live, true);
    failed.step();
    bool caught = false;
    try { failed.step(); }
    catch (const std::runtime_error&) { caught = true; }
    assert(caught && live == 0);
    std::cout << "caught=" << caught << " live=" << live << '\n';
}

int main(int argc, char** argv) {
    const bool reuse = argc == 2 && std::string_view(argv[1]) == "--reuse";
    if (argc > 1 && !reuse) {
        std::cerr << "usage: modern [--reuse]\n";
        return 2;
    }
    interfaces();
    initialize();
    const bool unchanged = borrow(reuse);
    result();
    pause_and_resume();
    if (!unchanged) {
        std::cout << "stale-message: view changed before consumption\n";
        return 1;  // 可控地演示业务错误，不触发未定义行为
    }
    std::cout << "ok\n";
}
