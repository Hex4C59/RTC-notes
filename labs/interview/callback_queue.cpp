// C++20 教学模型。两个线程、一个显式排队的回调。没有链接 WebRTC 库。
#include <deque>
#include <functional>
#include <iostream>
#include <memory>
#include <mutex>
#include <stdexcept>
#include <thread>
#include <utility>

// 只有主线程读取或改变 Gate 的内容。后台只复制持有它的智能指针。
struct Gate { bool active = true; };
struct View { int last = 0; };

class Mailbox {
    std::mutex lock_;
    std::deque<std::function<void()>> queue_;
    const std::thread::id owner_ = std::this_thread::get_id();

public:
    void post(std::function<void()> f) {
        std::lock_guard lock(lock_);
        queue_.push_back(std::move(f));
    }

    void deliver() {
        if (owner_ != std::this_thread::get_id()) throw std::logic_error("wrong owner");
        std::deque<std::function<void()>> ready;
        {
            std::lock_guard lock(lock_);
            ready.swap(queue_);
        }
        // 调用应用逻辑前已经释放队列锁。
        for (auto& f : ready) f();
    }
};

void publish(Mailbox& ui, std::weak_ptr<View> view, std::shared_ptr<Gate> gate, int generation) {
    // 启动前就为此请求保存了自己的标记。任务不会去读正被主线程替换的指针。
    std::jthread worker([&ui, view, gate, generation] {
        ui.post([view, gate, generation] {
            if (!gate->active) return;
            if (auto p = view.lock()) p->last = generation;
        });
    });
    // 让“投递完成、尚未交给界面”这一状态可重复出现。后台不等待界面。
    worker.join();
}

int main() {
    Mailbox ui;
    auto view = std::make_shared<View>();
    auto old = std::make_shared<Gate>();
    publish(ui, view, old, 41);
    old->active = false;
    old->active = true;  // 错误演示。页面还在，下一场又把同一个标记改回了有效。
    ui.deliver();
    std::cout << "reuse " << view->last << '\n';

    view->last = 0;
    auto separate = std::make_shared<Gate>();
    publish(ui, view, separate, 41);
    separate->active = false;
    auto current = std::make_shared<Gate>();  // 每场独立。旧任务仍持有已经作废的那份。
    ui.deliver();
    std::cout << "dropped " << view->last << '\n';
    publish(ui, view, current, 42);
    ui.deliver();
    std::cout << "accepted " << view->last << '\n';

    // 再试一次，页面先销毁，回调里只剩弱引用。
    std::weak_ptr<View> watcher = view;
    publish(ui, view, current, 42);
    view.reset();
    ui.deliver();
    std::cout << "expired " << watcher.expired() << '\n';
}
