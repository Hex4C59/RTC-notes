#include <condition_variable>
#include <cstddef>
#include <deque>
#include <iostream>
#include <mutex>
#include <optional>
#include <stdexcept>
#include <thread>
#include <vector>

class Queue {
    const std::size_t limit_;
    std::mutex mu_;
    std::condition_variable items_, space_;
    std::deque<int> data_;
    bool closed_ = false;
public:
    explicit Queue(std::size_t limit) : limit_(limit) {
        if (limit == 0) throw std::invalid_argument("zero capacity");
    }
    bool push(int value) {
        std::unique_lock<std::mutex> lock(mu_);
        space_.wait(lock, [&]{ return closed_ || data_.size() < limit_; });
        if (closed_) return false;
        data_.push_back(value);
        lock.unlock();
        items_.notify_one();
        return true;
    }
    std::optional<int> pop() {
        std::unique_lock<std::mutex> lock(mu_);
        items_.wait(lock, [&]{ return closed_ || !data_.empty(); });
        if (data_.empty()) return std::nullopt;
        const int value = data_.front();
        data_.pop_front();
        lock.unlock();
        space_.notify_one();
        return value;
    }
    void close() {
        {
            std::lock_guard<std::mutex> lock(mu_);
            closed_ = true;
        }
        space_.notify_all();
        items_.notify_all();
    }
};

int main() {
    Queue q(2);
    std::vector<int> out;
    std::thread reader([&]{ while (auto v = q.pop()) out.push_back(*v); });
    for (int id : {1, 2, 3, 4}) q.push(id);
    q.close();
    reader.join();
    for (int id : out) std::cout << id;
    std::cout << " end=" << !q.pop() << " write=" << q.push(5) << '\n';

    Queue full(1);
    full.push(7);
    bool accepted = true;
    std::thread writer([&]{ accepted = full.push(8); });
    full.close();
    writer.join();
    std::cout << "after_close=" << accepted << " drain=" << full.pop().value() << '\n';
}
