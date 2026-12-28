#ifdef PRACTICE
#include "start.hpp"
#else
#include "solution.hpp"
#endif
#include <atomic>
#include <chrono>
#include <iostream>
#include <stdexcept>
#include <string>
#include <thread>
#include <utility>

static void need(bool ok, const char* text) {
    if (!ok) throw std::runtime_error(text);
}
static void inspect(const Lease& image, int id) {
    need(image && image->id == id, "wrong frame or missing lease");
    const auto expected = static_cast<unsigned char>(id % 251);
    for (const auto b : image->bytes) need(b == expected, "stale or overwritten byte");
}
static void leaseTest() {
    Lease after;
    {
        Pool<2> pool;
        need(pool.available() == 2, "two slots should be free at startup");
        auto screen = pool.take(7);
        inspect(screen, 7);
        std::weak_ptr<const Picture> observer = screen;
        auto screenshot = screen;
        auto second = pool.take(8);
        inspect(second, 8);
        need(second.get() != screenshot.get(), "different frames share writable storage");
        const int oldSlot = screen->slot;
        screen.reset();
        need(!pool.take(9) && pool.available() == 0, "slot reused while screenshot held");
        inspect(screenshot, 7);
        screenshot.reset();
        need(observer.expired() && pool.available() == 1, "last owner did not return slot");
        after = pool.take(9);
        inspect(after, 9);
        need(after->slot == oldSlot && !observer.lock(), "old observer revived");
        std::cout << "PASS pool ids=7,8 exhausted then reused slot=" << oldSlot << '\n';
    }
    inspect(after, 9);
    after.reset();
    std::cout << "PASS last picture outlives pool handle\n";
}

static void ringTest() {
    Pool<4> pool;
    {
        Ring<3> q;
        Lease none;
        need(!q.pop() && !q.push(none), "must reject empty lease");
        auto a = pool.take(1), b = pool.take(2), c = pool.take(3);
        need(q.push(a) && !a && q.push(b) && !b, "push transfers ownership");
        need(!q.push(c) && c, "full ring must preserve caller lease");
        inspect(q.pop(), 1);
        need(q.push(c) && !c, "wrap");
        inspect(q.pop(), 2);
        inspect(q.pop(), 3);
        need(!q.pop(), "spurious extra element");
        auto leftover=pool.take(4);
        need(q.push(leftover), "last item");
    }
    need(pool.available() == 4, "destructor held a frame");
    std::cout << "PASS ring usable=2 full preserves caller order 1,2,3\n";
}

static void sharedPoolTest() {
    Pool<3> pool;
    std::array<std::atomic<bool>, 3> held{};
    for (auto& value : held) value.store(false);
    std::atomic<bool> go{false}, abort{false};
    std::atomic<int> completed{0};
    std::array<std::thread, 6> clients;
    for (int k=0; k<6; ++k) clients[k] = std::thread([&, k] {
        try {
            const auto limit = std::chrono::steady_clock::now() + std::chrono::seconds(30);
            while (!go.load()) std::this_thread::yield();
            for (int j=0; j<300 && !abort.load();) {
                need(std::chrono::steady_clock::now()<limit, "pool waiter starved");
                const int id = 300*k+j;
                auto view=pool.take(id);
                if (!view) { std::this_thread::yield(); continue; }
                auto& occupied = held.at(static_cast<std::size_t>(view->slot));
                need(!occupied.exchange(true), "two leases in the same slot");
                auto another=view;
                view.reset();
                if (j%7==0) std::this_thread::yield();
                inspect(another,id);
                occupied.store(false);
                another.reset();
                ++completed;
                ++j;
            }
        } catch (...) { abort.store(true); }
    });
    go.store(true);
    for (auto& client : clients) client.join();
    need(!abort.load() && completed==1800 && pool.available()==3, "six clients missed an ownership condition");
    std::cout << "PASS six clients, 1800 borrowed and returned\n";
}

static void concurrency(int count) {
    Pool<5> pool;
    Ring<4> q;
    std::atomic<bool> done{false}, abort{false};
    std::atomic<int> produced{0};
    std::thread producer([&] {
        try {
            for (int id=0; id<count && !abort.load(); ++id) {
                Lease item;
                while (!(item=pool.take(id)) && !abort.load()) std::this_thread::yield();
                while (!abort.load() && !q.push(item)) std::this_thread::yield();
                if (abort.load()) break;
                if (item) throw std::runtime_error("push did not move");
                ++produced;
            }
        } catch (...) { abort.store(true); }
        done.store(true,std::memory_order_release);
    });
    int next=0;
    try {
        const auto limit = std::chrono::steady_clock::now() + std::chrono::seconds(30);
        for (;;) {
            need(std::chrono::steady_clock::now()<limit, "no progress");
            auto item = q.pop();
            if (!item && done.load(std::memory_order_acquire)) {
                item = q.pop(); // final publication may follow the first empty observation
                if (!item) break;
            }
            if (!item) { std::this_thread::yield(); continue; }
            inspect(item,next++);
        }
    } catch (...) {
        abort.store(true);
        producer.join();
        throw;
    }
    producer.join();
    need(!abort && produced == count && next == count && pool.available() == 5, "count or return");
    std::cout << "PASS transfer " << next << " ordered, all five returned\n";
}

int main(int argc,char** argv) {
    try {
        int count = argc==1 ? 20000 : std::stoi(argv[1]);
        need(count>=1 && count<=100000, "count must be 1..100000");
        leaseTest();
        sharedPoolTest();
        ringTest();
        concurrency(count);
        return 0;
    } catch(const std::exception& error) {
        std::cerr << "FAIL " << error.what() << '\n';
        return 1;
    }
}
