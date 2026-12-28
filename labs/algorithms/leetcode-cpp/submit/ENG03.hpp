#include <chrono>
#include <cstddef>
#include <deque>

class SlidingWindowLimiter {
    std::size_t limit;
    std::chrono::milliseconds window;
    std::deque<std::chrono::steady_clock::time_point> acceptedTimes;

public:
    SlidingWindowLimiter(std::size_t maxRequests,
                         std::chrono::milliseconds windowLength)
        : limit(maxRequests), window(windowLength) {}

    bool allow(std::chrono::steady_clock::time_point now) {
        while (!acceptedTimes.empty() &&
               now - acceptedTimes.front() >= window) {
            acceptedTimes.pop_front();
        }
        if (acceptedTimes.size() >= limit) return false;
        acceptedTimes.push_back(now);
        return true;
    }
};
