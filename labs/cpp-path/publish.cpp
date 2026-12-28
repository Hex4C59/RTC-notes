#include <atomic>
#include <iostream>
#include <thread>

int main() {
    int payload = 0;
    std::atomic<bool> ready{false};
    std::atomic<int> observed{0};
    std::jthread worker([&] {
        payload = 42;
        ready.store(true, std::memory_order_release);
        ready.notify_one();
    });
    ready.wait(false, std::memory_order_acquire);
    observed.fetch_add(1, std::memory_order_relaxed);
    std::cout << "data=" << payload << " count=" << observed.load() << '\n';
    worker.join();

    std::atomic<bool> cancelled{false};
    std::jthread another([&](std::stop_token stop) {
        while (!stop.stop_requested()) std::this_thread::yield();
        cancelled.store(true);
    });
    another.request_stop();
    another.join();
    std::cout << "cancelled=" << cancelled.load() << '\n';
}
