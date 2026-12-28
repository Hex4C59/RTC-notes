// C++20。两个线程在同一道关口等到彼此都读完，稳定重现“检查”和“占用”分离的错误。
#include <atomic>
#include <barrier>
#include <cstdint>
#include <future>
#include <iostream>
#include <stdexcept>
#include <thread>

int number_after_two_claims(bool conditional) {
    std::atomic<int> used{3};
    std::barrier<> both_read(2);
    auto request = [&] {
        int observed = used.load();
        both_read.arrive_and_wait(); // 初始都看到 3，之后才允许任何人更新
        if (!conditional) {
            if (observed < 4) used.fetch_add(1);
            return;
        }
        // 修改失败时 observed 会被更新。重新检查上限，再计算期望的新值。
        while (observed < 4) {
            if (used.compare_exchange_weak(observed, observed + 1)) break;
        }
    };
    std::thread a(request), b(request);
    a.join();
    b.join();
    return used.load();
}

// 这里用顺序调用模拟并发步骤。门铃只表示“需要再看队列”，没有执行 Linux 系统调用。
struct Mailbox {
    int pending = 0;
    bool announced = false;
    int signals = 0;
    void submit() {
        ++pending;             // 先放任务
        if (!announced) {
            announced = true;
            ++signals;         // 第一位提交者发出提醒
        }
    }
};
bool stranded(bool clear_before_take, int position) {
    Mailbox m;
    m.submit();                // 任务 A
    m.signals = 0;             // 工作者已经读到原提醒
    if (position == 0) m.submit();
    if (clear_before_take) m.announced = false;
    else m.pending = 0;
    if (position == 1) m.submit();
    if (clear_before_take) m.pending = 0;
    else m.announced = false;
    if (position == 2) m.submit();
    // 仍有任务且没有提醒，假设再无新输入，就会一直等。
    return m.pending > 0 && m.signals == 0;
}
int main() {
    std::cout << "claimed " << number_after_two_claims(false) << " "
              << number_after_two_claims(true) << '\n';
    for (bool fixed : {false, true}) {
        std::cout << (fixed ? "before " : "after ");
        for (int i = 0; i < 3; ++i) std::cout << stranded(fixed, i);
        std::cout << '\n';
    }

    // 同一个槽号在中间经历了借出与归还。模型里把版本和槽号装进一个 64 位整数。
    auto stamped = [](std::uint64_t version, std::uint32_t slot) {
        return (version << 32) | slot;
    };
    std::atomic<std::uint64_t> head{stamped(10, 3)};
    auto saved = head.load();
    head.store(stamped(11, 4));
    head.store(stamped(12, 5));
    head.store(stamped(13, 3));
    bool same_slot = static_cast<std::uint32_t>(head.load()) ==
                     static_cast<std::uint32_t>(saved);
    bool changed = head.compare_exchange_strong(saved, stamped(11, 4));
    std::cout << "slot " << same_slot << " " << changed << " " << (saved >> 32) << '\n';

    // 失败作为结果的一部分到达等待者。没有线程在同一个池内等待子任务。
    std::packaged_task<int()> task([]() -> int { throw std::runtime_error("decode"); });
    auto answer = task.get_future();
    std::jthread worker(std::move(task));
    try { std::cout << answer.get(); }
    catch (const std::runtime_error& err) { std::cout << "result " << err.what() << '\n'; }
}
