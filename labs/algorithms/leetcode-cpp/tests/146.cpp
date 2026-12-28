#include "../submit/146.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    LRUCache pair(2);
    pair.put(4, 40);
    pair.put(7, 70);
    t.eq(pair.get(4), 40, "get 4");
    pair.put(8, 80);
    t.eq(pair.get(7), -1, "7 evicted");
    t.eq(pair.get(4), 40, "4 survived");
    LRUCache small(1);
    small.put(0, 0);
    small.put(0, 100000);
    t.eq(small.get(0), 100000, "overwrite");
    small.put(1, 2);
    t.eq(small.get(0), -1, "capacity one");
    LRUCache update(2);
    update.put(1, 3);
    update.put(2, 7);
    update.put(1, 5);
    update.put(3, 6);
    t.eq(update.get(2), -1, "a write refreshes key 1");
    t.eq(update.get(1), 5, "must return new value");
    for (int trial = 0; trial < 80; ++trial) {
        int limit = t.number(1, 7);
        LRUCache cache(limit);
        std::vector<std::pair<int, int>> entries;
        std::string history = "capacity=" + show(limit);
        for (int step = 0; step < 120; ++step) {
            int key = t.number(0, 12);
            auto it = std::find_if(entries.begin(), entries.end(),
                                   [&](const auto& e) { return e.first == key; });
            bool writing = t.number(0, 1) != 0;
            int value =
                writing ? t.number(0, 100000) : (it != entries.end() ? it->second : -1);
            if (writing) {
                history += " put(" + show(key) + "," + show(value) + ")";
                cache.put(key, value);
            } else {
                history += " get(" + show(key) + ")";
                t.eq(cache.get(key), value, history);
            }
            if (value == -1) continue;
            if (it != entries.end()) entries.erase(it);
            entries.emplace_back(key, value);
            if (static_cast<int>(entries.size()) > limit) entries.erase(entries.begin());
        }
    }
    LRUCache large(3000);
    for (int i = 0; i < 100000; ++i) {
        int key = i % 10001;
        large.put(key, i);
        t.eq(large.get(key), i, "operation pair " + show(i));
    }
    return t.finish();
}
