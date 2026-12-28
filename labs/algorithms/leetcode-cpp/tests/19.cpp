#include "../common/list.hpp"
#include "../submit/19.hpp"
#include "../common/check.hpp"
#include "../common/chains.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> values, int n) {
        auto label = show(values) + " from end=" + show(n);
        Chain chain(values);
        auto expected = chain.nodes;
        expected.erase(expected.end() - n);
        values.erase(values.end() - n);
        auto* result = Solution().removeNthFromEnd(chain.head(), n);
        expectNodes(t, result, expected, values, label);
    };
    check({4, 6, 8, 9}, 2);
    check({3}, 1);
    check({2, 2, 3}, 3);
    check({1, 2}, 1);
    check(std::vector<int>(30, 100), 30);
    for (int trial = 0; trial < 350; ++trial) {
        auto a = t.numbers(t.number(1, 30), 0, 100);
        check(a, t.number(1, static_cast<int>(a.size())));
    }
    return t.finish();
}
