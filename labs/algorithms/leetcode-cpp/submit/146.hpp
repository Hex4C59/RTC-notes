#include <list>
#include <unordered_map>
#include <utility>

class LRUCache {
    using Entry = std::pair<int, int>;
    int limit;
    std::list<Entry> recent;
    std::unordered_map<int, std::list<Entry>::iterator> location;

public:
    LRUCache(int capacity) : limit(capacity) {}
    LRUCache(const LRUCache&) = delete;
    LRUCache& operator=(const LRUCache&) = delete;

    int get(int key) {
        auto found = location.find(key);
        if (found == location.end()) return -1;
        recent.splice(recent.begin(), recent, found->second);
        return found->second->second;
    }

    void put(int key, int value) {
        auto found = location.find(key);
        if (found != location.end()) {
            found->second->second = value;
            recent.splice(recent.begin(), recent, found->second);
            return;
        }
        recent.emplace_front(key, value);
        location[key] = recent.begin();
        if (static_cast<int>(recent.size()) > limit) {
            int oldest = recent.back().first;
            location.erase(oldest);
            recent.pop_back();
        }
    }
};
