#include "../submit/380.hpp"
#include "../common/check.hpp"
#include <climits>
#include <map>
#include <set>
#include <type_traits>

template <class Set> Set makeSet(Checks& test) {
    if constexpr (std::is_constructible_v<Set, unsigned>) {
        return Set(static_cast<unsigned>(test.number(0, 2147483647)));
    } else {
        return Set();
    }
}

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto items = makeSet<RandomizedSet>(t);
    t.require(items.insert(8) && items.insert(3) && items.insert(5), "add 8 3 5");
    t.require(!items.insert(3) && items.remove(3) && items.remove(5),
              "duplicate and delete swapped key");
    t.eq(items.getRandom(), 8, "single 8");
    t.require(items.remove(8) && !items.remove(8), "last removed");
    std::set<int> keys;
    std::string history;
    for (int trial = 0; trial < 1500; ++trial) {
        int value = t.number(-20, 20);
        bool add = t.number(0, 1) != 0;
        history += (add ? " +(" : " -(") + show(value) + ")";
        if (add)
            t.eq(items.insert(value), keys.insert(value).second, history);
        else
            t.eq(items.remove(value), keys.erase(value) == 1, history);
        if (!keys.empty()) {
            int sample = items.getRandom();
            t.require(keys.count(sample) == 1, history + " sample=" + show(sample));
        }
    }
    auto three = makeSet<RandomizedSet>(t);
    std::map<int, int> counts{{INT_MIN, 0}, {0, 0}, {INT_MAX, 0}};
    for (auto& pair : counts)
        t.require(three.insert(pair.first), "three distinct");
    for (int i = 0; i < 30000; ++i) {
        int value = three.getRandom();
        t.require(counts.count(value) == 1, "out of range " + show(value));
        ++counts.at(value);
    }
    for (auto& pair : counts)
        t.require(pair.second >= 9000 && pair.second <= 11000,
                  "sampling check " + show(pair.first) + " count=" + show(pair.second));
    RandomizedSet large;
    for (int i = 0; i < 100000; ++i)
        t.require(large.insert(i), "large insert " + show(i));
    for (int i = 0; i < 100000; ++i)
        t.require(large.remove(i), "large erase " + show(i));
    return t.finish();
}
