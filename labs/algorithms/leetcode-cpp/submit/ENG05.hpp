#include <functional>
#include <queue>
#include <vector>

class TopK {
    std::size_t k;
    std::priority_queue<int, std::vector<int>, std::greater<int>> smallestTopValues;

public:
    explicit TopK(std::size_t count) : k(count) {}

    void add(int value) {
        if (k == 0) return;
        if (smallestTopValues.size() < k) {
            smallestTopValues.push(value);
        } else if (value > smallestTopValues.top()) {
            smallestTopValues.pop();
            smallestTopValues.push(value);
        }
    }

    std::vector<int> values() const {
        auto copy = smallestTopValues;
        std::vector<int> result;
        while (!copy.empty()) {
            result.push_back(copy.top());
            copy.pop();
        }
        return result;
    }
};
