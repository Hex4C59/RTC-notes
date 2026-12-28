#include <random>
#include <unordered_map>
#include <vector>

class RandomizedSet {
    std::vector<int> values;
    std::unordered_map<int, std::size_t> position;
    std::mt19937 engine;

public:
    RandomizedSet() : engine(std::random_device{}()) {}
    explicit RandomizedSet(unsigned seed) : engine(seed) {}

    bool insert(int val) {
        if (position.count(val)) return false;
        position[val] = values.size();
        values.push_back(val);
        return true;
    }

    bool remove(int val) {
        auto found = position.find(val);
        if (found == position.end()) return false;
        std::size_t index = found->second;
        int last = values.back();
        values[index] = last;
        position[last] = index;
        values.pop_back();
        position.erase(found);
        return true;
    }

    int getRandom() {
        std::uniform_int_distribution<std::size_t> pick(0, values.size() - 1);
        return values[pick(engine)];
    }
};
