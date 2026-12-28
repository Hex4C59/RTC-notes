#include "../common/list.hpp"
#include "../submit/25.hpp"
#include "../common/check.hpp"
#include "../common/chains.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> a, int k) {
        Chain chain(a);
        auto order = chain.nodes;
        auto label = show(a) + " k=" + show(k);
        for (int i = 0; i + k <= static_cast<int>(a.size()); i += k) {
            std::reverse(a.begin() + i, a.begin() + i + k);
            std::reverse(order.begin() + i, order.begin() + i + k);
        }
        auto* result = Solution().reverseKGroup(chain.head(), k);
        expectNodes(t, result, order, a, label);
    };
    check({1, 2, 3, 4, 5}, 3);
    check({1}, 1);
    check({2, 2, 2, 2}, 2);
    check({1, 2, 3}, 3);
    check(std::vector<int>(5000, 1000), 4999);
    check(std::vector<int>(5000, 1), 1);
    for (int trial = 0; trial < 360; ++trial) {
        auto a = t.numbers(t.number(1, 58), 0, 12);
        check(a, t.number(1, static_cast<int>(a.size())));
    }
    return t.finish();
}
