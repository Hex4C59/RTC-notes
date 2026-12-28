#include <chrono>
#include <condition_variable>
#include <deque>
#include <mutex>
#include <optional>

template <class T>
class CloseableBlockingQueue {
    std::deque<T> queue;
    std::size_t capacity;
    bool closed = false;
    mutable std::mutex mutex;
    std::condition_variable condition;

public:
    explicit CloseableBlockingQueue(std::size_t maxSize) : capacity(maxSize) {}

    bool push(T value, std::chrono::milliseconds waitTime) {
        std::unique_lock<std::mutex> lock(mutex);
        bool ready = condition.wait_for(lock, waitTime, [&] {
            return closed || queue.size() < capacity;
        });
        if (!ready || closed) return false;
        queue.push_back(std::move(value));
        condition.notify_all();
        return true;
    }

    std::optional<T> pop(std::chrono::milliseconds waitTime) {
        std::unique_lock<std::mutex> lock(mutex);
        bool ready = condition.wait_for(lock, waitTime, [&] {
            return closed || !queue.empty();
        });
        if (!ready || queue.empty()) return std::nullopt;
        T value = std::move(queue.front());
        queue.pop_front();
        condition.notify_all();
        return value;
    }

    void close() {
        std::lock_guard<std::mutex> lock(mutex);
        closed = true;
        condition.notify_all();
    }

    bool isClosed() const {
        std::lock_guard<std::mutex> lock(mutex);
        return closed;
    }
};
