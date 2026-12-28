#include "../common/list.hpp"
#include "../submit/92.hpp"
#include "../common/check.hpp"
#include "../common/chains.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> a, int left, int right) {
        Chain chain(a);
        auto order = chain.nodes;
        auto label = show(a) + " left=" + show(left) + " right=" + show(right);
        std::reverse(order.begin() + left - 1, order.begin() + right);
        std::reverse(a.begin() + left - 1, a.begin() + right);
        auto* result = Solution().reverseBetween(chain.head(), left, right);
        expectNodes(t, result, order, a, label);
    };
    check({1, 2, 3, 4, 5}, 2, 4);
    check({1}, 1, 1);
    check({1, 2}, 1, 2);
    check({3, 3, 3, 1}, 1, 3);
    check(std::vector<int>(500, -500), 1, 500);
    for (int trial = 0; trial < 320; ++trial) {
        auto a = t.numbers(t.number(1, 42), -8, 8);
        int n = static_cast<int>(a.size());
        int start = t.number(1, n);
        check(a, start, t.number(start, n));
    }
    return t.finish();
}
