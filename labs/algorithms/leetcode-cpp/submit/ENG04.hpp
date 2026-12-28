#include <functional>
#include <queue>
#include <vector>

class ManualTimerQueue {
    struct Item {
        long long due;
        int id;
        std::function<void()> callback;
        bool operator>(const Item& other) const { return due > other.due; }
    };

    std::priority_queue<Item, std::vector<Item>, std::greater<Item>> timers;
    int nextId = 1;

public:
    int schedule(long long due, std::function<void()> callback) {
        int id = nextId++;
        timers.push({due, id, std::move(callback)});
        return id;
    }

    int runDue(long long now) {
        int executed = 0;
        while (!timers.empty() && timers.top().due <= now) {
            Item item = timers.top();
            timers.pop();
            item.callback();
            ++executed;
        }
        return executed;
    }

    std::size_t pending() const { return timers.size(); }
};
