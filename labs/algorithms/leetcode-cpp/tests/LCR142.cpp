#include "../common/list.hpp"
#include "../submit/LCR142.hpp"
#include "../common/check.hpp"
#include "../common/chains.hpp"
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);
    auto check = [&](std::vector<int> a, std::vector<int> b) {
        auto input = show(a) + " and " + show(b);
        Chain left(a), right(b);
        auto nodes = left.nodes;
        nodes.insert(nodes.end(), right.nodes.begin(), right.nodes.end());
        auto values = a;
        values.insert(values.end(), b.begin(), b.end());
        auto* result = Solution().trainningPlan(left.head(), right.head());
        expectMerged(t, result, nodes, values, input);
        for (std::size_t i = 0; i < a.size(); ++i)
            t.eq(left.nodes[i]->val, a[i], input);
        for (std::size_t i = 0; i < b.size(); ++i)
            t.eq(right.nodes[i]->val, b[i], input);
    };
    check({2, 5}, {2, 4});
    check({}, {});
    check({}, {2});
    check({0}, {});
    check({1, 1}, {1});
    check({-100, 100}, {-100, 0});
    check(std::vector<int>(1000, 1), std::vector<int>(1000, 2));
    for (int trial = 0; trial < 300; ++trial) {
        auto a = t.numbers(t.number(0, 20), -5, 5);
        auto b = t.numbers(t.number(0, 20), -5, 5);
        std::sort(a.begin(), a.end());
        std::sort(b.begin(), b.end());
        check(a, b);
    }
    return t.finish();
}
