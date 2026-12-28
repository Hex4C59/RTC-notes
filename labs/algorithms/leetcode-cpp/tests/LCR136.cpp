#include "../common/list.hpp"
#include "../submit/LCR136.hpp"
#include "../common/check.hpp"
#include "../common/chains.hpp"
#include <algorithm>
#include <utility>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> values, int target) {
        Chain chain(values);
        auto order = chain.nodes;
        auto label = show(values) + " target=" + show(target);
        auto found = std::find(values.begin(), values.end(), target);
        if (found != values.end()) {
            order.erase(order.begin() + (found - values.begin()));
            values.erase(found);
        }
        auto result = Solution().deleteNode(chain.head(), target);
        expectNodes(t, result, order, values, label);
    };
    check({4, 8, 6}, 8);
    check({4, 8, 6}, 4);
    check({4, 8, 6}, 6);
    check({0}, 0);
    check({}, 0);
    check({1}, 2);
    for (int trial = 0; trial < 280; ++trial) {
        std::vector<int> input;
        int n = t.number(1, 70);
        for (int index = 0; index < n; ++index) {
            input.push_back(index - 20);
            std::swap(input.back(), input[t.number(0, index)]);
        }
        check(input, input[t.number(0, n - 1)]);
    }
    std::vector<int> stress;
    for (int i = 0; i < 20000; ++i)
        stress.push_back(i);
    check(stress, 19999);
    return t.finish();
}
